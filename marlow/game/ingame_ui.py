"""Full In-Game UI, HUD, and Interactive Screens Suite for Marlow AI 2D Minecraft HQ.

Implements complete Minecraft-style in-game management:
- Top Organization HUD Bar (Active Agents, Tasks, Clock, Hotkeys)
- Tab: In-Game 18-Agent Roster Screen
- K: In-Game Kanban Task Board Screen
- M: In-Game Mission / Goal Dispatcher Screen
- C: In-Game Cross-Department Communication Feed Screen
- H: In-Game Controls & Keymap Reference Screen
- Interactive 15-Terminal Action Execution & Decision Podium Modal
"""

import logging
from typing import Any, Dict, List, Optional
from marlow.ai.agents import AGENT_PROFILES
from marlow.game.interactive import interactive_registry
from marlow.game.net_client import voxel_net_client
from marlow.game.sounds import sound_manager

logger = logging.getLogger("marlow.game.ingame_ui")


class InGameUISuite:
    """Coordinates all 2D screen overlays, HUD summaries, and interactive modals for 2D Minecraft HQ."""

    def __init__(self) -> None:
        self.active_screen: Optional[str] = None  # None, 'roster', 'kanban', 'mission', 'comms', 'help', 'terminal'
        self.hud_entity: Optional[Any] = None
        self.screen_entity: Optional[Any] = None
        self.hud_text: Optional[str] = None
        self.active_terminal_id: Optional[str] = None
        self.active_payload: Optional[Dict[str, Any]] = None
        self.recent_logs: List[str] = [
            "[System] Marlow AI Organization 2D Minecraft HQ initialized.",
            "[Marlow] Executive leadership standing by for project goals.",
            "[Tove] All 18 agent workstations online across 8 departments.",
        ]

    @property
    def is_screen_open(self) -> bool:
        return self.active_screen is not None

    def setup_hud(self) -> None:
        """Initialize persistent HUD status banner text."""
        if not self.hud_text:
            self.hud_text = (
                "MARLOW AI | Agents: 18/18 Active | [TAB] Roster  [K] Kanban  "
                "[M] Dispatch Goal  [C] Comms  [H] Help  [E] Terminals"
            )

    def update_hud(self, active_count: int = 18, tasks_count: int = 0, tokens: int = 0, clock: str = "12:00") -> None:
        """Update HUD bar telemetry string."""
        self.hud_text = (
            f"MARLOW AI  {clock} | Agents: {active_count}/18 | Tasks: {tasks_count} | "
            f"[TAB] Roster  [K] Kanban  [M] Mission  [C] Comms  [H] Help"
        )

    def close_screen(self) -> None:
        """Close whichever screen or modal is currently open."""
        if not self.active_screen:
            return
        self.active_screen = None
        self.active_terminal_id = None
        self.active_payload = None
        self.screen_entity = None

    def open_roster(self) -> None:
        """Open or toggle 18-agent roster screen."""
        if self.active_screen == "roster":
            self.close_screen()
            return
        self.close_screen()
        self.active_screen = "roster"
        self.active_payload = {
            "title": "18 SPECIALIZED AI AGENTS ROSTER",
            "agents": [
                {
                    "id": p.id,
                    "name": p.name,
                    "title": p.title,
                    "department": p.department.value,
                    "model": p.default_model,
                }
                for p in AGENT_PROFILES.values()
            ],
        }
        sound_manager.play("click")

    def open_kanban(self) -> None:
        """Open or toggle 4-column in-game Kanban task board."""
        if self.active_screen == "kanban":
            self.close_screen()
            return
        self.close_screen()
        self.active_screen = "kanban"
        tasks = list(voxel_net_client.cached_tasks.values())
        self.active_payload = {
            "title": "IN-GAME KANBAN TASK BOARD",
            "todo": [t for t in tasks if t.get("status") == "todo"],
            "doing": [t for t in tasks if t.get("status") in ("doing", "in_progress")],
            "review": [t for t in tasks if t.get("status") == "review"],
            "done": [t for t in tasks if t.get("status") == "done"],
        }
        sound_manager.play("click")

    def open_mission_dispatcher(self) -> None:
        """Open or toggle in-game Goal / Mission dispatcher screen."""
        if self.active_screen == "mission":
            self.close_screen()
            return
        self.close_screen()
        self.active_screen = "mission"
        self.active_payload = {
            "title": "EXECUTIVE GOAL DISPATCHER",
            "default_prompt": "Build a high-performance JWT auth microservice with rate limiting",
        }
        sound_manager.play("terminal")

    def dispatch_mission(self, goal_text: str) -> str:
        """Send a mission prompt over the WebSocket client."""
        cleaned = goal_text.strip()
        if not cleaned:
            return "Error: Goal prompt cannot be empty."
        voxel_net_client.submit_goal(title=cleaned[:40], prompt=cleaned)
        self.recent_logs.append(f"[Mission] Dispatched new goal: '{cleaned[:45]}'")
        sound_manager.play("bell")
        return "Goal dispatched! Marlow is coordinating the 18 agents."

    def open_comms_feed(self) -> None:
        """Open or toggle real-time cross-department agent messages."""
        if self.active_screen == "comms":
            self.close_screen()
            return
        self.close_screen()
        self.active_screen = "comms"
        self.active_payload = {
            "title": "REAL-TIME AGENT COMMUNICATIONS FEED",
            "logs": list(self.recent_logs[-12:]),
        }
        sound_manager.play("click")

    def open_help(self) -> None:
        """Open or toggle 2D Minecraft HQ keyboard controls & guide."""
        if self.active_screen == "help":
            self.close_screen()
            return
        self.close_screen()
        self.active_screen = "help"
        self.active_payload = {
            "title": "MARLOW AI - 2D MINECRAFT HQ CONTROLS",
            "controls": [
                ("W / A / S / D", "Walk player around the 2D Minecraft HQ"),
                ("E / Click", "Interact with nearby Terminal or inspect Agent"),
                ("1 - 9", "Select block from 9-slot hotbar"),
                ("F5", "Toggle Follow Zoom / Full HQ Overview"),
                ("TAB", "Open 18-Agent Organization Roster Screen"),
                ("K", "Open In-Game Kanban Task Board Screen"),
                ("M", "Open In-Game Mission / Goal Dispatcher"),
                ("C", "Open Live Communication Feed"),
                ("H / ESC", "Toggle Help / Close Active Screen"),
            ],
        }
        sound_manager.play("click")

    def open_terminal(self, object_id: str) -> None:
        """Open an action execution terminal for any of the 15 HQ objects."""
        self.close_screen()
        self.active_screen = "terminal"
        self.active_terminal_id = object_id
        self.active_payload = interactive_registry.get_state_payload(object_id)
        sound_manager.play("terminal")

    def execute_terminal_action(self, object_id: str, act_id: str, act_label: str) -> str:
        """Execute a terminal action over the backend client and log feedback."""
        sound_manager.play("click")
        voxel_net_client.trigger_action(object_id, act_id)
        msg = f"[Terminal] {object_id} -> executed {act_label}"
        self.recent_logs.append(msg)
        return f"Executed: {act_label} on {object_id}."


ingame_ui = InGameUISuite()
