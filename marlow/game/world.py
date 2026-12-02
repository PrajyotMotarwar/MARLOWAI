"""Modular chunk-based voxel engine and world management for Marlow AI."""

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from marlow.game.blocks import BlockType, block_registry
from marlow.game.sounds import sound_manager
from marlow.game.textures import texture_manager

CHUNK_SIZE = 16

NEIGHBOR_OFFSETS: List[Tuple[int, int, int]] = [
    (1, 0, 0),
    (-1, 0, 0),
    (0, 1, 0),
    (0, -1, 0),
    (0, 0, 1),
    (0, 0, -1),
]


class VoxelChunk:
    """Manages an isolated 16x16 column of voxels with batched mesh optimization."""

    def __init__(self, chunk_x: int, chunk_z: int, world: "VoxelWorld") -> None:
        self.chunk_x = chunk_x
        self.chunk_z = chunk_z
        self.world = world
        self.blocks: Dict[Tuple[int, int, int], str] = {}
        self.entities: Dict[Tuple[int, int, int], Any] = {}
        self.chunk_entity: Optional[Any] = None
        self.is_dirty: bool = False

    def get_block(self, x: int, y: int, z: int) -> Optional[str]:
        return self.blocks.get((x, y, z))

    def set_block(self, x: int, y: int, z: int, block_id: str) -> None:
        self.blocks[(x, y, z)] = block_id
        self.is_dirty = True

    def remove_block(self, x: int, y: int, z: int) -> Optional[str]:
        if (x, y, z) in self.blocks:
            old = self.blocks.pop((x, y, z))
            self.is_dirty = True
            return old
        return None

    def render(
        self,
        parent_entity: Any = None,
        occlusion_culling: bool = True,
    ) -> Tuple[int, int]:
        """Compute visible blocks within the chunk for 2D Minecraft rendering.

        Returns:
            Tuple of (rendered_count, culled_count).
        """
        self.entities.clear()
        rendered = 0
        culled = 0
        for (x, y, z), block_id in self.blocks.items():
            if occlusion_culling and self.world.is_block_occluded(x, y, z):
                culled += 1
                continue
            b_type = block_registry.get(block_id) or block_registry.require("plaster_panel")
            self.entities[(x, y, z)] = {
                "block_type_id": block_id,
                "grid_pos": (x, y, z),
                "color": b_type.color,
                "is_interactive": b_type.is_interactive,
                "interaction_type": b_type.interaction_type,
            }
            rendered += 1

        self.is_dirty = False
        return rendered, culled


class VoxelWorld:
    """Manages the 2D Minecraft headquarters tile grid, chunk spatial hashing, and persistence."""

    def __init__(self) -> None:
        self.chunks: Dict[Tuple[int, int], VoxelChunk] = {}
        self._all_blocks: Dict[Tuple[int, int, int], str] = {}
        self.parent_entity: Optional[Any] = None
        self.performance_stats: Dict[str, Any] = {
            "total_blocks": 0,
            "rendered_entities": 0,
            "culled_entities": 0,
            "occlusion_enabled": True,
            "cull_ratio_pct": 0.0,
            "render_duration_ms": 0.0,
        }

    def _get_chunk_coord(self, x: int, z: int) -> Tuple[int, int]:
        return (x // CHUNK_SIZE, z // CHUNK_SIZE)

    def get_or_create_chunk(self, chunk_x: int, chunk_z: int) -> VoxelChunk:
        key = (chunk_x, chunk_z)
        if key not in self.chunks:
            self.chunks[key] = VoxelChunk(chunk_x, chunk_z, self)
        return self.chunks[key]

    def get_block(self, x: int, y: int, z: int) -> Optional[str]:
        return self._all_blocks.get((x, y, z))

    def is_block_occluded(self, x: int, y: int, z: int) -> bool:
        """Determines whether a block is fully enclosed by opaque solid neighbors.
        
        Interactive objects and transparent panels (e.g. glass) are never occluded.
        """
        block_id = self.get_block(x, y, z)
        if not block_id:
            return False

        b_type = block_registry.get(block_id)
        if not b_type:
            return False

        # Never cull interactive stations or glass
        if b_type.is_interactive or block_id == "glass_panel":
            return False

        # Check all 6 neighbor directions
        for dx, dy, dz in NEIGHBOR_OFFSETS:
            n_pos = (x + dx, y + dy, z + dz)
            n_id = self.get_block(*n_pos)
            if not n_id:
                return False  # Exposed to air

            n_type = block_registry.get(n_id)
            if not n_type or not n_type.is_solid or n_id == "glass_panel" or n_type.is_interactive:
                return False  # Neighbor is not opaque solid

        return True

    def calculate_occlusion_stats(self) -> Dict[str, Any]:
        """Calculates exact total, visible, and occluded block counts."""
        total = len(self._all_blocks)
        if total == 0:
            return {
                "total_blocks": 0,
                "visible_blocks": 0,
                "occluded_blocks": 0,
                "cull_ratio_pct": 0.0,
            }

        occluded = sum(1 for (x, y, z) in self._all_blocks if self.is_block_occluded(x, y, z))
        visible = total - occluded
        return {
            "total_blocks": total,
            "visible_blocks": visible,
            "occluded_blocks": occluded,
            "cull_ratio_pct": round((occluded / total) * 100, 2),
        }

    def _get_chunk_coord(self, x: int, z: int) -> Tuple[int, int]:
        return (x // CHUNK_SIZE, z // CHUNK_SIZE)

    def get_or_create_chunk(self, chunk_x: int, chunk_z: int) -> VoxelChunk:
        key = (chunk_x, chunk_z)
        if key not in self.chunks:
            self.chunks[key] = VoxelChunk(chunk_x, chunk_z, self)
        return self.chunks[key]

    def get_block(self, x: int, y: int, z: int) -> Optional[str]:
        return self._all_blocks.get((x, y, z))

    def set_block(
        self,
        x: int,
        y: int,
        z: int,
        block_id: str,
        play_sound: bool = True,
        render_immediate: bool = True,
    ) -> bool:
        """Place or replace a voxel block at coordinates (x, y, z)."""
        self._all_blocks[(x, y, z)] = block_id
        cx, cz = self._get_chunk_coord(x, z)
        chunk = self.get_or_create_chunk(cx, cz)
        chunk.set_block(x, y, z, block_id)

        if play_sound:
            sound_manager.play("place")

        if render_immediate:
            self._render_single_block(x, y, z, block_id, chunk)

        return True

    def break_block(
        self,
        x: int,
        y: int,
        z: int,
        play_sound: bool = True,
    ) -> Optional[str]:
        """Destroy the voxel block at (x, y, z)."""
        if (x, y, z) not in self._all_blocks:
            return None

        block_id = self._all_blocks.pop((x, y, z))
        cx, cz = self._get_chunk_coord(x, z)
        if (cx, cz) in self.chunks:
            chunk = self.chunks[(cx, cz)]
            chunk.remove_block(x, y, z)
            chunk.entities.pop((x, y, z), None)

        if play_sound:
            sound_manager.play("break")

        return block_id

    def _render_single_block(
        self,
        x: int,
        y: int,
        z: int,
        block_id: str,
        chunk: VoxelChunk,
    ) -> None:
        """Record newly placed block metadata for the 2D Minecraft grid renderer."""
        b_type = block_registry.get(block_id) or block_registry.require("plaster_panel")
        chunk.entities[(x, y, z)] = {
            "block_type_id": block_id,
            "grid_pos": (x, y, z),
            "color": b_type.color,
            "is_interactive": b_type.is_interactive,
            "interaction_type": b_type.interaction_type,
        }

    def render_all(
        self,
        parent_entity: Any = None,
        occlusion_culling: bool = True,
    ) -> Dict[str, Any]:
        """Render all loaded chunks with optional occlusion culling and performance profiling."""
        self.parent_entity = parent_entity
        start_time = time.perf_counter()
        total_rendered = 0
        total_culled = 0

        for chunk in self.chunks.values():
            r, c = chunk.render(parent_entity, occlusion_culling=occlusion_culling)
            total_rendered += r
            total_culled += c

        duration_ms = (time.perf_counter() - start_time) * 1000.0
        total_blocks = len(self._all_blocks)
        cull_ratio = (total_culled / max(1, total_blocks)) * 100.0

        self.performance_stats = {
            "total_blocks": total_blocks,
            "rendered_entities": total_rendered,
            "culled_entities": total_culled,
            "occlusion_enabled": occlusion_culling,
            "cull_ratio_pct": round(cull_ratio, 2),
            "render_duration_ms": round(duration_ms, 2),
        }
        return self.performance_stats

    def count_blocks(self) -> int:
        return len(self._all_blocks)


class WorldSerializer:
    """Serializes and restores VoxelWorld structures to/from JSON."""

    @staticmethod
    def save(world: VoxelWorld, filepath: Path) -> None:
        filepath.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "version": 1,
            "timestamp": int(time.time() * 1000),
            "total_blocks": world.count_blocks(),
            "blocks": [
                {"pos": list(pos), "type": block_id}
                for pos, block_id in world._all_blocks.items()
            ],
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    @staticmethod
    def load(world: VoxelWorld, filepath: Path, render: bool = True) -> int:
        if not filepath.exists():
            return 0

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        count = 0
        for item in data.get("blocks", []):
            pos = item["pos"]
            b_type = item["type"]
            world.set_block(pos[0], pos[1], pos[2], b_type, play_sound=False, render_immediate=False)
            count += 1

        if render:
            world.render_all()

        return count
