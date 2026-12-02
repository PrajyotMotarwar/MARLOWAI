"""Department organization, workflows, task queues, and memory for Marlow AI."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from marlow.server.protocol import Department


@dataclass
class DepartmentWorkflow:
    name: str
    description: str
    steps: List[str]


@dataclass
class DepartmentMemory:
    """Shared knowledge and context archive for a specific department."""
    notes: List[str] = field(default_factory=list)
    artifacts: Dict[str, str] = field(default_factory=dict)
    guidelines: List[str] = field(default_factory=list)

    def add_note(self, note: str) -> None:
        self.notes.append(note)

    def set_artifact(self, name: str, content: str) -> None:
        self.artifacts[name] = content


class DepartmentUnit:
    """Represents a specialized organizational department."""

    def __init__(
        self,
        dept_type: Department,
        manager_id: str,
        member_ids: List[str],
        room_ids: List[int],
        workflow: DepartmentWorkflow,
    ) -> None:
        self.dept_type = dept_type
        self.manager_id = manager_id
        self.member_ids = member_ids
        self.room_ids = room_ids
        self.workflow = workflow
        self.memory = DepartmentMemory()
        self.task_queue: List[str] = []  # Task IDs assigned to this department
        self.activity_log: List[str] = []

    def assign_task(self, task_id: str) -> None:
        if task_id not in self.task_queue:
            self.task_queue.append(task_id)
            self.log_activity(f"Task '{task_id}' queued in {self.dept_type.value}")

    def complete_task(self, task_id: str) -> None:
        if task_id in self.task_queue:
            self.task_queue.remove(task_id)
            self.log_activity(f"Task '{task_id}' completed by {self.dept_type.value}")

    def log_activity(self, message: str) -> None:
        self.activity_log.append(message)
        if len(self.activity_log) > 100:
            self.activity_log.pop(0)


class OrganizationRegistry:
    """Central registry of all 8 departments and their management structures."""

    def __init__(self) -> None:
        self.departments: Dict[Department, DepartmentUnit] = {}
        self._init_departments()

    def _init_departments(self) -> None:
        depts = [
            # 1. Executive Management
            DepartmentUnit(
                dept_type=Department.EXECUTIVE,
                manager_id="marlow",
                member_ids=["marlow", "tove"],
                room_ids=[1],  # Executive Office & Command Center
                workflow=DepartmentWorkflow(
                    name="Organizational Orchestration",
                    description="Receives client goals, splits objectives, coordinates resources, and approves final deliveries.",
                    steps=["Goal Ingestion", "Resource Allocation", "Cross-Department Supervision", "Final Acceptance Review"],
                ),
            ),
            # 2. Research and Architecture
            DepartmentUnit(
                dept_type=Department.RESEARCH_ARCH,
                manager_id="juniper",
                member_ids=["juniper", "alder"],
                room_ids=[2, 3],  # Research Lab, Architecture Room
                workflow=DepartmentWorkflow(
                    name="Discovery & Architecture Blueprinting",
                    description="Investigates requirements, explores existing repos, and authors technical RFCs.",
                    steps=["Requirement Discovery", "Codebase Archaeology", "System RFC Design", "Architecture Signoff"],
                ),
            ),
            # 3. Software Development
            DepartmentUnit(
                dept_type=Department.SOFTWARE_DEV,
                manager_id="kit",
                member_ids=["kit", "wren", "birch", "fern", "reed"],
                room_ids=[4, 5, 6, 7, 13],  # Backend, Frontend, DB, UI/UX, API Rooms
                workflow=DepartmentWorkflow(
                    name="Full-Stack Implementation",
                    description="Implements business logic, user interfaces, database schemas, and external API connectors.",
                    steps=["Schema Migration", "Backend Services", "API Integration", "Frontend Interfaces", "UI Polish"],
                ),
            ),
            # 4. Quality Assurance
            DepartmentUnit(
                dept_type=Department.QA,
                manager_id="rowan",
                member_ids=["finch", "rowan", "clover", "ash"],
                room_ids=[8, 9, 10, 16],  # Testing, Review, Debugging, Performance
                workflow=DepartmentWorkflow(
                    name="Continuous Verification & Repair",
                    description="Automates test runs, reviews PR diffs, repairs defects, and profiles latency.",
                    steps=["Automated Test Execution", "Code Quality Review", "Defect Reproduction & Repair", "Performance Profiling"],
                ),
            ),
            # 5. Security
            DepartmentUnit(
                dept_type=Department.SECURITY,
                manager_id="sable",
                member_ids=["sable"],
                room_ids=[11],  # Security Center
                workflow=DepartmentWorkflow(
                    name="Application & Infrastructure Security",
                    description="Performs threat modeling, secret scanning, dependency audits, and permission validation.",
                    steps=["SAST Code Scan", "Secret Leak Detection", "Permission Boundary Audit", "Security Gate Clearance"],
                ),
            ),
            # 6. Infrastructure and Operations
            DepartmentUnit(
                dept_type=Department.INFRA_OPS,
                manager_id="moss",
                member_ids=["moss", "maple"],
                room_ids=[12, 15],  # Server Room, Data Engineering
                workflow=DepartmentWorkflow(
                    name="DevOps & Data Engineering",
                    description="Prepares Docker environments, CI/CD pipelines, and data storage workflows.",
                    steps=["Container Build", "CI/CD Pipeline Configuration", "ETL Pipeline Deployment", "Operational Telemetry"],
                ),
            ),
            # 7. AI and Machine Learning
            DepartmentUnit(
                dept_type=Department.AI_ML,
                manager_id="bramble",
                member_ids=["bramble"],
                room_ids=[14],  # AI/ML Innovation Lab
                workflow=DepartmentWorkflow(
                    name="AI Engine & Embedding Optimization",
                    description="Develops machine learning models, vector search indexes, and model fine-tuning.",
                    steps=["Model Evaluation", "Vector Indexing", "Prompt Tuning", "Inference Benchmarking"],
                ),
            ),
            # 8. Documentation
            DepartmentUnit(
                dept_type=Department.DOCUMENTATION,
                manager_id="piper",
                member_ids=["piper"],
                room_ids=[17],  # Digital Library
                workflow=DepartmentWorkflow(
                    name="Technical Documentation & Manuals",
                    description="Maintains API references, architectural manuals, developer READMEs, and user guides.",
                    steps=["Doc Extraction", "API Spec Authoring", "Changelog Compilation", "Library Publication"],
                ),
            ),
        ]

        for d in depts:
            self.departments[d.dept_type] = d

    def get(self, dept_type: Department) -> DepartmentUnit:
        return self.departments[dept_type]

    def get_department_for_agent(self, agent_id: str) -> Optional[DepartmentUnit]:
        """Find the department that an agent belongs to."""
        for d in self.departments.values():
            if agent_id.lower() in [m.lower() for m in d.member_ids]:
                return d
        return None

    def list_all(self) -> List[DepartmentUnit]:
        return list(self.departments.values())


org_registry = OrganizationRegistry()
