"""Architectural construction generator for the Marlow AI Voxel Headquarters.

Constructs the complete 20-room headquarters facility, connecting corridors,
workstations for all 18 agents, and specialized interactive terminals.
"""

from pathlib import Path
from typing import Optional, Tuple
from marlow.game.rooms import room_registry
from marlow.game.world import VoxelWorld, WorldSerializer


class HqBuilder:
    """Builds foundational headquarters architectural rooms, corridors, and furnishings."""

    def __init__(self, world: VoxelWorld) -> None:
        self.world = world

    def build_box(
        self,
        start: Tuple[int, int, int],
        size: Tuple[int, int, int],
        block_id: str,
        hollow: bool = False,
    ) -> None:
        """Construct a cuboid volume of blocks."""
        sx, sy, sz = start
        w, h, d = size

        for x in range(sx, sx + w):
            for y in range(sy, sy + h):
                for z in range(sz, sz + d):
                    is_edge = (
                        x == sx or x == sx + w - 1 or
                        y == sy or y == sy + h - 1 or
                        z == sz or z == sz + d - 1
                    )
                    if not hollow or is_edge:
                        self.world.set_block(x, y, z, block_id, play_sound=False, render_immediate=False)

    def build_room(
        self,
        center: Tuple[int, int, int],
        width: int,
        length: int,
        height: int,
        floor_block: str = "oak_parquet",
        wall_block: str = "plaster_panel",
        trim_block: str = "walnut_trim",
        ceiling_block: str = "plaster_frame",
        light_block: str = "glow_panel",
    ) -> None:
        """Construct a high-ceiling modern architectural office room."""
        half_w = width // 2
        half_l = length // 2
        min_x = center[0] - half_w
        max_x = center[0] + half_w
        min_z = center[2] - half_l
        max_z = center[2] + half_l
        base_y = center[1]

        # 1. Floor
        for x in range(min_x, max_x + 1):
            for z in range(min_z, max_z + 1):
                self.world.set_block(x, base_y, z, floor_block, play_sound=False, render_immediate=False)

        # 2. Ceiling
        ceil_y = base_y + height
        for x in range(min_x, max_x + 1):
            for z in range(min_z, max_z + 1):
                # Patterned glow panels along center axes
                is_light = (x == center[0] and (z - center[2]) % 4 == 0) or (z == center[2] and (x - center[0]) % 4 == 0)
                b = light_block if is_light else ceiling_block
                self.world.set_block(x, ceil_y, z, b, play_sound=False, render_immediate=False)

        # 3. Walls & Trim
        for y in range(base_y + 1, ceil_y):
            for x in range(min_x, max_x + 1):
                for z in (min_z, max_z):
                    b = trim_block if (y == base_y + 1 or y == ceil_y - 1) else wall_block
                    self.world.set_block(x, y, z, b, play_sound=False, render_immediate=False)
            for z in range(min_z, max_z + 1):
                for x in (min_x, max_x):
                    b = trim_block if (y == base_y + 1 or y == ceil_y - 1) else wall_block
                    self.world.set_block(x, y, z, b, play_sound=False, render_immediate=False)

        # 4. Standard 2-wide doorway facing towards the center (0, 0)
        door_x = center[0]
        door_z = min_z if center[2] >= 0 else max_z
        self.world.break_block(door_x, base_y + 1, door_z, play_sound=False)
        self.world.break_block(door_x, base_y + 2, door_z, play_sound=False)
        self.world.break_block(door_x + 1, base_y + 1, door_z, play_sound=False)
        self.world.break_block(door_x + 1, base_y + 2, door_z, play_sound=False)

    def build_corridor(
        self,
        start: Tuple[int, int, int],
        end: Tuple[int, int, int],
        width: int = 3,
        floor_block: str = "terracotta_tile",
    ) -> None:
        """Paves a corridor between two coordinates."""
        x0, y0, z0 = start
        x1, y1, z1 = end

        min_x, max_x = min(x0, x1), max(x0, x1)
        min_z, max_z = min(z0, z1), max(z0, z1)

        # Place floor
        for x in range(min_x - width // 2, max_x + width // 2 + 1):
            for z in range(min_z - width // 2, max_z + width // 2 + 1):
                self.world.set_block(x, y0, z, floor_block, play_sound=False, render_immediate=False)
                # Clear pathway above
                for y in range(y0 + 1, y0 + 4):
                    self.world.break_block(x, y, z, play_sound=False)

    def build_workstation(
        self,
        desk_pos: Tuple[int, int, int],
        chair_pos: Optional[Tuple[int, int, int]] = None,
        monitor_pos: Optional[Tuple[int, int, int]] = None,
        desk_block: str = "walnut_panel",
        monitor_block: str = "workstation_monitor",
    ) -> None:
        """Place an office desk with a terminal monitor and chair."""
        dx, dy, dz = desk_pos
        # Desk surface
        self.world.set_block(dx, dy, dz, desk_block, play_sound=False, render_immediate=False)
        self.world.set_block(dx + 1, dy, dz, desk_block, play_sound=False, render_immediate=False)
        # Monitor on top
        mx, my, mz = monitor_pos if monitor_pos else (dx, dy + 1, dz)
        self.world.set_block(mx, my, mz, monitor_block, play_sound=False, render_immediate=False)
        # Chair / seat
        cx, cy, cz = chair_pos if chair_pos else (dx, dy, dz - 1)
        self.world.set_block(cx, cy, cz, "walnut_trim", play_sound=False, render_immediate=False)

    def build_default_hq(self) -> None:
        """Generate the complete 20-room headquarters facility with all 18 workstations."""
        # 1. Main Central Command Center / Grand Atrium: 24x24, 6 blocks high
        self.build_room(
            center=(0, 0, 0),
            width=24,
            length=24,
            height=6,
            floor_block="oak_parquet",
            wall_block="plaster_panel",
            trim_block="walnut_trim",
            ceiling_block="plaster_frame",
            light_block="glow_panel",
        )

        # Central Decision Podium & Command Hub
        self.world.set_block(0, 1, 0, "decision_podium", play_sound=False, render_immediate=False)
        self.world.set_block(0, 1, 3, "console_terminal", play_sound=False, render_immediate=False)
        self.world.set_block(0, 1, -3, "merge_station", play_sound=False, render_immediate=False)

        # North Kanban Task Wall (along back wall z = 12)
        for tx in range(-5, 6):
            for ty in range(2, 5):
                self.world.set_block(tx, ty, 11, "task_board", play_sound=False, render_immediate=False)

        # East Memory Archive Wall (x = 11)
        for tz in range(-4, 5):
            for ty in range(1, 4):
                self.world.set_block(11, ty, tz, "memory_archive", play_sound=False, render_immediate=False)

        # 2. Build connecting corridors radiating from Atrium to Wings
        self.build_corridor((0, 0, 12), (0, 0, 28), width=3)   # North Hall
        self.build_corridor((0, 0, -12), (0, 0, -28), width=3) # South Hall
        self.build_corridor((12, 0, 0), (28, 0, 0), width=3)   # East Hall
        self.build_corridor((-12, 0, 0), (-28, 0, 0), width=3) # West Hall

        # Cross corridors connecting outer offices
        self.build_corridor((-28, 0, 28), (28, 0, 28), width=3)   # North cross
        self.build_corridor((-28, 0, -28), (28, 0, -28), width=3) # South cross
        self.build_corridor((28, 0, -28), (28, 0, 28), width=3)   # East cross
        self.build_corridor((-28, 0, -28), (-28, 0, 28), width=3) # West cross

        # 3. Construct all 20 Specialized Rooms
        for room in room_registry.list_all_rooms():
            self.build_room(
                center=room.center,
                width=room.size[0],
                length=room.size[2],
                height=room.size[1],
                floor_block=room.floor_block,
                wall_block=room.wall_block,
                trim_block=room.trim_block,
            )

            # Build interactive objects in room
            for obj in room.interactive_objects:
                ox, oy, oz = obj["pos"]
                self.world.set_block(ox, oy, oz, obj["type"], play_sound=False, render_immediate=False)

            # Build workstations for assigned agents in room
            for ws in room.workstations:
                self.build_workstation(
                    desk_pos=ws.desk_pos,
                    chair_pos=ws.chair_pos,
                    monitor_pos=ws.monitor_pos,
                )
