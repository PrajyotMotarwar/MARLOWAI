"""Top-down 2D Minecraft-style player controller with block interactions for Marlow AI."""

from typing import Any, List, Optional
from marlow.game.blocks import BlockType, block_registry
from marlow.game.ingame_ui import ingame_ui
from marlow.game.interactive import in_game_modal
from marlow.game.sounds import sound_manager
from marlow.game.world import VoxelWorld


class MarlowPlayer:
    """Player entity handling 2D WASD movement, camera follow/overview zoom, block placement, and hotbar inventory."""

    def __init__(
        self,
        world: VoxelWorld,
        start_pos: tuple = (0, 3, 0),
    ) -> None:
        self.world = world
        self.start_pos = start_pos
        self.pos: List[float] = [float(start_pos[0]), float(start_pos[1]), float(start_pos[2])]
        self.controller: Optional[Any] = None
        self.is_third_person: bool = False  # False = Follow zoom, True = HQ Overview zoom

        # Inventory & Hotbar
        self.hotbar_slots: List[BlockType] = block_registry.get_hotbar_defaults()
        self.selected_slot_index: int = 0

        # UI elements (kept for compatibility with 2D HUD renderer)
        self.hotbar_ui: Optional[Any] = None
        self.crosshair: Optional[Any] = None
        self.status_text: Optional[Any] = None
        self.hand_block: Optional[Any] = None

    @property
    def selected_block(self) -> BlockType:
        return self.hotbar_slots[self.selected_slot_index]

    def setup(self) -> None:
        """Initialize 2D player position and HUD state."""
        self.pos = [float(self.start_pos[0]), float(self.start_pos[1]), float(self.start_pos[2])]
        ingame_ui.setup_hud()

    def move_2d(self, dx: float, dz: float, step: float = 0.35) -> None:
        """Move player smoothly on the 2D HQ floor grid."""
        self.pos[0] = max(-28.0, min(28.0, self.pos[0] + dx * step))
        self.pos[2] = max(-22.0, min(22.0, self.pos[2] + dz * step))

    def _create_hotbar_ui(self) -> None:
        """Reserved hook for hotbar creation in 2D UI."""
        pass

    def _update_hotbar_visuals(self) -> None:
        """No-op hook; 2D renderer reads selected_slot_index and selected_block directly."""
        pass

    def select_slot(self, index: int) -> None:
        """Select a hotbar slot (0 to 8)."""
        if 0 <= index < len(self.hotbar_slots):
            self.selected_slot_index = index
            sound_manager.play("click")
            self._update_hotbar_visuals()

    def toggle_camera_perspective(self) -> None:
        """Toggle between player-follow zoom and full HQ overview zoom in 2D."""
        self.is_third_person = not self.is_third_person
        self._update_hotbar_visuals()
        sound_manager.play("click")

    def handle_input(self, key: str) -> None:
        """Process keyboard and mouse clicks."""
        # If any in-game screen or modal is open, ESC closes it
        if ingame_ui.is_screen_open:
            if key in ("escape", "e", "tab", "k", "m", "c", "h"):
                ingame_ui.close_screen()
                return

        if in_game_modal.is_open:
            if key in ("escape", "e"):
                in_game_modal.close()
                return

        # --- In-Game Screen Hotkeys ---
        if key == "tab":
            ingame_ui.open_roster()
            return
        elif key == "k":
            ingame_ui.open_kanban()
            return
        elif key == "m":
            ingame_ui.open_mission_dispatcher()
            return
        elif key == "c":
            ingame_ui.open_comms_feed()
            return
        elif key == "h":
            ingame_ui.open_help()
            return

        # 1-9 Hotbar selection
        if key in "123456789":
            self.select_slot(int(key) - 1)
            return

        # Camera toggle
        if key == "f5":
            self.toggle_camera_perspective()
            return

        # Mouse scroll hotbar cycle
        if key == "scroll up":
            self.select_slot((self.selected_slot_index - 1) % len(self.hotbar_slots))
            return
        elif key == "scroll down":
            self.select_slot((self.selected_slot_index + 1) % len(self.hotbar_slots))
            return

        # Block placement/break at player's current 2D tile coordinate
        gx, gy, gz = int(round(self.pos[0])), 1, int(round(self.pos[2]))
        if key == "left mouse down":
            self.world.break_block(gx, gy, gz)
        elif key in ("right mouse down", "place"):
            self.world.set_block(gx, gy, gz, self.selected_block.id)

    def _animate_swing(self) -> None:
        """Reserved swing animation hook for 2D tile edits."""
        pass

    def _reset_swing(self) -> None:
        pass

    def _trigger_interaction(self, hit_entity: Any) -> None:
        """Trigger interactive block behavior (terminals, podiums, monitors)."""
        itype = getattr(hit_entity, "interaction_type", "generic")
        sound_manager.play("terminal")

        if itype == "podium":
            sound_manager.play("bell")

        block_id = getattr(hit_entity, "block_type_id", itype)
        # Open in-game interactive terminal modal with action callbacks
        ingame_ui.open_terminal(itype or block_id)

        if self.status_text:
            self.status_text.text = f"Opened {block_id} interface."
