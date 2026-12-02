"""2D Minecraft-Style Agent Character and Animation Engine for Marlow AI."""

import math
from typing import Any, Callable, Dict, List, Optional, Tuple
from marlow.server.protocol import AgentState, Department
from marlow.game.textures import texture_manager


class AgentCharacter:
    """Represents a pixelated 2D Minecraft-style agent with real-time walking & task animations."""

    def __init__(
        self,
        agent_id: str,
        name: str,
        department: Department,
        model_name: str,
        assigned_model: str,
        color_hex: str,
        start_pos: Tuple[float, float, float] = (0.0, 1.0, 0.0),
        workstation_pos: Optional[Tuple[float, float, float]] = None,
    ) -> None:
        self.agent_id = agent_id.lower()
        self.name = name
        self.department = department
        self.model_name = model_name
        self.assigned_model = assigned_model
        self.color_hex = color_hex
        self.start_pos = start_pos
        self.current_pos: Tuple[float, float, float] = start_pos
        self.workstation_pos = workstation_pos or start_pos

        self.current_state: AgentState = AgentState.IDLE
        self.current_activity: str = "Ready for instructions"
        self.current_task_id: Optional[str] = None

        # Navigation & 2D Sprite Animation State
        self.target_pos: Optional[Tuple[float, float, float]] = None
        self.on_reached_callback: Optional[Callable[[], None]] = None
        self.speed: float = 3.2
        self.anim_timer: float = 0.0
        self.is_sitting: bool = False
        self.facing_angle: float = 0.0
        self.walk_phase: float = 0.0
        self.arm_phase: float = 0.0
        self.bounce_offset: float = 0.0
        self.nameplate_color_hex: str = "#94A3B8"
        self.speech_bubble: Optional[str] = None
        self.speech_timer: float = 0.0

        # 2D Canvas Visual References (populated by 2D Tk renderer if attached)
        self.root_entity: Optional[Any] = None
        self.head: Optional[Any] = None
        self.torso: Optional[Any] = None
        self.left_arm: Optional[Any] = None
        self.right_arm: Optional[Any] = None
        self.left_leg: Optional[Any] = None
        self.right_leg: Optional[Any] = None
        self.nameplate: Optional[Any] = None

    def setup(self, parent_entity: Any = None) -> None:
        """Initialize agent sprite metadata and textures for 2D rendering."""
        self.current_pos = self.start_pos
        self.skin_path = texture_manager.get_agent_skin_path(self.agent_id)
        self.update_nameplate()

    def _format_nameplate_text(self) -> str:
        state_str = self.current_state.value.upper()
        task_str = f"[{self.current_task_id}]" if self.current_task_id else ""
        return f"{self.name} • {self.assigned_model}\n{state_str} {task_str}\n{self.current_activity}"

    def say(self, message: str, duration: float = 6.0) -> None:
        """Show a floating speech bubble above the agent in the 2D Minecraft HQ."""
        self.speech_bubble = message
        self.speech_timer = max(1.0, duration)

    def update_nameplate(self) -> None:
        """Update status badge hex color from current AgentState."""
        state_colors = {
            AgentState.IDLE: "#94A3B8",
            AgentState.PAUSED: "#64748B",
            AgentState.THINKING: "#F59E0B",
            AgentState.PLANNING: "#A855F7",
            AgentState.RESEARCHING: "#8B5CF6",
            AgentState.READING: "#8B5CF6",
            AgentState.WORKING: "#38BDF8",
            AgentState.EDITING: "#38BDF8",
            AgentState.RUNNING: "#0EA5E9",
            AgentState.TESTING: "#EC4899",
            AgentState.DEBUGGING: "#F43F5E",
            AgentState.REVIEWING: "#6366F1",
            AgentState.WAITING_USER: "#F97316",
            AgentState.WAITING_FOR_APPROVAL: "#F97316",
            AgentState.CELEBRATING: "#22C55E",
            AgentState.COMPLETED: "#10B981",
            AgentState.DONE: "#10B981",
            AgentState.BLOCKED: "#EF4444",
            AgentState.FAILED: "#DC2626",
            AgentState.ERROR: "#DC2626",
        }
        self.nameplate_color_hex = state_colors.get(self.current_state, "#F8FAFC")

    def set_state(
        self,
        state: AgentState,
        task_id: Optional[str] = None,
        activity: Optional[str] = None,
    ) -> None:
        """Update agent state and synchronize physical behavior."""
        self.current_state = state
        if task_id is not None:
            self.current_task_id = task_id
        if activity is not None:
            self.current_activity = activity

        self.update_nameplate()

        # Physical state behavior
        if state in (
            AgentState.WORKING,
            AgentState.EDITING,
            AgentState.RUNNING,
            AgentState.TESTING,
            AgentState.DEBUGGING,
            AgentState.REVIEWING,
        ):
            if self.workstation_pos:
                self.walk_to(self.workstation_pos, on_reached=self.sit)
        elif state in (AgentState.WAITING_USER, AgentState.WAITING_FOR_APPROVAL):
            self.stand()
        elif state in (AgentState.IDLE, AgentState.DONE, AgentState.COMPLETED, AgentState.PAUSED):
            self.stand()

    def walk_to(
        self,
        target: Tuple[float, float, float],
        on_reached: Optional[Callable[[], None]] = None,
    ) -> None:
        """Initiate autonomous 2D grid navigation toward a coordinate."""
        self.target_pos = target
        self.on_reached_callback = on_reached
        self.stand()

    def sit(self) -> None:
        """Pose the character into a seated position at a workstation."""
        self.is_sitting = True

    def stand(self) -> None:
        """Reset the character to normal standing posture."""
        self.is_sitting = False

    def update(self, dt: float) -> None:
        """Per-frame 2D animation and movement update."""
        self.anim_timer += dt

        if self.speech_timer > 0.0:
            self.speech_timer = max(0.0, self.speech_timer - dt)
            if self.speech_timer <= 0.0:
                self.speech_bubble = None

        # 1. Navigation update in pure Python (used by both headless tests & 2D canvas)
        if self.target_pos:
            tx, ty, tz = self.target_pos
            rx, ry, rz = self.current_pos

            dx = tx - rx
            dz = tz - rz
            dist = math.hypot(dx, dz)

            if dist > 0.15:
                self.facing_angle = math.degrees(math.atan2(dx, dz))
                step = min(dist, self.speed * dt)
                nx = rx + (dx / dist) * step
                nz = rz + (dz / dist) * step
                self.current_pos = (nx, ry, nz)
                self._animate_walk()
                return
            else:
                self.current_pos = self.target_pos
                self.target_pos = None
                self._reset_limbs()
                if self.on_reached_callback:
                    cb = self.on_reached_callback
                    self.on_reached_callback = None
                    cb()

        # 2. State-specific 2D sprite animation phases
        if self.current_state in (AgentState.WORKING, AgentState.EDITING, AgentState.RUNNING, AgentState.DEBUGGING):
            self._animate_type()
        elif self.current_state in (AgentState.THINKING, AgentState.PLANNING, AgentState.RESEARCHING):
            self._animate_think()
        elif self.current_state in (AgentState.TESTING, AgentState.REVIEWING):
            self._animate_work()
        elif self.current_state in (AgentState.CELEBRATING, AgentState.COMPLETED):
            self._animate_celebrate()
        elif self.current_state in (AgentState.WAITING_USER, AgentState.WAITING_FOR_APPROVAL):
            self._animate_talk()
        elif self.current_state in (AgentState.IDLE, AgentState.PAUSED):
            self._animate_idle()

    def _animate_walk(self) -> None:
        self.walk_phase = math.sin(self.anim_timer * 10.0)
        self.arm_phase = -self.walk_phase
        self.bounce_offset = abs(math.cos(self.anim_timer * 10.0)) * 2.0

    def _animate_type(self) -> None:
        """Fast typing motion for 2D workstation sprite."""
        self.arm_phase = math.sin(self.anim_timer * 16.0)
        self.bounce_offset = 0.0

    def _animate_think(self) -> None:
        """Subtle thinking pulse."""
        self.arm_phase = math.sin(self.anim_timer * 2.0) * 0.3
        self.bounce_offset = math.sin(self.anim_timer * 2.5) * 1.0

    def _animate_talk(self) -> None:
        """Conversational gesturing."""
        self.arm_phase = math.sin(self.anim_timer * 6.0) * 0.6
        self.bounce_offset = abs(math.sin(self.anim_timer * 4.0)) * 1.5

    def _animate_work(self) -> None:
        """Inspection motion examining terminal."""
        self.arm_phase = math.sin(self.anim_timer * 6.0) * 0.5
        self.bounce_offset = 0.0

    def _animate_celebrate(self) -> None:
        """Victory bounce with raised arms."""
        self.bounce_offset = abs(math.sin(self.anim_timer * 8.0)) * 5.0
        self.arm_phase = 1.0

    def _animate_idle(self) -> None:
        """Gentle breathing cycle while standing."""
        self.bounce_offset = math.sin(self.anim_timer * 1.5) * 0.5
        if not self.is_sitting:
            self._reset_limbs()

    def _reset_limbs(self) -> None:
        self.walk_phase = 0.0
        self.arm_phase = 0.0
        self.bounce_offset = 0.0
