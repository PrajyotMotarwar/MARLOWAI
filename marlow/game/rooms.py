"""20-Room Virtual Headquarters Spatial Registry and Workstation Directory."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
from marlow.server.protocol import Department


@dataclass
class Workstation:
    agent_id: str
    desk_pos: Tuple[int, int, int]
    chair_pos: Tuple[int, int, int]
    monitor_pos: Tuple[int, int, int]
    label: str


@dataclass
class RoomDefinition:
    room_id: int
    name: str
    department: Department
    center: Tuple[int, int, int]
    size: Tuple[int, int, int]  # width, height, length
    floor_block: str
    wall_block: str
    trim_block: str
    assigned_agents: List[str]
    interactive_objects: List[Dict[str, Any]] = field(default_factory=list)
    workstations: List[Workstation] = field(default_factory=list)

    @property
    def bounds(self) -> Tuple[int, int, int, int, int, int]:
        """Returns (min_x, max_x, min_y, max_y, min_z, max_z)."""
        hw = self.size[0] // 2
        hl = self.size[2] // 2
        return (
            self.center[0] - hw,
            self.center[0] + hw,
            self.center[1],
            self.center[1] + self.size[1],
            self.center[2] - hl,
            self.center[2] + hl,
        )

    def contains(self, x: float, y: float, z: float) -> bool:
        min_x, max_x, min_y, max_y, min_z, max_z = self.bounds
        return (min_x <= x <= max_x) and (min_y <= y <= max_y) and (min_z <= z <= max_z)


class RoomRegistry:
    """Directory of all 20 specialized rooms and 18 agent workstations."""

    def __init__(self) -> None:
        self.rooms: Dict[int, RoomDefinition] = {}
        self.workstations: Dict[str, Workstation] = {}
        self._init_rooms()

    def _init_rooms(self) -> None:
        room_list = [
            # 1. Executive Office (Level 2: 0, 7, 0)
            RoomDefinition(
                room_id=1,
                name="Executive Office",
                department=Department.EXECUTIVE,
                center=(0, 7, 0),
                size=(16, 5, 16),
                floor_block="oak_parquet",
                wall_block="walnut_panel",
                trim_block="walnut_trim",
                assigned_agents=["marlow", "tove"],
                workstations=[
                    Workstation("marlow", (2, 8, 2), (2, 8, 1), (2, 9, 2), "Marlow Orchestrator Desk"),
                    Workstation("tove", (-2, 8, 2), (-2, 8, 1), (-2, 9, 2), "Tove Supervisor Desk"),
                ],
                interactive_objects=[
                    {"type": "console_terminal", "pos": (0, 8, 4), "name": "Executive Command Hub"},
                ],
            ),
            # 2. Research Laboratory (West: -28, 0, 14)
            RoomDefinition(
                room_id=2,
                name="Research Laboratory",
                department=Department.RESEARCH_ARCH,
                center=(-28, 0, 14),
                size=(14, 5, 14),
                floor_block="terracotta_tile",
                wall_block="plaster_panel",
                trim_block="walnut_trim",
                assigned_agents=["juniper"],
                workstations=[
                    Workstation("juniper", (-28, 1, 14), (-28, 1, 13), (-28, 2, 14), "Juniper Research Desk"),
                ],
                interactive_objects=[
                    {"type": "console_terminal", "pos": (-26, 1, 16), "name": "AI Research Terminal"},
                ],
            ),
            # 3. Architecture Room (West: -28, 0, -14)
            RoomDefinition(
                room_id=3,
                name="Architecture Room",
                department=Department.RESEARCH_ARCH,
                center=(-28, 0, -14),
                size=(14, 5, 14),
                floor_block="oak_parquet",
                wall_block="plaster_frame",
                trim_block="walnut_trim",
                assigned_agents=["alder"],
                workstations=[
                    Workstation("alder", (-28, 1, -14), (-28, 1, -15), (-28, 2, -14), "Alder Architecture Desk"),
                ],
                interactive_objects=[
                    {"type": "task_board", "pos": (-33, 2, -14), "name": "RFC Design Board"},
                ],
            ),
            # 4. Backend Development Office (North: -14, 0, 28)
            RoomDefinition(
                room_id=4,
                name="Backend Development Office",
                department=Department.SOFTWARE_DEV,
                center=(-14, 0, 28),
                size=(14, 5, 14),
                floor_block="oak_parquet",
                wall_block="plaster_panel",
                trim_block="walnut_trim",
                assigned_agents=["kit"],
                workstations=[
                    Workstation("kit", (-14, 1, 28), (-14, 1, 27), (-14, 2, 28), "Kit Backend Desk"),
                ],
                interactive_objects=[
                    {"type": "console_terminal", "pos": (-12, 1, 30), "name": "Backend Dev Terminal"},
                ],
            ),
            # 5. Frontend Development Office (North: 14, 0, 28)
            RoomDefinition(
                room_id=5,
                name="Frontend Development Office",
                department=Department.SOFTWARE_DEV,
                center=(14, 0, 28),
                size=(14, 5, 14),
                floor_block="oak_parquet",
                wall_block="plaster_panel",
                trim_block="walnut_trim",
                assigned_agents=["wren"],
                workstations=[
                    Workstation("wren", (14, 1, 28), (14, 1, 27), (14, 2, 28), "Wren Frontend Desk"),
                ],
                interactive_objects=[
                    {"type": "console_terminal", "pos": (12, 1, 30), "name": "Frontend Dev Terminal"},
                ],
            ),
            # 6. Database Laboratory (North Outer: 28, 0, 28)
            RoomDefinition(
                room_id=6,
                name="Database Laboratory",
                department=Department.SOFTWARE_DEV,
                center=(28, 0, 28),
                size=(12, 5, 12),
                floor_block="terracotta_tile",
                wall_block="walnut_panel",
                trim_block="walnut_trim",
                assigned_agents=["birch"],
                workstations=[
                    Workstation("birch", (28, 1, 28), (28, 1, 27), (28, 2, 28), "Birch DB Desk"),
                ],
                interactive_objects=[
                    {"type": "console_terminal", "pos": (26, 1, 30), "name": "Database Terminal"},
                ],
            ),
            # 7. UI/UX Design Studio (West: -42, 0, 0)
            RoomDefinition(
                room_id=7,
                name="UI/UX Design Studio",
                department=Department.SOFTWARE_DEV,
                center=(-42, 0, 0),
                size=(12, 5, 12),
                floor_block="oak_parquet",
                wall_block="plaster_panel",
                trim_block="walnut_trim",
                assigned_agents=["fern"],
                workstations=[
                    Workstation("fern", (-42, 1, 0), (-42, 1, -1), (-42, 2, 0), "Fern UI/UX Desk"),
                ],
            ),
            # 8. Testing Laboratory (South: -14, 0, -28)
            RoomDefinition(
                room_id=8,
                name="Testing Laboratory",
                department=Department.QA,
                center=(-14, 0, -28),
                size=(14, 5, 14),
                floor_block="terracotta_tile",
                wall_block="plaster_frame",
                trim_block="walnut_trim",
                assigned_agents=["finch"],
                workstations=[
                    Workstation("finch", (-14, 1, -28), (-14, 1, -27), (-14, 2, -28), "Finch Testing Desk"),
                ],
                interactive_objects=[
                    {"type": "console_terminal", "pos": (-12, 1, -30), "name": "Testing Computer"},
                ],
            ),
            # 9. Code Review Room (South: 14, 0, -28)
            RoomDefinition(
                room_id=9,
                name="Code Review Room",
                department=Department.QA,
                center=(14, 0, -28),
                size=(14, 5, 14),
                floor_block="oak_parquet",
                wall_block="plaster_panel",
                trim_block="walnut_trim",
                assigned_agents=["rowan"],
                workstations=[
                    Workstation("rowan", (14, 1, -28), (14, 1, -27), (14, 2, -28), "Rowan Review Desk"),
                ],
                interactive_objects=[
                    {"type": "merge_station", "pos": (14, 1, -26), "name": "Code Review Merge Station"},
                ],
            ),
            # 10. Debugging Laboratory (South Outer: -28, 0, -28)
            RoomDefinition(
                room_id=10,
                name="Debugging Laboratory",
                department=Department.QA,
                center=(-28, 0, -28),
                size=(12, 5, 12),
                floor_block="terracotta_tile",
                wall_block="plaster_panel",
                trim_block="walnut_trim",
                assigned_agents=["clover"],
                workstations=[
                    Workstation("clover", (-28, 1, -28), (-28, 1, -27), (-28, 2, -28), "Clover Debugging Desk"),
                ],
            ),
            # 11. Security Center (East: 28, 0, -14)
            RoomDefinition(
                room_id=11,
                name="Security Center",
                department=Department.SECURITY,
                center=(28, 0, -14),
                size=(14, 5, 14),
                floor_block="terracotta_tile",
                wall_block="walnut_panel",
                trim_block="walnut_trim",
                assigned_agents=["sable"],
                workstations=[
                    Workstation("sable", (28, 1, -14), (28, 1, -15), (28, 2, -14), "Sable Security Desk"),
                ],
                interactive_objects=[
                    {"type": "console_terminal", "pos": (30, 1, -14), "name": "Security Scanner"},
                ],
            ),
            # 12. Server Room (East Outer: 42, 0, -14)
            RoomDefinition(
                room_id=12,
                name="Server Room",
                department=Department.INFRA_OPS,
                center=(42, 0, -14),
                size=(12, 5, 12),
                floor_block="terracotta_tile",
                wall_block="walnut_panel",
                trim_block="walnut_trim",
                assigned_agents=["moss"],
                workstations=[
                    Workstation("moss", (42, 1, -14), (42, 1, -15), (42, 2, -14), "Moss DevOps Desk"),
                ],
                interactive_objects=[
                    {"type": "console_terminal", "pos": (44, 1, -14), "name": "Deployment Console"},
                ],
            ),
            # 13. API Integration Room (North Outer: -28, 0, 28)
            RoomDefinition(
                room_id=13,
                name="API Integration Room",
                department=Department.SOFTWARE_DEV,
                center=(-28, 0, 28),
                size=(12, 5, 12),
                floor_block="oak_parquet",
                wall_block="plaster_panel",
                trim_block="walnut_trim",
                assigned_agents=["reed"],
                workstations=[
                    Workstation("reed", (-28, 1, 28), (-28, 1, 27), (-28, 2, 28), "Reed API Desk"),
                ],
            ),
            # 14. AI/ML Innovation Laboratory (East: 28, 0, 14)
            RoomDefinition(
                room_id=14,
                name="AI/ML Innovation Laboratory",
                department=Department.AI_ML,
                center=(28, 0, 14),
                size=(14, 5, 14),
                floor_block="oak_parquet",
                wall_block="plaster_frame",
                trim_block="walnut_trim",
                assigned_agents=["bramble"],
                workstations=[
                    Workstation("bramble", (28, 1, 14), (28, 1, 13), (28, 2, 14), "Bramble AI/ML Desk"),
                ],
            ),
            # 15. Data Engineering Department (East Outer: 42, 0, 14)
            RoomDefinition(
                room_id=15,
                name="Data Engineering Department",
                department=Department.INFRA_OPS,
                center=(42, 0, 14),
                size=(12, 5, 12),
                floor_block="terracotta_tile",
                wall_block="plaster_panel",
                trim_block="walnut_trim",
                assigned_agents=["maple"],
                workstations=[
                    Workstation("maple", (42, 1, 14), (42, 1, 13), (42, 2, 14), "Maple Data Desk"),
                ],
            ),
            # 16. Performance Analysis Room (South Outer: 28, 0, -28)
            RoomDefinition(
                room_id=16,
                name="Performance Analysis Room",
                department=Department.QA,
                center=(28, 0, -28),
                size=(12, 5, 12),
                floor_block="terracotta_tile",
                wall_block="plaster_frame",
                trim_block="walnut_trim",
                assigned_agents=["ash"],
                workstations=[
                    Workstation("ash", (28, 1, -28), (28, 1, -27), (28, 2, -28), "Ash Performance Desk"),
                ],
            ),
            # 17. Digital Library (West Outer: -42, 0, 14)
            RoomDefinition(
                room_id=17,
                name="Digital Library",
                department=Department.DOCUMENTATION,
                center=(-42, 0, 14),
                size=(14, 5, 14),
                floor_block="oak_parquet",
                wall_block="walnut_panel",
                trim_block="walnut_trim",
                assigned_agents=["piper"],
                workstations=[
                    Workstation("piper", (-42, 1, 14), (-42, 1, 13), (-42, 2, 14), "Piper Documentation Desk"),
                ],
                interactive_objects=[
                    {"type": "memory_archive", "pos": (-42, 1, 17), "name": "Documentation Archive"},
                ],
            ),
            # 18. Conference Room (Level 2: -18, 7, 0)
            RoomDefinition(
                room_id=18,
                name="Conference Room",
                department=Department.EXECUTIVE,
                center=(-18, 7, 0),
                size=(14, 5, 14),
                floor_block="oak_parquet",
                wall_block="plaster_frame",
                trim_block="walnut_trim",
                assigned_agents=[],
            ),
            # 19. Project Showcase Room (Level 2: 18, 7, 0)
            RoomDefinition(
                room_id=19,
                name="Project Showcase Room",
                department=Department.EXECUTIVE,
                center=(18, 7, 0),
                size=(14, 5, 14),
                floor_block="oak_parquet",
                wall_block="plaster_panel",
                trim_block="walnut_trim",
                assigned_agents=[],
                interactive_objects=[
                    {"type": "decision_podium", "pos": (18, 8, 0), "name": "Project Showcase Pedestal"},
                ],
            ),
            # 20. Employee Lounge (Level 2: 0, 7, -18)
            RoomDefinition(
                room_id=20,
                name="Employee Lounge",
                department=Department.EXECUTIVE,
                center=(0, 7, -18),
                size=(16, 5, 12),
                floor_block="terracotta_tile",
                wall_block="walnut_panel",
                trim_block="walnut_trim",
                assigned_agents=[],
            ),
        ]

        for r in room_list:
            self.rooms[r.room_id] = r
            for ws in r.workstations:
                self.workstations[ws.agent_id.lower()] = ws

    def get_room(self, room_id: int) -> Optional[RoomDefinition]:
        return self.rooms.get(room_id)

    def get_room_at(self, x: float, y: float, z: float) -> Optional[RoomDefinition]:
        """Determine which room contains the given HQ grid coordinates."""
        for r in self.rooms.values():
            if r.contains(x, y, z):
                return r
        return None

    def get_workstation(self, agent_id: str) -> Optional[Workstation]:
        return self.workstations.get(agent_id.lower())

    def list_all_rooms(self) -> List[RoomDefinition]:
        return list(self.rooms.values())

    def list_all_workstations(self) -> List[Workstation]:
        return list(self.workstations.values())


room_registry = RoomRegistry()
