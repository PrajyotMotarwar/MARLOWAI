"""Agent Manager coordinating all 18 2D Minecraft AI characters and physical headquarters activities."""

from typing import Any, Dict, List, Optional
from marlow.core.bus import global_bus
from marlow.game.characters import AgentCharacter
from marlow.game.rooms import room_registry
from marlow.server.protocol import AgentState, Department


class AgentsManager:
    """Manages spawning, animation ticking, and backend synchronization for all 18 AI characters."""

    def __init__(self) -> None:
        self.agents: Dict[str, AgentCharacter] = {}
        self._init_characters()

    def _init_characters(self) -> None:
        """Instantiate all 18 specialized characters with their roles, models, and workstation anchors."""
        cast_configs = [
            # 1. Marlow (Executive Orchestrator)
            {
                "id": "marlow",
                "name": "Marlow",
                "dept": Department.EXECUTIVE,
                "model": "Gemini 4 Argon",
                "assigned": "gemini-4-argon",
                "color": "#3D4580",
                "start": (0.0, 1.0, 2.0),
            },
            # 2. Tove (Executive Supervisor)
            {
                "id": "tove",
                "name": "Tove",
                "dept": Department.EXECUTIVE,
                "model": "Gemini 4 Argon",
                "assigned": "gemini-4-argon",
                "color": "#556991",
                "start": (0.0, 1.0, -2.0),
            },
            # 3. Juniper (Planning & Research)
            {
                "id": "juniper",
                "name": "Juniper",
                "dept": Department.RESEARCH_ARCH,
                "model": "Gemini 3.8 Flash",
                "assigned": "gemini-3.8-flash",
                "color": "#8E66BF",
                "start": (-28.0, 1.0, 13.0),
            },
            # 4. Alder (System Architecture)
            {
                "id": "alder",
                "name": "Alder",
                "dept": Department.RESEARCH_ARCH,
                "model": "Gemini 4 Argon",
                "assigned": "gemini-4-argon",
                "color": "#2E553C",
                "start": (-28.0, 1.0, -15.0),
            },
            # 5. Kit (Backend Development)
            {
                "id": "kit",
                "name": "Kit",
                "dept": Department.SOFTWARE_DEV,
                "model": "Qwen3-Coder-Next",
                "assigned": "qwen3-coder-next",
                "color": "#3C74B3",
                "start": (-14.0, 1.0, 27.0),
            },
            # 6. Wren (Frontend Development)
            {
                "id": "wren",
                "name": "Wren",
                "dept": Department.SOFTWARE_DEV,
                "model": "Qwen3-Coder-Next",
                "assigned": "qwen3-coder-next",
                "color": "#5AA5CD",
                "start": (14.0, 1.0, 27.0),
            },
            # 7. Birch (Database Development)
            {
                "id": "birch",
                "name": "Birch",
                "dept": Department.SOFTWARE_DEV,
                "model": "DeepSeek-V3.2",
                "assigned": "deepseek-v3.2",
                "color": "#B47332",
                "start": (28.0, 1.0, 27.0),
            },
            # 8. Fern (UI/UX Design)
            {
                "id": "fern",
                "name": "Fern",
                "dept": Department.SOFTWARE_DEV,
                "model": "Gemma 4 E4B",
                "assigned": "gemma-4-e4b",
                "color": "#5F916E",
                "start": (-42.0, 1.0, -1.0),
            },
            # 9. Finch (Testing)
            {
                "id": "finch",
                "name": "Finch",
                "dept": Department.QA,
                "model": "Qwen3-Coder-30B",
                "assigned": "qwen3-coder-30b",
                "color": "#C33C3C",
                "start": (-14.0, 1.0, -27.0),
            },
            # 10. Rowan (Code Review)
            {
                "id": "rowan",
                "name": "Rowan",
                "dept": Department.QA,
                "model": "DeepSeek-V3.2",
                "assigned": "deepseek-v3.2",
                "color": "#783C69",
                "start": (14.0, 1.0, -27.0),
            },
            # 11. Clover (Debugging & Repair)
            {
                "id": "clover",
                "name": "Clover",
                "dept": Department.QA,
                "model": "Qwen3-Coder-Next",
                "assigned": "qwen3-coder-next",
                "color": "#32824B",
                "start": (-28.0, 1.0, -27.0),
            },
            # 12. Sable (Security Analysis)
            {
                "id": "sable",
                "name": "Sable",
                "dept": Department.SECURITY,
                "model": "Gemini 4 Argon",
                "assigned": "gemini-4-argon",
                "color": "#1E2026",
                "start": (28.0, 1.0, -15.0),
            },
            # 13. Moss (DevOps)
            {
                "id": "moss",
                "name": "Moss",
                "dept": Department.INFRA_OPS,
                "model": "Llama 3.3 70B",
                "assigned": "llama-3.3-70b",
                "color": "#5A6946",
                "start": (42.0, 1.0, -15.0),
            },
            # 14. Reed (API Integration)
            {
                "id": "reed",
                "name": "Reed",
                "dept": Department.SOFTWARE_DEV,
                "model": "Qwen3-Coder-30B",
                "assigned": "qwen3-coder-30b",
                "color": "#287882",
                "start": (-28.0, 1.0, 27.0),
            },
            # 15. Bramble (AI/ML Development)
            {
                "id": "bramble",
                "name": "Bramble",
                "dept": Department.AI_ML,
                "model": "Gemma 4 E4B",
                "assigned": "gemma-4-e4b",
                "color": "#5F3787",
                "start": (28.0, 1.0, 13.0),
            },
            # 16. Maple (Data Engineering)
            {
                "id": "maple",
                "name": "Maple",
                "dept": Department.INFRA_OPS,
                "model": "DeepSeek-V3.2",
                "assigned": "deepseek-v3.2",
                "color": "#B95F37",
                "start": (42.0, 1.0, 13.0),
            },
            # 17. Ash (Performance Analysis)
            {
                "id": "ash",
                "name": "Ash",
                "dept": Department.QA,
                "model": "Gemini 3.8 Flash",
                "assigned": "gemini-3.8-flash",
                "color": "#737D87",
                "start": (28.0, 1.0, -27.0),
            },
            # 18. Piper (Documentation)
            {
                "id": "piper",
                "name": "Piper",
                "dept": Department.DOCUMENTATION,
                "model": "Llama 3.3 8B",
                "assigned": "llama-3.3-8b",
                "color": "#D7C3A0",
                "start": (-42.0, 1.0, 13.0),
            },
        ]

        for cfg in cast_configs:
            ws = room_registry.get_workstation(cfg["id"])
            ws_pos = ws.chair_pos if ws else cfg["start"]

            char = AgentCharacter(
                agent_id=cfg["id"],
                name=cfg["name"],
                department=cfg["dept"],
                model_name=cfg["model"],
                assigned_model=cfg["assigned"],
                color_hex=cfg["color"],
                start_pos=cfg["start"],
                workstation_pos=ws_pos,
            )
            self.agents[cfg["id"]] = char

    def spawn_all(self, parent_entity: Any = None) -> None:
        """Spawn all 18 agent characters into the 2D Minecraft scene."""
        for char in self.agents.values():
            char.setup(parent_entity=parent_entity)

    def update_all(self, dt: float) -> None:
        """Advance animations and movements for all 18 characters."""
        for char in self.agents.values():
            char.update(dt)

    def get_agent(self, agent_id: str) -> Optional[AgentCharacter]:
        return self.agents.get(agent_id.lower())

    def list_agents(self) -> List[AgentCharacter]:
        return list(self.agents.values())

    def sync_agent_state(
        self,
        agent_id: str,
        state: AgentState,
        task_id: Optional[str] = None,
        activity: Optional[str] = None,
        area: Optional[str] = None,
    ) -> bool:
        """Synchronize an agent's state and office destination from backend orchestration."""
        agent = self.get_agent(agent_id)
        if not agent:
            return False

        agent.set_state(state, task_id=task_id, activity=activity)
        if area:
            target = get_office_target(agent_id, area, state)
            if target:
                agent.walk_to((target[0], 0.0, target[1]))
        return True

    def reset_states(self) -> None:
        """Reset all 18 characters cleanly back to IDLE at their starting coordinates."""
        for agent in self.agents.values():
            agent.current_task_id = None
            agent.set_state(AgentState.IDLE, task_id=None, activity="Ready for instructions")
            agent.current_pos = agent.start_pos
            agent.target_pos = None


# Canonical 9-Area Warm Studio Office anchors shared between Python backend & 3D frontend
OFFICE_AGENT_ANCHORS: Dict[str, Dict[str, Any]] = {
    # AREA 1 - Executive Office
    "marlow": {"x": -2.5, "z": -8.5, "yaw": 3.14159, "area": "executive_office"},
    "tove": {"x": 2.5, "z": -8.5, "yaw": 3.14159, "area": "executive_office"},
    # AREA 2 - Research and Architecture
    "juniper": {"x": -16.5, "z": -8.5, "yaw": 3.14159, "area": "research_architecture"},
    "alder": {"x": -11.0, "z": -8.5, "yaw": 3.14159, "area": "research_architecture"},
    # AREA 3 - Development Department (5 Developers)
    "kit": {"x": -13.2, "z": -2.5, "yaw": 1.5708, "area": "development_department"},
    "birch": {"x": -13.2, "z": 1.0, "yaw": 1.5708, "area": "development_department"},
    "reed": {"x": -13.2, "z": 4.2, "yaw": 1.5708, "area": "development_department"},
    "wren": {"x": -8.8, "z": -2.5, "yaw": -1.5708, "area": "development_department"},
    "fern": {"x": -8.8, "z": 1.0, "yaw": -1.5708, "area": "development_department"},
    # AREA 4 - Quality Assurance (4 QA Engineers)
    "finch": {"x": 10.2, "z": -1.5, "yaw": 1.5708, "area": "quality_assurance"},
    "clover": {"x": 10.2, "z": 2.0, "yaw": 1.5708, "area": "quality_assurance"},
    "rowan": {"x": 14.8, "z": -1.5, "yaw": -1.5708, "area": "quality_assurance"},
    "ash": {"x": 14.8, "z": 2.0, "yaw": -1.5708, "area": "quality_assurance"},
    # AREA 5 - Security Office
    "sable": {"x": 10.0, "z": -8.5, "yaw": 3.14159, "area": "security_office"},
    # AREA 6 - Infrastructure & Operations
    "moss": {"x": 16.2, "z": -8.2, "yaw": 1.5708, "area": "infrastructure"},
    "maple": {"x": 16.2, "z": -4.8, "yaw": 1.5708, "area": "infrastructure"},
    # AREA 7 - AI and ML Lab
    "bramble": {"x": 15.5, "z": 9.2, "yaw": 0.0, "area": "ai_ml_lab"},
    # AREA 8 - Documentation Library & Memory Archive
    "piper": {"x": -17.8, "z": 0.5, "yaw": -1.5708, "area": "documentation_library"},
}

OFFICE_ZONE_SPOTS: Dict[str, List[float]] = {
    "executive_office": [0.0, -7.2],
    "research_architecture": [-13.5, -7.2],
    "development_department": [-11.0, 0.5],
    "quality_assurance": [18.0, 0.5],
    "security_office": [10.0, -7.2],
    "infrastructure": [17.8, -6.5],
    "ai_ml_lab": [15.5, 9.2],
    "documentation_library": [-17.8, 0.5],
    "common_lounge": [-12.5, 8.8],
    "meeting_room": [0.0, 2.2],
    "goal_atrium": [0.0, 9.2],
    "task_wall": [-4.4, 11.0],
    "decision_podium": [4.2, 11.0],
}


def get_office_target(
    agent_id: str,
    area: Optional[str] = None,
    state: Optional[AgentState] = None,
) -> List[float]:
    """Resolve authoritative (x, y, z) target inside the 9-Area Warm Studio Office."""
    aid = agent_id.lower()
    anchor = OFFICE_AGENT_ANCHORS.get(aid, {"x": 0.0, "z": 0.0, "area": "meeting_room"})
    if state in (AgentState.WAITING_USER, AgentState.WAITING_FOR_APPROVAL):
        spot = OFFICE_ZONE_SPOTS["decision_podium"]
        return [spot[0], 0.0, spot[1]]
    if state == AgentState.CELEBRATING:
        return [anchor["x"], 0.0, anchor["z"]]
    if area and area in OFFICE_ZONE_SPOTS and area != anchor.get("area"):
        spot = OFFICE_ZONE_SPOTS[area]
        return [spot[0], 0.0, spot[1]]
    return [anchor["x"], 0.0, anchor["z"]]


agents_manager = AgentsManager()
