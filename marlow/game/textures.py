"""Texture manager and loader for the Marlow AI Voxel Game."""

from pathlib import Path
from typing import Dict, Optional


class TextureManager:
    """Resolves and loads block, entity, and GUI textures from assets."""

    def __init__(self, assets_dir: Optional[Path] = None) -> None:
        self.assets_dir = assets_dir or (Path(__file__).parent / "assets")
        self.block_textures_dir = self.assets_dir / "textures" / "block"
        self.entity_textures_dir = self.assets_dir / "textures" / "entity"
        self._cache: Dict[str, str] = {}

    def get_block_texture_path(self, filename: str) -> Optional[str]:
        """Return the absolute path string for a block texture, or None if not found."""
        if filename in self._cache:
            return self._cache[filename]

        target = self.block_textures_dir / filename
        if target.exists():
            resolved = str(target.resolve())
            self._cache[filename] = resolved
            return resolved

        # Try without extension
        target_png = self.block_textures_dir / f"{filename}.png"
        if target_png.exists():
            resolved = str(target_png.resolve())
            self._cache[filename] = resolved
            return resolved

        return None

    def get_agent_skin_path(self, agent_id: str) -> Optional[str]:
        """Return the path to an agent's skin texture."""
        target = self.entity_textures_dir / "agent" / f"{agent_id.lower()}.png"
        if target.exists():
            return str(target.resolve())
        return None


texture_manager = TextureManager()
