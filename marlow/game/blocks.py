"""Block definitions and registry for the Marlow AI Voxel Headquarters."""

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class BlockType:
    id: str
    name: str
    texture: str
    color: str = "#FFFFFF"
    is_solid: bool = True
    is_interactive: bool = False
    is_emissive: bool = False
    interaction_type: Optional[str] = None


class BlockRegistry:
    """Central registry of all placeable, breakable, and interactive block types."""

    def __init__(self) -> None:
        self._blocks: Dict[str, BlockType] = {}
        self._init_standard_blocks()

    def _init_standard_blocks(self) -> None:
        blocks = [
            BlockType(
                id="oak_parquet",
                name="Oak Parquet",
                texture="oak_parquet.png",
                color="#C5A073",
            ),
            BlockType(
                id="walnut_panel",
                name="Walnut Panel",
                texture="walnut_panel.png",
                color="#533B2C",
            ),
            BlockType(
                id="walnut_trim",
                name="Walnut Trim",
                texture="walnut_trim.png",
                color="#664936",
            ),
            BlockType(
                id="plaster_panel",
                name="Office Plaster",
                texture="plaster_panel.png",
                color="#E4E2DC",
            ),
            BlockType(
                id="plaster_frame",
                name="Plaster Frame",
                texture="plaster_frame.png",
                color="#CDC9BE",
            ),
            BlockType(
                id="terracotta_tile",
                name="Terracotta Tile",
                texture="terracotta_tile.png",
                color="#A95B42",
            ),
            BlockType(
                id="glow_panel",
                name="Glow Panel",
                texture="glow_panel.png",
                color="#FFF3B0",
                is_emissive=True,
            ),
            BlockType(
                id="glass_panel",
                name="Glass Window",
                texture="plaster_panel.png",  # fallback or semi-transparent
                color="#BCE6FF",
                is_solid=True,
            ),
            BlockType(
                id="console_terminal",
                name="Command Console",
                texture="console_front.png",
                color="#283238",
                is_interactive=True,
                interaction_type="console",
            ),
            BlockType(
                id="decision_podium",
                name="Decision Podium",
                texture="decision_podium_front.png",
                color="#D69F3D",
                is_interactive=True,
                interaction_type="podium",
            ),
            BlockType(
                id="task_board",
                name="Task Kanban Board",
                texture="task_board_surface.png",
                color="#3D3A38",
                is_interactive=True,
                interaction_type="taskboard",
            ),
            BlockType(
                id="workstation_monitor",
                name="Agent Monitor",
                texture="monitor_screen_on.png",
                color="#1E293B",
                is_interactive=True,
                interaction_type="monitor",
            ),
            BlockType(
                id="memory_archive",
                name="Memory Archive",
                texture="memory_archive_front.png",
                color="#475569",
                is_interactive=True,
                interaction_type="memory_archive",
            ),
            BlockType(
                id="merge_station",
                name="Merge Station",
                texture="merge_station_top.png",
                color="#0EA5E9",
                is_interactive=True,
                interaction_type="merge",
            ),
            # --- 15 Specialized Interactive Headquarters Objects ---
            BlockType(
                id="ai_research_terminal",
                name="AI Research Terminal",
                texture="console_front.png",
                color="#8E66BF",
                is_interactive=True,
                interaction_type="research_terminal",
            ),
            BlockType(
                id="dev_computer",
                name="Development Computer",
                texture="monitor_screen_on.png",
                color="#3C74B3",
                is_interactive=True,
                interaction_type="dev_computer",
            ),
            BlockType(
                id="testing_computer",
                name="Testing Computer",
                texture="monitor_screen_on.png",
                color="#E76F51",
                is_interactive=True,
                interaction_type="testing_computer",
            ),
            BlockType(
                id="security_scanner",
                name="Security Scanner",
                texture="console_front.png",
                color="#C0392B",
                is_interactive=True,
                interaction_type="security_scanner",
            ),
            BlockType(
                id="database_terminal",
                name="Database Terminal",
                texture="console_front.png",
                color="#B47332",
                is_interactive=True,
                interaction_type="database_terminal",
            ),
            BlockType(
                id="deployment_console",
                name="Deployment Console",
                texture="console_front.png",
                color="#27AE60",
                is_interactive=True,
                interaction_type="deployment_console",
            ),
            BlockType(
                id="communication_hub",
                name="Communication Hub",
                texture="console_front.png",
                color="#2980B9",
                is_interactive=True,
                interaction_type="communication_hub",
            ),
            BlockType(
                id="project_hologram",
                name="Project Hologram",
                texture="glow_panel.png",
                color="#00FFFF",
                is_interactive=True,
                is_emissive=True,
                interaction_type="project_hologram",
            ),
            BlockType(
                id="server_rack",
                name="Server Rack",
                texture="console_front.png",
                color="#2C3E50",
                is_interactive=True,
                interaction_type="server_rack",
            ),
            BlockType(
                id="analytics_monitor",
                name="Analytics Monitor",
                texture="monitor_screen_on.png",
                color="#F39C12",
                is_interactive=True,
                interaction_type="analytics_monitor",
            ),
            BlockType(
                id="agent_info_terminal",
                name="Agent Information Terminal",
                texture="console_front.png",
                color="#9B59B6",
                is_interactive=True,
                interaction_type="agent_info_terminal",
            ),
            BlockType(
                id="task_management_board",
                name="Task Management Board",
                texture="task_board_surface.png",
                color="#34495E",
                is_interactive=True,
                interaction_type="task_board",
            ),
            BlockType(
                id="conference_table",
                name="Conference Table",
                texture="walnut_panel.png",
                color="#533B2C",
                is_interactive=True,
                interaction_type="conference_table",
            ),
            BlockType(
                id="showcase_display",
                name="Project Showcase Display",
                texture="glow_panel.png",
                color="#1ABC9C",
                is_interactive=True,
                is_emissive=True,
                interaction_type="showcase_display",
            ),
        ]

        for b in blocks:
            self._blocks[b.id] = b

    def get(self, block_id: str) -> Optional[BlockType]:
        return self._blocks.get(block_id)

    def require(self, block_id: str) -> BlockType:
        block = self.get(block_id)
        if not block:
            raise KeyError(f"Block '{block_id}' not found in registry.")
        return block

    def list_all(self) -> List[BlockType]:
        return list(self._blocks.values())

    def get_hotbar_defaults(self) -> List[BlockType]:
        """Returns 9 default blocks for the player's hotbar."""
        keys = [
            "oak_parquet",
            "walnut_panel",
            "walnut_trim",
            "plaster_panel",
            "plaster_frame",
            "glow_panel",
            "console_terminal",
            "decision_podium",
            "task_board",
        ]
        return [self.require(k) for k in keys]


block_registry = BlockRegistry()
