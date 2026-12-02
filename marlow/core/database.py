"""SQLAlchemy persistent storage models and database session for Marlow AI."""

import json
import logging
import time
from typing import Any, AsyncGenerator, Dict, List, Optional
from sqlalchemy import (
    Boolean,
    Column,
    Float,
    Integer,
    String,
    Text,
    select,
    text,
)
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import declarative_base

from marlow.config import settings

logger = logging.getLogger("marlow.core.database")

Base = declarative_base()


class AgentRecord(Base):
    """Database model for registered AI agents."""
    __tablename__ = "agents"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    role = Column(String, nullable=False)
    department = Column(String, nullable=False)
    title = Column(String, nullable=False)
    color = Column(String, nullable=False)
    model = Column(String, nullable=False)
    assigned_model = Column(String, nullable=False)
    state = Column(String, default="idle")
    activity = Column(String, default="Idle")
    station = Column(String, default="desk")
    task_id = Column(String, nullable=True)
    paused = Column(Boolean, default=False)
    active = Column(Boolean, default=True)


class TaskRecord(Base):
    """Database model for tasks."""
    __tablename__ = "tasks"

    id = Column(String, primary_key=True)
    project_id = Column(String, nullable=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String, default="todo")
    assignee = Column(String, nullable=True)
    department = Column(String, nullable=True)
    deps = Column(Text, default="[]")  # JSON string
    priority = Column(Integer, default=0)
    branch = Column(String, nullable=True)
    worktree = Column(String, nullable=True)
    ci = Column(String, default="unknown")
    summary = Column(Text, nullable=True)
    created_at = Column(Integer, default=lambda: int(time.time() * 1000))
    updated_at = Column(Integer, default=lambda: int(time.time() * 1000))


class DecisionRecord(Base):
    """Database model for decisions."""
    __tablename__ = "decisions"

    id = Column(String, primary_key=True)
    agent_id = Column(String, nullable=False)
    kind = Column(String, nullable=False)
    question = Column(Text, nullable=False)
    options = Column(Text, default="[]")  # JSON string
    context = Column(Text, nullable=True)
    status = Column(String, default="open")
    answer_option = Column(String, nullable=True)
    answer_text = Column(Text, nullable=True)
    created_at = Column(Integer, default=lambda: int(time.time() * 1000))


class GoalRecord(Base):
    """Database model for engineering goals."""
    __tablename__ = "goals"

    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String, default="planning")
    tasks = Column(Text, default="[]")  # JSON string
    created_at = Column(Integer, default=lambda: int(time.time() * 1000))


class DepartmentMemoryRecord(Base):
    """Database model for persistent department guidelines and artifacts."""
    __tablename__ = "department_memories"

    id = Column(String, primary_key=True)
    department = Column(String, nullable=False)
    topic = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    author = Column(String, default="piper")
    created_at = Column(Integer, default=lambda: int(time.time() * 1000))


class TelemetryMetricRecord(Base):
    """Database model for historical AI model telemetry snapshots."""
    __tablename__ = "telemetry_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(Integer, default=lambda: int(time.time() * 1000))
    total_calls = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    total_cost_usd = Column(Float, default=0.0)
    models_breakdown = Column(Text, default="{}")  # JSON string


class ProjectRecord(Base):
    """Database model for user-isolated software engineering projects and workspaces."""
    __tablename__ = "projects"

    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=True)
    name = Column(String, nullable=False)
    description = Column(Text, default="")
    category = Column(String, default="Web Application")
    language = Column(String, default="Python")
    tech_stack = Column(String, default="FastAPI, React, SQLite")
    project_type = Column(String, default="Full-Stack Application")
    github_repo = Column(String, nullable=True)
    preferences = Column(Text, default="")
    operating_mode = Column(String, default="balanced")  # supervised | balanced | autonomous
    status = Column(String, default="planning")  # planning | active | paused | completed | failed
    progress = Column(Integer, default=0)
    path = Column(String, nullable=False)
    branch = Column(String, default="main")
    created_at = Column(Integer, default=lambda: int(time.time() * 1000))
    updated_at = Column(Integer, default=lambda: int(time.time() * 1000))


class UserRecord(Base):
    """Database model for Control Center user accounts and linked GitHub identities."""
    __tablename__ = "users"

    id = Column(String, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    full_name = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="Operator")
    email_verified = Column(Boolean, default=False)
    reset_token = Column(String, nullable=True)
    reset_expires_at = Column(Integer, nullable=True)
    github_username = Column(String, nullable=True)
    github_profile_url = Column(String, nullable=True)
    github_avatar_url = Column(String, nullable=True)
    github_repo_url = Column(String, nullable=True)
    github_connected = Column(Boolean, default=False)
    github_bio = Column(Text, nullable=True)
    github_public_repos = Column(Integer, default=0)
    created_at = Column(Integer, default=lambda: int(time.time() * 1000))


class ConversationRecord(Base):
    """Database model for project-specific Marlow AI chat conversations."""
    __tablename__ = "conversations"

    id = Column(String, primary_key=True)
    project_id = Column(String, nullable=False)
    user_id = Column(String, nullable=True)
    title = Column(String, nullable=False)
    created_at = Column(Integer, default=lambda: int(time.time() * 1000))
    updated_at = Column(Integer, default=lambda: int(time.time() * 1000))


class ChatMessageRecord(Base):
    """Database model for persisted user-agent and agent-agent messages."""
    __tablename__ = "chat_messages"

    id = Column(String, primary_key=True)
    conversation_id = Column(String, nullable=False)
    project_id = Column(String, nullable=False)
    sender_id = Column(String, nullable=False)
    sender_name = Column(String, nullable=False)
    department = Column(String, nullable=True)
    assigned_model = Column(String, nullable=True)
    recipient_id = Column(String, default="all")
    category = Column(String, default="information")
    content = Column(Text, nullable=False)
    related_task_id = Column(String, nullable=True)
    decision_id = Column(String, nullable=True)
    attachments_json = Column(Text, default="[]")
    created_at = Column(Integer, default=lambda: int(time.time() * 1000))


class AgentCheckpointRecord(Base):
    """Database model for iterative agent loop checkpoints and resume state."""
    __tablename__ = "agent_checkpoints"

    id = Column(String, primary_key=True)
    project_id = Column(String, nullable=False)
    task_id = Column(String, nullable=False)
    agent_id = Column(String, nullable=False)
    iteration = Column(Integer, default=0)
    status = Column(String, default="running")
    state_json = Column(Text, default="{}")
    error_log = Column(Text, nullable=True)
    updated_at = Column(Integer, default=lambda: int(time.time() * 1000))


# Setup async engine
engine = create_async_engine(
    settings.database_url,
    echo=False,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
)

async_session_factory = async_sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)

_MIGRATIONS: Dict[str, List[tuple[str, str]]] = {
    "projects": [
        ("user_id", "TEXT"),
        ("description", "TEXT DEFAULT ''"),
        ("category", "TEXT DEFAULT 'Web Application'"),
        ("language", "TEXT DEFAULT 'Python'"),
        ("tech_stack", "TEXT DEFAULT 'FastAPI, React, SQLite'"),
        ("project_type", "TEXT DEFAULT 'Full-Stack Application'"),
        ("github_repo", "TEXT"),
        ("preferences", "TEXT DEFAULT ''"),
        ("operating_mode", "TEXT DEFAULT 'balanced'"),
        ("status", "TEXT DEFAULT 'planning'"),
        ("progress", "INTEGER DEFAULT 0"),
        ("updated_at", "INTEGER DEFAULT 0"),
    ],
    "users": [
        ("email_verified", "BOOLEAN DEFAULT 0"),
        ("reset_token", "TEXT"),
        ("reset_expires_at", "INTEGER"),
    ],
    "tasks": [
        ("project_id", "TEXT"),
    ],
}


async def _apply_sqlite_migrations(conn: Any) -> None:
    """Safely add newly introduced columns to existing SQLite tables."""
    if "sqlite" not in settings.database_url:
        return
    for table, cols in _MIGRATIONS.items():
        res = await conn.execute(text(f"PRAGMA table_info({table})"))
        existing = {row[1] for row in res.fetchall()}
        for col_name, col_def in cols:
            if col_name not in existing:
                await conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_def}"))


async def init_db() -> None:
    """Initialize database tables and apply safe incremental schema migrations."""
    if "sqlite" in settings.database_url:
        import os
        db_path = settings.database_url.replace("sqlite+aiosqlite:///", "")
        if os.path.dirname(db_path):
            os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await _apply_sqlite_migrations(conn)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency helper yielding database session."""
    async with async_session_factory() as session:
        yield session


class PersistenceManager:
    """Coordinates relational data persistence, snapshots, and recovery across restarts."""

    async def save_organization_state(self) -> Dict[str, int]:
        """Persist current memory state (agents, tasks, decisions, goals, telemetry) into SQL database."""
        await init_db()

        from marlow.ai.agents import agent_org
        from marlow.ai.orchestrator import multi_agent_orchestrator
        from marlow.ai.router import global_model_router
        from marlow.core.decisions import decision_manager
        from marlow.core.taskgraph import global_task_graph

        counts = {"agents": 0, "tasks": 0, "decisions": 0, "goals": 0}

        async with async_session_factory() as session:
            async with session.begin():
                # 1. Agents
                for a in agent_org.list_all():
                    rec = await session.get(AgentRecord, a.profile.id)
                    model_id = global_model_router.get_agent_model(a.profile.id)
                    if not rec:
                        rec = AgentRecord(
                            id=a.profile.id,
                            name=a.profile.name,
                            role="worker",
                            department=a.profile.department.value,
                            title=a.profile.title,
                            color="#38BDF8",
                            model=model_id,
                            assigned_model=model_id,
                            state=a.state.value,
                            activity=a.activity,
                            paused=a.paused,
                        )
                        session.add(rec)
                    else:
                        rec.state = a.state.value
                        rec.activity = a.activity
                        rec.model = model_id
                        rec.assigned_model = model_id
                        rec.paused = a.paused
                    counts["agents"] += 1

                # 2. Tasks
                for t in global_task_graph.list_tasks():
                    t_rec = await session.get(TaskRecord, t.id)
                    deps_json = json.dumps(t.deps)
                    if not t_rec:
                        t_rec = TaskRecord(
                            id=t.id,
                            title=t.title,
                            description=t.description,
                            status=t.status.value,
                            assignee=t.assignee,
                            department=t.department.value if t.department else None,
                            deps=deps_json,
                            priority=t.priority,
                            branch=t.branch,
                            worktree=t.worktree,
                            ci=t.ci.value,
                            summary=t.summary,
                            created_at=t.created_at,
                        )
                        session.add(t_rec)
                    else:
                        t_rec.status = t.status.value
                        t_rec.summary = t.summary
                        t_rec.ci = t.ci.value
                    counts["tasks"] += 1

                # 3. Decisions
                for d in decision_manager.list_decisions():
                    d_rec = await session.get(DecisionRecord, d.id)
                    if not d_rec:
                        d_rec = DecisionRecord(
                            id=d.id,
                            agent_id=d.agent_id,
                            kind=d.kind.value,
                            question=d.question,
                            options=json.dumps(d.options),
                            context=d.context,
                            status=d.status.value,
                            answer_option=d.answer.option if d.answer else None,
                            answer_text=d.answer.text if d.answer else None,
                            created_at=d.created_at,
                        )
                        session.add(d_rec)
                    else:
                        d_rec.status = d.status.value
                        if d.answer:
                            d_rec.answer_option = d.answer.option
                            d_rec.answer_text = d.answer.text
                    counts["decisions"] += 1

                # 4. Goals
                for g in multi_agent_orchestrator.active_goals.values():
                    g_rec = await session.get(GoalRecord, g.id)
                    if not g_rec:
                        g_rec = GoalRecord(
                            id=g.id,
                            title=g.title,
                            description=g.description,
                            status=g.status.value,
                            tasks=json.dumps(g.tasks),
                            created_at=g.created_at,
                        )
                        session.add(g_rec)
                    else:
                        g_rec.status = g.status.value
                        g_rec.tasks = json.dumps(g.tasks)
                    counts["goals"] += 1

                # 5. Telemetry Metrics snapshot
                metrics = global_model_router.get_metrics()
                metric_rec = TelemetryMetricRecord(
                    timestamp=int(time.time() * 1000),
                    total_calls=metrics["total_calls"],
                    total_tokens=metrics["total_tokens"],
                    total_cost_usd=metrics["total_cost_usd"],
                    models_breakdown=json.dumps(metrics["models"]),
                )
                session.add(metric_rec)

        logger.info(f"Persisted organization state to database: {counts}")
        return counts

    async def load_organization_state(self) -> Dict[str, int]:
        """Restore organization state from SQL database into memory."""
        await init_db()

        from marlow.ai.agents import agent_org
        from marlow.ai.orchestrator import multi_agent_orchestrator
        from marlow.ai.router import global_model_router
        from marlow.core.decisions import decision_manager
        from marlow.core.taskgraph import global_task_graph
        from marlow.server.protocol import (
            AgentState,
            CiStatus,
            Decision,
            DecisionAnswer,
            DecisionKind,
            DecisionStatus,
            Department,
            Goal,
            GoalStatus,
            Task,
            TaskStatus,
        )

        counts = {"agents": 0, "tasks": 0, "decisions": 0, "goals": 0}

        async with async_session_factory() as session:
            # 1. Load Agents
            agent_records = (await session.execute(select(AgentRecord))).scalars().all()
            for rec in agent_records:
                try:
                    agent = agent_org.get(rec.id)
                    agent.state = AgentState(rec.state)
                    agent.activity = rec.activity or "Restored from database"
                    agent.paused = bool(rec.paused)
                    if rec.assigned_model:
                        global_model_router.reassign_agent_model(rec.id, rec.assigned_model)
                    counts["agents"] += 1
                except Exception:
                    pass

            # 2. Load Tasks
            task_records = (await session.execute(select(TaskRecord))).scalars().all()
            for rec in task_records:
                if not global_task_graph.get_task(rec.id):
                    deps = json.loads(rec.deps or "[]")
                    dept_val = None
                    if rec.department:
                        try:
                            dept_val = Department(rec.department)
                        except ValueError:
                            pass

                    t = Task(
                        id=rec.id,
                        title=rec.title,
                        description=rec.description,
                        status=TaskStatus(rec.status),
                        assignee=rec.assignee,
                        department=dept_val,
                        deps=deps,
                        priority=rec.priority,
                        branch=rec.branch,
                        worktree=rec.worktree,
                        ci=CiStatus(rec.ci) if rec.ci else CiStatus.UNKNOWN,
                        summary=rec.summary,
                        created_at=rec.created_at,
                    )
                    global_task_graph._tasks[t.id] = t
                    counts["tasks"] += 1

            # 3. Load Decisions
            dec_records = (await session.execute(select(DecisionRecord))).scalars().all()
            for rec in dec_records:
                if not decision_manager.get_decision(rec.id):
                    opts = json.loads(rec.options or "[]")
                    ans = None
                    if rec.answer_option or rec.answer_text:
                        ans = DecisionAnswer(option=rec.answer_option, text=rec.answer_text, ts=rec.created_at)

                    d = Decision(
                        id=rec.id,
                        agent_id=rec.agent_id,
                        kind=DecisionKind(rec.kind),
                        question=rec.question,
                        options=opts,
                        context=rec.context,
                        status=DecisionStatus(rec.status),
                        answer=ans,
                        created_at=rec.created_at,
                    )
                    decision_manager._decisions[d.id] = d
                    counts["decisions"] += 1

            # 4. Load Goals
            goal_records = (await session.execute(select(GoalRecord))).scalars().all()
            for rec in goal_records:
                if rec.id not in multi_agent_orchestrator.active_goals:
                    tasks_list = json.loads(rec.tasks or "[]")
                    g = Goal(
                        id=rec.id,
                        title=rec.title,
                        description=rec.description,
                        status=GoalStatus(rec.status),
                        tasks=tasks_list,
                        created_at=rec.created_at,
                    )
                    multi_agent_orchestrator.active_goals[g.id] = g
                    counts["goals"] += 1

        logger.info(f"Loaded organization state from database: {counts}")
        return counts

    async def get_telemetry_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch historical model analytics recordings."""
        await init_db()
        async with async_session_factory() as session:
            records = (
                await session.execute(
                    select(TelemetryMetricRecord)
                    .order_by(TelemetryMetricRecord.timestamp.desc())
                    .limit(limit)
                )
            ).scalars().all()

            results = []
            for r in records:
                results.append({
                    "id": r.id,
                    "timestamp": r.timestamp,
                    "total_calls": r.total_calls,
                    "total_tokens": r.total_tokens,
                    "total_cost_usd": r.total_cost_usd,
                    "models": json.loads(r.models_breakdown or "{}"),
                })
            return results


persistence_manager = PersistenceManager()
