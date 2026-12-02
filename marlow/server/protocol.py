"""Marlow AI Protocol models, enums and WebSocket envelopes."""

import time
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AgentState(str, Enum):
    IDLE = "idle"
    THINKING = "thinking"
    PLANNING = "planning"
    WORKING = "working"
    RESEARCHING = "researching"
    READING = "reading"
    EDITING = "editing"
    RUNNING = "running"
    TESTING = "testing"
    DEBUGGING = "debugging"
    REVIEWING = "reviewing"
    WAITING_USER = "waiting_user"
    WAITING_FOR_APPROVAL = "waiting_for_approval"
    BLOCKED = "blocked"
    CELEBRATING = "celebrating"
    COMPLETED = "completed"
    DONE = "done"
    FAILED = "failed"
    PAUSED = "paused"
    ERROR = "error"


class Station(str, Enum):
    DESK = "desk"
    LIBRARY = "library"
    TERMINAL = "terminal"
    TESTBENCH = "testbench"
    MERGESTATION = "mergestation"
    MEETING = "meeting"
    LOUNGE = "lounge"
    USER = "user"
    SECURITY_CENTER = "security_center"
    SERVER_ROOM = "server_room"
    API_ROOM = "api_room"
    ML_LAB = "ml_lab"
    DATA_ROOM = "data_room"
    EXEC_OFFICE = "exec_office"
    REVIEW_ROOM = "review_room"


class AgentRole(str, Enum):
    LEAD = "lead"
    SUPERVISOR = "supervisor"
    WORKER = "worker"


class Department(str, Enum):
    EXECUTIVE = "Executive Management"
    RESEARCH_ARCH = "Research and Architecture"
    SOFTWARE_DEV = "Software Development"
    QA = "Quality Assurance"
    SECURITY = "Security"
    INFRA_OPS = "Infrastructure and Operations"
    AI_ML = "AI and Machine Learning"
    DOCUMENTATION = "Documentation"


class TaskStatus(str, Enum):
    TODO = "todo"
    DOING = "doing"
    REVIEW = "review"
    DONE = "done"
    BLOCKED = "blocked"
    CANCELLED = "cancelled"


class CiStatus(str, Enum):
    UNKNOWN = "unknown"
    RUNNING = "running"
    PASS = "pass"
    FAIL = "fail"


class DecisionKind(str, Enum):
    QUESTION = "question"
    PERMISSION = "permission"
    MERGE = "merge"


class DecisionStatus(str, Enum):
    OPEN = "open"
    ANSWERED = "answered"
    CANCELLED = "cancelled"


class LogKind(str, Enum):
    TEXT = "text"
    TOOL = "tool"
    RESULT = "result"
    ERROR = "error"
    DIFF = "diff"


class GoalStatus(str, Enum):
    PLANNING = "planning"
    ACTIVE = "active"
    DONE = "done"
    FAILED = "failed"
    CANCELLED = "cancelled"


class LogEntry(BaseModel):
    ts: int = Field(default_factory=lambda: int(time.time() * 1000))
    kind: LogKind = LogKind.TEXT
    text: str
    agent_id: Optional[str] = None
    task_id: Optional[str] = None


class DecisionAnswer(BaseModel):
    option: Optional[str] = None
    text: Optional[str] = None
    ts: int = Field(default_factory=lambda: int(time.time() * 1000))


class Decision(BaseModel):
    id: str
    agent_id: str
    kind: DecisionKind
    question: str
    options: List[str] = Field(default_factory=list)
    context: Optional[str] = None
    status: DecisionStatus = DecisionStatus.OPEN
    answer: Optional[DecisionAnswer] = None
    task_id: Optional[str] = None
    repo_id: Optional[str] = None
    worktree: Optional[str] = None
    tool: Optional[str] = None
    created_at: int = Field(default_factory=lambda: int(time.time() * 1000))


class Task(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.TODO
    assignee: Optional[str] = None
    department: Optional[Department] = None
    deps: List[str] = Field(default_factory=list)
    repo_id: Optional[str] = None
    goal_id: Optional[str] = None
    priority: int = 0
    branch: Optional[str] = None
    start_branch: Optional[str] = None
    worktree: Optional[str] = None
    ci: CiStatus = CiStatus.UNKNOWN
    blocked_reason: Optional[str] = None
    summary: Optional[str] = None
    created_by: str = "user"
    created_at: int = Field(default_factory=lambda: int(time.time() * 1000))
    updated_at: int = Field(default_factory=lambda: int(time.time() * 1000))


class Agent(BaseModel):
    id: str
    name: str
    role: AgentRole
    department: Department
    title: str
    color: str
    accent: Optional[str] = "#FFFFFF"
    model: str
    assigned_model: str
    state: AgentState = AgentState.IDLE
    activity: str = "Ready for instructions"
    station: Station = Station.DESK
    task_id: Optional[str] = None
    repo_id: Optional[str] = None
    worktree: Optional[str] = None
    paused: bool = False
    active: bool = True
    skin: str = ""
    workstation_pos: List[float] = Field(default_factory=lambda: [0.0, 0.0, 0.0])


class Worktree(BaseModel):
    id: str
    agent_id: str
    task_id: Optional[str] = None
    branch: str
    base: str
    path: str
    status: str = "active"
    ahead: int = 0
    files: int = 0
    additions: int = 0
    deletions: int = 0


class Repo(BaseModel):
    id: str
    name: str
    path: str
    branch: str = "main"
    head: Optional[str] = None
    dirty: bool = False
    worktrees: List[Worktree] = Field(default_factory=list)
    ci: CiStatus = CiStatus.UNKNOWN


class Goal(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    status: GoalStatus = GoalStatus.PLANNING
    tasks: List[str] = Field(default_factory=list)
    created_at: int = Field(default_factory=lambda: int(time.time() * 1000))


class ProtocolMessage(BaseModel):
    v: int = 1
    type: str
    id: Optional[str] = None
    payload: Dict[str, Any] = Field(default_factory=dict)
