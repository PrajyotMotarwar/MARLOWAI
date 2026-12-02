"""FastAPI Application, REST Endpoints, and WebSocket Hub for Marlow AI."""

import asyncio
import logging
import secrets
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, Header, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse, Response
import mimetypes
import httpx
from pydantic import BaseModel

from marlow.ai.agent_loop import agent_loop_runner
from marlow.ai.agents import agent_org
from marlow.ai.departments import org_registry
from marlow.ai.memory import vector_memory
from marlow.ai.orchestrator import multi_agent_orchestrator
from marlow.ai.router import global_model_router
from marlow.ai.workflow import autonomous_workflow
from marlow.config import settings
from marlow.core.bus import global_bus
from marlow.core.database import persistence_manager
from marlow.core.decisions import decision_manager
from marlow.core.taskgraph import global_task_graph
from marlow.game.interactive import interactive_registry
from marlow.game.rooms import room_registry
from marlow.server.auth import AuthError, auth_service, fetch_github_repos
from marlow.server.projects import ProjectError, project_service
from marlow.server.protocol import AgentState, DecisionKind, Department, TaskStatus
from marlow.server.websocket import ws_manager

logger = logging.getLogger("marlow.server.app")

app = FastAPI(
    title="Marlow AI - Multi-Agent Software Development Organization",
    description="Backend API and WebSocket real-time synchronization server for Marlow AI.",
    version="1.0.0",
)

# Enable CORS for React dashboard and external tools
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_no_cache_headers(request: Request, call_next):
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.endswith(".html") or request.url.path.endswith(".js"):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response


# --- Request/Response Models ---

class ModelReassignRequest(BaseModel):
    model: str


class TaskCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None
    assignee: Optional[str] = None
    department: Optional[Department] = None
    deps: List[str] = []
    priority: int = 0


class GoalCreateRequest(BaseModel):
    title: str
    prompt: Optional[str] = None


class WorkflowRunRequest(BaseModel):
    project_name: str
    prompt: str
    goal_id: Optional[str] = None
    workdir: Optional[str] = None


class DecisionAnswerRequest(BaseModel):
    option: Optional[str] = None
    text: Optional[str] = None


class MemoryStoreRequest(BaseModel):
    topic: str
    content: str
    category: str = "general"
    author: str = "piper"
    metadata: Dict[str, Any] = {}


class InteractiveActionRequest(BaseModel):
    action_id: str
    params: Dict[str, Any] = {}


class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    full_name: str = ""
    github_link: Optional[str] = None


class LoginRequest(BaseModel):
    identifier: str
    password: str
    remember_me: bool = True


class GitHubLinkRequest(BaseModel):
    github_link: str


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    email: str
    recovery_token: str
    new_password: str


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    role: Optional[str] = None


class ProjectCreateRequest(BaseModel):
    name: str
    description: str
    category: str = "Web Application"
    language: str = "Python"
    tech_stack: str = "FastAPI, React, PostgreSQL"
    project_type: str = "Full-Stack Application"
    github_repo: Optional[str] = None
    preferences: str = ""
    operating_mode: str = "autonomous"


class GitHubRepoImportRequest(BaseModel):
    repo_url: str
    name: Optional[str] = None
    description: Optional[str] = None
    language: Optional[str] = None
    operating_mode: str = "autonomous"


class ProjectUpdateRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    language: Optional[str] = None
    tech_stack: Optional[str] = None
    github_repo: Optional[str] = None
    preferences: Optional[str] = None
    operating_mode: Optional[str] = None
    status: Optional[str] = None


class ConversationRequest(BaseModel):
    title: str = "New Conversation"


class ChatMessageRequest(BaseModel):
    conversation_id: str
    content: str
    attachments: List[Dict[str, Any]] = []
    execute_build: bool = False


# --- Helper to Build Full Snapshot ---

def build_organization_snapshot() -> Dict[str, Any]:
    """Generates a complete organizational state snapshot."""
    # 18 Agents
    from marlow.game.agents_manager import OFFICE_AGENT_ANCHORS

    agents_data = []
    from marlow.llm import central_model_router
    for a in agent_org.list_all():
        ws = room_registry.get_workstation(a.profile.id)
        ws_pos = list(ws.chair_pos) if ws else [0.0, 1.0, 0.0]
        anchor = OFFICE_AGENT_ANCHORS.get(a.profile.id.lower(), {"x": 0.0, "z": 0.0, "area": "executive_office"})
        office_pos = a.office_pos if a.office_pos else [anchor["x"], 0.0, anchor["z"]]
        assigned_model = global_model_router.get_agent_model(a.profile.id)
        route = central_model_router.get_agent_route(a.profile.id)
        primary_model = route.primary_model if route else assigned_model
        backup_1_model = route.backup_1_model if route else ""
        backup_2_model = route.backup_2_model if route else ""
        active_model = route.active_model if route else assigned_model
        active_provider = route.active_provider if route else "Hugging Face"
        fallback_level = route.fallback_level if route else 0
        model_status = route.model_status if route else "primary_active"
        latency_ms = route.request_latency_ms if route else 0.0
        tokens_spent = route.tokens_spent if route else a.total_tokens_spent

        agents_data.append({
            "id": a.profile.id,
            "name": a.profile.name,
            "department": a.profile.department.value,
            "title": a.profile.title,
            "model": active_model,
            "assigned_model": active_model,
            "primary_model": primary_model,
            "backup_1_model": backup_1_model,
            "backup_2_model": backup_2_model,
            "active_model": active_model,
            "active_provider": active_provider,
            "fallback_level": fallback_level,
            "model_status": model_status,
            "latency_ms": latency_ms,
            "tokens_spent": tokens_spent,
            "state": a.state.value,
            "activity": a.activity,
            "task_id": a.current_task_id,
            "current_file": a.current_file,
            "area": a.office_area or anchor.get("area"),
            "office_pos": office_pos,
            "recent_activities": list(a.recent_activities[-10:]),
            "tasks_completed": a.tasks_completed,
            "paused": a.paused,
            "workstation_pos": ws_pos,
        })

    # 8 Departments
    dept_data = []
    for d in org_registry.list_all():
        dept_data.append({
            "type": d.dept_type.value,
            "manager": d.manager_id,
            "members": d.member_ids,
            "rooms": d.room_ids,
            "workflow": {
                "name": d.workflow.name,
                "description": d.workflow.description,
                "steps": d.workflow.steps,
            },
            "task_queue": d.task_queue,
            "memory_notes_count": len(d.memory.notes),
        })

    # Tasks
    tasks_data = [t.model_dump() for t in global_task_graph.list_tasks()]

    # Decisions
    decisions_data = [d.model_dump() for d in decision_manager.list_decisions()]

    # Goals
    goals_data = [g.model_dump() for g in multi_agent_orchestrator.active_goals.values()]

    # Interactive Objects
    interactive_data = [
        {
            "id": obj.id,
            "name": obj.name,
            "room": obj.room_name,
            "interaction_type": obj.interaction_type,
            "description": obj.description,
            "actions": [{"id": act.action_id, "label": act.label, "desc": act.description} for act in obj.actions],
        }
        for obj in interactive_registry.list_all()
    ]

    # Metrics
    metrics_data = global_model_router.get_metrics()
    model_routes_data = central_model_router.get_route_snapshot()

    return {
        "v": 1,
        "type": "snapshot",
        "timestamp": int(1000 * __import__("time").time()),
        "payload": {
            "agents": agents_data,
            "departments": dept_data,
            "tasks": tasks_data,
            "decisions": decisions_data,
            "goals": goals_data,
            "interactive_objects": interactive_data,
            "metrics": metrics_data,
            "model_routes": model_routes_data,
        },
    }


# --- REST Endpoints ---

@app.get("/health")
@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "app": "Marlow AI Organization", "version": "1.0.0"}


@app.get("/api/snapshot")
async def get_snapshot():
    """Return full state snapshot of the entire organization."""
    return build_organization_snapshot()


@app.get("/api/agents")
async def list_agents():
    """List all 18 AI agents, their departments, assigned models, and live states."""
    snapshot = build_organization_snapshot()
    return snapshot["payload"]["agents"]


@app.get("/api/agents/{agent_id}")
async def get_agent(agent_id: str):
    """Get single agent details."""
    try:
        agent = agent_org.get(agent_id)
        assigned_model = global_model_router.get_agent_model(agent.profile.id)
        ws = room_registry.get_workstation(agent.profile.id)
        from marlow.game.agents_manager import OFFICE_AGENT_ANCHORS
        anchor = OFFICE_AGENT_ANCHORS.get(agent.profile.id.lower(), {"x": 0.0, "z": 0.0, "area": "executive_office"})
        from marlow.llm import central_model_router
        route = central_model_router.get_agent_route(agent.profile.id)
        primary_model = route.primary_model if route else assigned_model
        backup_1_model = route.backup_1_model if route else ""
        backup_2_model = route.backup_2_model if route else ""
        active_model = route.active_model if route else assigned_model
        active_provider = route.active_provider if route else "Hugging Face"
        fallback_level = route.fallback_level if route else 0
        model_status = route.model_status if route else "primary_active"
        latency_ms = route.request_latency_ms if route else 0.0
        tokens_spent = route.tokens_spent if route else agent.total_tokens_spent

        return {
            "id": agent.profile.id,
            "name": agent.profile.name,
            "department": agent.profile.department.value,
            "title": agent.profile.title,
            "model": active_model,
            "assigned_model": active_model,
            "primary_model": primary_model,
            "backup_1_model": backup_1_model,
            "backup_2_model": backup_2_model,
            "active_model": active_model,
            "active_provider": active_provider,
            "fallback_level": fallback_level,
            "model_status": model_status,
            "latency_ms": latency_ms,
            "tokens_spent": tokens_spent,
            "state": agent.state.value,
            "activity": agent.activity,
            "task_id": agent.current_task_id,
            "current_file": agent.current_file,
            "area": agent.office_area or anchor.get("area"),
            "office_pos": agent.office_pos if agent.office_pos else [anchor["x"], 0.0, anchor["z"]],
            "recent_activities": list(agent.recent_activities[-15:]),
            "tasks_completed": agent.tasks_completed,
            "paused": agent.paused,
            "workstation_pos": list(ws.chair_pos) if ws else [0, 1, 0],
            "allowed_tools": agent.profile.allowed_tools,
        }
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_id}' not found.")


@app.post("/api/agents/{agent_id}/model")
async def reassign_agent_model(agent_id: str, req: ModelReassignRequest):
    """Admin override: dynamically switch an agent's assigned model."""
    try:
        global_model_router.reassign_agent_model(agent_id, req.model)
        from marlow.llm import central_model_router
        central_model_router.update_agent_model(agent_id, "primary", req.model)
        route = central_model_router.get_agent_route(agent_id)
        if route:
            route.active_model = req.model
            route.fallback_level = 0
            route.model_status = "primary_active"
        await global_bus.emit("agent.model_changed", {
            "agent_id": agent_id.lower(),
            "new_model": req.model,
        })
        return {
            "status": "success",
            "agent_id": agent_id.lower(),
            "assigned_model": req.model,
        }
    except KeyError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/models/routes")
async def list_model_routes():
    """Retrieve runtime routing configuration and fallback states for all 18 agents."""
    from marlow.llm import central_model_router
    return central_model_router.get_route_snapshot()


@app.get("/api/models/registered")
async def list_registered_models():
    """List all 18 registered Hugging Face models across Chinese, Global, and Indian tiers."""
    from marlow.llm import list_all_models
    return [m.model_dump() for m in list_all_models()]


@app.get("/api/models/health")
async def get_models_health():
    """Retrieve circuit breaker and availability status for all models."""
    from marlow.llm import global_health_tracker
    return global_health_tracker.get_all_health()


@app.get("/api/models/metrics")
async def get_models_metrics():
    """Retrieve detailed LLM request metrics, latency, and tokens spent per agent."""
    from marlow.llm import global_metrics_tracker
    return global_metrics_tracker.get_all_summaries()


@app.post("/api/models/routes/{agent_id}/recover")
async def recover_agent_route(agent_id: str):
    """Recover an agent's routing back to its Primary model and reset circuit breaker."""
    from marlow.llm import central_model_router
    success = central_model_router.recover_primary(agent_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_id}' not found.")
    await global_bus.emit("agent.route_recovered", {"agent_id": agent_id.lower()})
    return {"status": "recovered", "agent_id": agent_id.lower()}


@app.post("/api/models/recover-all")
async def recover_all_routes():
    """Recover all 18 agents back to their Primary models and reset all circuit breakers."""
    from marlow.llm import central_model_router
    central_model_router.recover_primary()
    await global_bus.emit("agents.routes_recovered", {})
    return {"status": "all_recovered"}



@app.post("/api/agents/{agent_id}/pause")
async def pause_agent(agent_id: str):
    """Pause an agent's active execution loop."""
    try:
        agent = agent_org.get(agent_id)
        agent.paused = True
        agent.state = AgentState.IDLE
        await global_bus.emit("agent.state", {
            "agent_id": agent_id.lower(),
            "state": AgentState.IDLE.value,
            "activity": "Paused by operator",
        })
        return {"status": "paused", "agent_id": agent_id}
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_id}' not found.")


@app.post("/api/agents/{agent_id}/resume")
async def resume_agent(agent_id: str):
    """Resume a paused agent."""
    try:
        agent = agent_org.get(agent_id)
        agent.paused = False
        await global_bus.emit("agent.state", {
            "agent_id": agent_id.lower(),
            "state": AgentState.IDLE.value,
            "activity": "Resumed - ready for instructions",
        })
        return {"status": "resumed", "agent_id": agent_id}
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_id}' not found.")


@app.get("/api/departments")
async def list_departments():
    """List all 8 specialized departments."""
    snapshot = build_organization_snapshot()
    return snapshot["payload"]["departments"]


@app.get("/api/tasks")
async def list_tasks():
    """List all tasks in the DAG."""
    return [t.model_dump() for t in global_task_graph.list_tasks()]


@app.post("/api/tasks")
async def create_task(req: TaskCreateRequest):
    """Create a task in the DAG."""
    task = global_task_graph.create_task(
        title=req.title,
        description=req.description,
        assignee=req.assignee,
        department=req.department,
        deps=req.deps,
        priority=req.priority,
    )
    await global_bus.emit("task.created", {"task": task.model_dump()})
    return task.model_dump()


@app.get("/api/goals")
async def list_goals():
    """List all engineering goals."""
    return [g.model_dump() for g in multi_agent_orchestrator.active_goals.values()]


@app.post("/api/goals")
async def create_goal(req: GoalCreateRequest):
    """Create a new engineering goal and trigger Marlow's decomposition."""
    goal = multi_agent_orchestrator.create_goal(
        title=req.title,
        description=req.prompt or req.title,
    )
    # Decompose asynchronously
    asyncio.create_task(
        multi_agent_orchestrator.plan_and_decompose_goal(
            goal_id=goal.id,
            requirement_prompt=req.prompt or req.title,
        )
    )
    return {"status": "initiated", "goal": goal.model_dump()}


@app.post("/api/workflows/run")
async def run_autonomous_workflow(req: WorkflowRunRequest):
    """Trigger the complete 12-stage automated engineering lifecycle."""
    import time
    goal_id = req.goal_id or f"wf-{int(time.time())}"
    workdir = req.workdir or f"data/projects/{req.project_name.lower().replace(' ', '_')}"

    report = await autonomous_workflow.execute_project_lifecycle(
        goal_id=goal_id,
        project_name=req.project_name,
        requirements_prompt=req.prompt,
        project_dir=workdir,
    )
    return {
        "status": "completed",
        "goal_id": report.goal_id,
        "project_name": report.project_name,
        "workdir": report.workdir,
        "created_files": report.created_files,
        "tests_passed": report.tests_passed,
        "tests_summary": report.tests_summary,
        "security_audit": report.security_audit,
        "decision_id": report.decision_id,
        "is_ready_for_merge": report.is_ready_for_merge,
        "duration_seconds": report.duration_seconds,
    }


@app.get("/api/decisions")
async def list_decisions():
    """List all human-in-the-loop decisions."""
    return [d.model_dump() for d in decision_manager.list_decisions()]


@app.post("/api/decisions/{decision_id}/answer")
async def answer_decision(decision_id: str, req: DecisionAnswerRequest):
    """Answer an open decision."""
    try:
        dec = decision_manager.answer_decision(
            decision_id=decision_id,
            option=req.option,
            text=req.text,
        )
        return dec.model_dump()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/analytics")
async def get_analytics():
    """Return model router usage metrics and cost estimation."""
    return global_model_router.get_metrics()


@app.get("/api/metrics/history")
async def get_metrics_history(limit: int = 50):
    """Fetch historical model analytics recordings from database."""
    return await persistence_manager.get_telemetry_history(limit=limit)


@app.post("/api/db/sync")
async def sync_database():
    """Persist active organization memory state to SQL database."""
    counts = await persistence_manager.save_organization_state()
    return {"status": "synced", "counts": counts}


@app.post("/api/db/load")
async def load_database():
    """Load and restore organization state from SQL database."""
    counts = await persistence_manager.load_organization_state()
    return {"status": "loaded", "counts": counts}


@app.get("/api/memory")
async def get_memory(q: Optional[str] = None, category: Optional[str] = None, limit: int = 10):
    """Search or list semantic vector memories in Qdrant."""
    if q:
        entries = vector_memory.search(query=q, category=category, limit=limit)
    else:
        entries = vector_memory.list_all(category=category, limit=limit)

    return [
        {
            "id": m.id,
            "topic": m.topic,
            "content": m.content,
            "category": m.category,
            "author": m.author,
            "timestamp": m.timestamp,
            "score": m.score,
            "metadata": m.metadata,
        }
        for m in entries
    ]


@app.get("/api/projects/{project_id}/memory")
async def get_project_memory_library(
    project_id: str,
    authorization: Optional[str] = Header(default=None),
):
    """Aggregate shared vector memory, research/architecture specs, department notes & instructions for the Memory Library."""
    user = await _require_auth_user(authorization)
    try:
        ws = await project_service.get_workspace(user["id"], project_id)
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)

    proj = ws["project"]
    all_mem = vector_memory.list_all(limit=40)
    project_memories = [
        {
            "id": m.id,
            "topic": m.topic,
            "content": m.content,
            "category": m.category,
            "author": m.author,
            "timestamp": m.timestamp,
        }
        for m in all_mem
        if (m.metadata or {}).get("project_id") == project_id or proj["name"].lower() in (m.topic + " " + m.content).lower()
    ]

    docs: Dict[str, str] = {}
    for doc_name in ("REQUIREMENTS.md", "ARCHITECTURE.md", "README.md"):
        if doc_name in ws.get("files", []):
            try:
                file_res = await project_service.read_workspace_file(user["id"], project_id, doc_name)
                docs[doc_name] = file_res.get("content", "")[:2400]
            except Exception:
                pass

    dept_notes = []
    for d in org_registry.list_all():
        for note in d.memory.notes[-5:]:
            dept_notes.append({"department": d.dept_type.value, "note": note})

    return {
        "project_id": project_id,
        "project_name": proj["name"],
        "instructions": proj.get("preferences") or proj.get("description") or "",
        "memories": project_memories,
        "documents": docs,
        "department_notes": dept_notes,
        "conversations_count": len(ws.get("conversations", [])),
    }


@app.post("/api/memory")
async def store_memory(req: MemoryStoreRequest):
    """Store new semantic vector memory into Qdrant."""
    mem_id = vector_memory.store(
        topic=req.topic,
        content=req.content,
        category=req.category,
        author=req.author,
        metadata=req.metadata,
    )
    return {"status": "stored", "id": mem_id, "topic": req.topic}



@app.get("/api/rooms")
async def list_rooms():
    """Return the 20 virtual headquarters rooms and workstation coordinates."""
    rooms = []
    for r in room_registry.list_all_rooms():
        rooms.append({
            "room_id": r.room_id,
            "name": r.name,
            "department": r.department.value,
            "center": list(r.center),
            "size": list(r.size),
            "bounds": list(r.bounds),
            "assigned_agents": r.assigned_agents,
            "workstations": [
                {
                    "agent_id": ws.agent_id,
                    "label": ws.label,
                    "desk": list(ws.desk_pos),
                    "chair": list(ws.chair_pos),
                    "monitor": list(ws.monitor_pos),
                }
                for ws in r.workstations
            ],
        })
    return rooms


@app.get("/api/interactive")
async def list_interactive_objects():
    """List all 15 interactive objects."""
    objs = []
    for obj in interactive_registry.list_all():
        objs.append({
            "id": obj.id,
            "name": obj.name,
            "room": obj.room_name,
            "interaction_type": obj.interaction_type,
            "description": obj.description,
            "actions": [{"id": a.action_id, "label": a.label, "desc": a.description} for a in obj.actions],
        })
    return objs


@app.get("/api/interactive/{object_id}")
async def get_interactive_object(object_id: str):
    """Get live data payload for an interactive object."""
    payload = interactive_registry.get_state_payload(object_id)
    if "error" in payload:
        raise HTTPException(status_code=404, detail=payload["error"])
    return payload


@app.post("/api/interactive/{object_id}/action")
async def execute_interactive_action(object_id: str, req: InteractiveActionRequest):
    """Execute action on an interactive object."""
    result = await interactive_registry.execute_action(
        obj_id=object_id,
        action_id=req.action_id,
        params=req.params,
    )
    if result.get("status") == "error":
        raise HTTPException(status_code=400, detail=result.get("message"))
    return result


# --- Authentication & GitHub Account Connection ---

_oauth_states: set[str] = set()


def _extract_bearer_token(authorization: Optional[str]) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Bearer token.")
    return authorization.split(" ", 1)[1].strip()


@app.post("/api/auth/register")
async def register_account(req: RegisterRequest):
    """Create a new user account with optional GitHub profile/repo link."""
    try:
        user, token = await auth_service.register_user(
            username=req.username,
            email=req.email,
            password=req.password,
            full_name=req.full_name,
            github_link=req.github_link,
        )
        return {"status": "created", "token": token, "user": user}
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.post("/api/auth/login")
async def login_account(req: LoginRequest):
    """Sign in with username or email and password."""
    try:
        user, token = await auth_service.login_user(
            identifier=req.identifier,
            password=req.password,
            remember_me=req.remember_me,
        )
        return {"status": "authenticated", "token": token, "user": user}
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.post("/api/auth/forgot-password")
async def forgot_password(req: ForgotPasswordRequest):
    """Issue a time-limited password recovery token for a registered account."""
    try:
        return await auth_service.request_password_reset(req.email)
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.post("/api/auth/reset-password")
async def reset_password_endpoint(req: ResetPasswordRequest):
    """Reset account password using a valid recovery token."""
    try:
        return await auth_service.reset_password(req.email, req.recovery_token, req.new_password)
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.patch("/api/auth/profile")
async def update_user_profile(
    req: ProfileUpdateRequest,
    authorization: Optional[str] = Header(default=None),
):
    """Update authenticated user's profile display name and role."""
    token = _extract_bearer_token(authorization)
    try:
        user = await auth_service.update_profile(token, full_name=req.full_name, role=req.role)
        return {"status": "updated", "user": user}
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.get("/api/auth/google/status")
async def google_oauth_status():
    """Check whether Google OAuth client credentials are configured."""
    configured = bool(
        settings.google_client_id
        and settings.google_client_secret
        and "your_google_oauth" not in settings.google_client_id
    )
    return {
        "oauth_configured": configured,
        "redirect_uri": settings.google_redirect_uri,
    }


@app.get("/api/auth/me")
async def get_current_user(authorization: Optional[str] = Header(default=None)):
    """Retrieve currently authenticated user profile."""
    token = _extract_bearer_token(authorization)
    try:
        user = await auth_service.get_user_by_token(token)
        return {"user": user}
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.get("/api/auth/github/repos")
async def list_user_github_repos(authorization: Optional[str] = Header(default=None)):
    """Pull public GitHub repositories for the authenticated user's linked GitHub handle."""
    user = await _require_auth_user(authorization)
    if not user.get("github_connected") or not user.get("github_username"):
        raise HTTPException(
            status_code=403,
            detail="GitHub connection is required to fetch repositories.",
        )
    return await fetch_github_repos(
        user["github_username"],
        specific_repo_url=user.get("github_repo_url"),
    )


@app.post("/api/projects/import-github")
async def import_github_repository(
    req: GitHubRepoImportRequest,
    authorization: Optional[str] = Header(default=None),
):
    """Clone/pull an existing GitHub repository into an isolated MARLOW AI project workspace."""
    user = await _require_auth_user(authorization)
    if not user.get("github_connected"):
        raise HTTPException(
            status_code=403,
            detail="GitHub connection is compulsory. Please link your GitHub account first.",
        )
    try:
        return await project_service.import_github_repo(
            user_id=user["id"],
            repo_url=req.repo_url,
            name=req.name,
            description=req.description,
            language=req.language,
            operating_mode=req.operating_mode,
        )
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.post("/api/auth/github/link")
async def link_github_account(
    req: GitHubLinkRequest,
    authorization: Optional[str] = Header(default=None),
):
    """Link a GitHub profile URL, repository link, or handle to current user."""
    token = _extract_bearer_token(authorization)
    try:
        user, api_verified = await auth_service.link_github(token, req.github_link)
        return {"status": "connected", "verified_via_api": api_verified, "user": user}
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.post("/api/auth/github/unlink")
async def unlink_github_account(authorization: Optional[str] = Header(default=None)):
    """Disconnect GitHub link from current user account."""
    token = _extract_bearer_token(authorization)
    try:
        user = await auth_service.unlink_github(token)
        return {"status": "disconnected", "user": user}
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.get("/api/auth/github/status")
async def github_oauth_status():
    """Check whether GitHub OAuth app credentials are configured in .env."""
    configured = bool(
        settings.github_client_id
        and settings.github_client_secret
        and "your_github_oauth" not in settings.github_client_id
    )
    return {
        "oauth_configured": configured,
        "redirect_uri": settings.github_redirect_uri,
    }


@app.get("/api/auth/github/oauth")
async def github_oauth_redirect():
    """Initiate GitHub OAuth 2.0 flow when configured."""
    if not settings.github_client_id or "your_github_oauth" in settings.github_client_id:
        raise HTTPException(
            status_code=400,
            detail="GitHub OAuth Client ID is not configured in .env. Use direct GitHub Link Connection instead.",
        )
    state = secrets.token_urlsafe(24)
    _oauth_states.add(state)
    auth_url = (
        f"https://github.com/login/oauth/authorize"
        f"?client_id={settings.github_client_id}"
        f"&redirect_uri={settings.github_redirect_uri}"
        f"&scope=read:user,user:email"
        f"&state={state}"
    )
    return RedirectResponse(url=auth_url)


@app.get("/api/auth/github/callback")
async def github_oauth_callback(code: str, state: str):
    """Complete GitHub OAuth callback and redirect back to Control Center with token."""
    if state not in _oauth_states:
        raise HTTPException(status_code=400, detail="Invalid OAuth state parameter.")
    _oauth_states.discard(state)

    if not settings.github_client_id or not settings.github_client_secret:
        raise HTTPException(status_code=400, detail="GitHub OAuth not configured.")

    async with httpx.AsyncClient(timeout=10.0) as client:
        token_resp = await client.post(
            "https://github.com/login/oauth/access_token",
            headers={"Accept": "application/json"},
            data={
                "client_id": settings.github_client_id,
                "client_secret": settings.github_client_secret,
                "code": code,
                "redirect_uri": settings.github_redirect_uri,
            },
        )
        token_data = token_resp.json()
        access_token = token_data.get("access_token")
        if not access_token:
            raise HTTPException(status_code=400, detail="Failed to obtain GitHub access token.")

        user_resp = await client.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/vnd.github+json",
            },
        )
        if user_resp.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to fetch GitHub user profile.")
        gh_profile = user_resp.json()

    _, session_token = await auth_service.login_with_github_oauth_profile(gh_profile)
    return RedirectResponse(url=f"/?auth_token={session_token}")


# --- User-Isolated Projects, Workspaces & Persistent Agent Chat ---

async def _require_auth_user(authorization: Optional[str]) -> Dict[str, Any]:
    token = _extract_bearer_token(authorization)
    try:
        return await auth_service.get_user_by_token(token)
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.get("/api/projects")
async def list_user_projects(authorization: Optional[str] = Header(default=None)):
    """List projects owned by the authenticated user."""
    user = await _require_auth_user(authorization)
    return await project_service.list_projects(user["id"])


@app.post("/api/projects")
async def create_user_project(
    req: ProjectCreateRequest,
    authorization: Optional[str] = Header(default=None),
):
    """Create a user-isolated software project, workspace, memory, and kickoff chat."""
    user = await _require_auth_user(authorization)
    if not user.get("github_connected"):
        raise HTTPException(
            status_code=403,
            detail="GitHub connection is compulsory. Please link your GitHub account before creating projects.",
        )
    resolved_github = (req.github_repo or "").strip() or user.get("github_repo_url") or user.get("github_profile_url")
    try:
        return await project_service.create_project(
            user_id=user["id"],
            name=req.name,
            description=req.description,
            category=req.category,
            language=req.language,
            tech_stack=req.tech_stack,
            project_type=req.project_type,
            github_repo=resolved_github,
            preferences=req.preferences,
            operating_mode=req.operating_mode,
        )
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.get("/api/projects/{project_id}")
async def get_project_workspace(
    project_id: str,
    authorization: Optional[str] = Header(default=None),
):
    """Load complete isolated workspace state for a user project."""
    user = await _require_auth_user(authorization)
    try:
        return await project_service.get_workspace(user["id"], project_id)
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.patch("/api/projects/{project_id}")
async def update_project_settings(
    project_id: str,
    req: ProjectUpdateRequest,
    authorization: Optional[str] = Header(default=None),
):
    """Update project metadata or operating mode (supervised/balanced/autonomous)."""
    user = await _require_auth_user(authorization)
    try:
        proj = await project_service.update_project(user["id"], project_id, req.model_dump(exclude_none=True))
        return {"project": proj}
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.delete("/api/projects/{project_id}")
async def delete_project_workspace(
    project_id: str,
    authorization: Optional[str] = Header(default=None),
):
    """Delete an owned project workspace and all associated chats, tasks, and files."""
    user = await _require_auth_user(authorization)
    try:
        return await project_service.delete_project(user["id"], project_id)
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.get("/api/projects/{project_id}/files")
async def read_project_file(
    project_id: str,
    path: str,
    authorization: Optional[str] = Header(default=None),
):
    """Safely read source code/documentation file inside project workspace."""
    user = await _require_auth_user(authorization)
    try:
        return await project_service.read_workspace_file(user["id"], project_id, path)
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.get("/api/projects/{project_id}/preview/{file_path:path}")
async def preview_project_file(
    project_id: str,
    file_path: str,
    request: Request,
    token: Optional[str] = None,
    authorization: Optional[str] = Header(default=None),
):
    """Serve live runnable HTML/CSS/JS preview of a user's completed project."""
    effective_token = token
    if not effective_token:
        effective_token = request.cookies.get("marlow_preview_token") or request.cookies.get("token")
    if not effective_token:
        referer = request.headers.get("referer", "")
        if "token=" in referer:
            from urllib.parse import urlparse, parse_qs
            parsed_ref = urlparse(referer)
            qs = parse_qs(parsed_ref.query)
            if "token" in qs and qs["token"]:
                effective_token = qs["token"][0]

    auth_header = authorization or (f"Bearer {effective_token}" if effective_token else None)
    user = await _require_auth_user(auth_header)
    target = file_path.strip("/") or "src/static/index.html"
    try:
        try:
            file_data = await project_service.read_workspace_file(user["id"], project_id, target)
        except ProjectError as pe:
            if pe.status_code == 404:
                if not target.startswith("src/static/"):
                    file_data = await project_service.read_workspace_file(user["id"], project_id, f"src/static/{target}")
                else:
                    alt_target = target.replace("src/static/", "", 1)
                    file_data = await project_service.read_workspace_file(user["id"], project_id, alt_target)
            else:
                raise
        content = file_data["content"]
        mime, _ = mimetypes.guess_type(target)

        # For HTML pages, ensure 100% resilient UI by inlining CSS/JS & preserving preview auth
        if target.endswith(".html") or mime == "text/html":
            has_embedded_styles = "<style id=\"marlow-theme\"" in content or "<style id='marlow-theme'" in content or "<style id='cherish-theme'" in content
            
            # 1. Inline stylesheet if present or apply bulletproof universal theme
            if not has_embedded_styles:
                inlined_css = ""
                for css_candidate in ("src/static/styles.css", "styles.css", "src/styles.css", "src/static/style.css"):
                    try:
                        css_data = await project_service.read_workspace_file(user["id"], project_id, css_candidate)
                        inlined_css = css_data["content"]
                        break
                    except Exception:
                        continue

                # If no CSS file exists in workspace (legacy or incomplete projects), inject universal dark UI theme
                if not inlined_css and "<style" not in content:
                    inlined_css = """/* Universal Marlow AI Fallback Design System */
:root {
    --bg-dark: #0b0f19;
    --card-dark: #111827;
    --border-dark: #1f2937;
    --accent: #6366f1;
    --accent-hover: #4f46e5;
    --accent-cyan: #06b6d4;
    --text-main: #f9fafb;
    --text-muted: #9ca3af;
    --success: #10b981;
    --danger: #ef4444;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
    background: var(--bg-dark);
    color: var(--text-main);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    line-height: 1.6;
    display: flex;
    min-height: 100vh;
}
aside {
    width: 250px;
    background: #070a12;
    border-right: 1px solid var(--border-dark);
    padding: 24px 16px;
    display: flex;
    flex-direction: column;
    gap: 18px;
    height: 100vh;
    position: sticky;
    top: 0;
}
.brand { display: flex; align-items: center; gap: 10px; padding-bottom: 14px; border-bottom: 1px solid var(--border-dark); }
.brand-logo, .brand-icon { width: 36px; height: 36px; background: linear-gradient(135deg, var(--accent), var(--accent-cyan)); border-radius: 8px; display: flex; align-items: center; justify-content: center; font-weight: 800; color: #fff; font-size: 16px; }
.brand h1, .brand h2 { font-size: 14px; font-weight: 800; color: #fff; }
.brand p { font-size: 10px; color: var(--accent-cyan); text-transform: uppercase; font-weight: 700; }
nav { display: flex; flex-direction: column; gap: 4px; }
.nav-link { display: flex; align-items: center; gap: 10px; padding: 9px 12px; border-radius: 8px; color: var(--text-muted); text-decoration: none; font-size: 13px; font-weight: 600; transition: all 0.15s; }
.nav-link:hover { background: #161f30; color: #fff; }
.nav-link.active { background: linear-gradient(135deg, var(--accent), var(--accent-hover)); color: #fff; font-weight: 700; }
main { flex: 1; padding: 32px; max-width: 1200px; overflow-y: auto; }
header { margin-bottom: 24px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 14px; }
header h1, header h2 { font-size: 22px; font-weight: 800; color: #fff; }
header p { font-size: 12px; color: var(--text-muted); margin-top: 2px; }
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 24px; }
.kpi-card { background: var(--card-dark); border: 1px solid var(--border-dark); border-radius: 12px; padding: 18px; }
.kpi-label { font-size: 11px; text-transform: uppercase; color: var(--text-muted); font-weight: 700; }
.kpi-val { font-size: 24px; font-weight: 800; color: #fff; margin: 4px 0; font-family: monospace; }
.card, .table-card { background: var(--card-dark); border: 1px solid var(--border-dark); border-radius: 12px; padding: 20px; margin-bottom: 20px; }
.btn { display: inline-flex; align-items: center; gap: 6px; padding: 8px 16px; border-radius: 8px; font-size: 12px; font-weight: 700; cursor: pointer; text-decoration: none; border: none; }
.btn-primary { background: linear-gradient(135deg, var(--accent), var(--accent-hover)); color: #fff; }
table { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 10px; }
th { text-align: left; padding: 10px 14px; background: #0c121e; color: var(--text-muted); font-weight: 700; font-size: 11px; text-transform: uppercase; border-bottom: 1px solid var(--border-dark); }
td { padding: 12px 14px; border-bottom: 1px solid var(--border-dark); color: var(--text-main); }
input, select, textarea { background: #070a12; border: 1px solid var(--border-dark); color: #fff; padding: 8px 12px; border-radius: 8px; font-size: 13px; }
.badge { display: inline-block; padding: 2px 8px; border-radius: 6px; font-size: 10px; font-weight: 700; }
"""

                if inlined_css:
                    css_tag = f"\n<style id='inlined-marlow-theme'>\n{inlined_css}\n</style>\n"
                    if "</head>" in content:
                        content = content.replace("</head>", f"{css_tag}</head>", 1)
                    elif "<body" in content:
                        content = content.replace("<body", f"{css_tag}<body", 1)

            # 2. Inline shared store/script if present and not already embedded
            has_embedded_script = "<script id=\"marlow-store\"" in content or "<script id='marlow-store'" in content or "<script id='cherish-store'" in content
            if not has_embedded_script:
                for script_candidate in (
                    "src/static/shared.js", "src/static/store.js", "src/static/portal.js",
                    "src/static/portfolio.js", "src/static/app.js",
                    "shared.js", "store.js", "portal.js", "portfolio.js", "app.js",
                ):
                    try:
                        js_data = await project_service.read_workspace_file(user["id"], project_id, script_candidate)
                        js_tag = f"\n<script id='inlined-marlow-store'>\n{js_data['content']}\n</script>\n"
                        if "</body>" in content:
                            content = content.replace("</body>", f"{js_tag}</body>", 1)
                        break
                    except Exception:
                        continue

            # 3. Inject relative link navigation token preserver
            if effective_token:
                nav_script = f"""
<script id="marlow-preview-nav">
(function() {{
    const previewTok = "{effective_token}";
    function patchLinks() {{
        document.querySelectorAll("a[href]").forEach(function(a) {{
            const href = a.getAttribute("href");
            if (href && !href.startsWith("http") && !href.startsWith("#") && !href.startsWith("mailto:") && !href.startsWith("javascript:") && !href.includes("token=")) {{
                const sep = href.includes("?") ? "&" : "?";
                a.setAttribute("href", href + sep + "token=" + encodeURIComponent(previewTok));
            }}
        }});
    }}
    if (document.readyState === "loading") {{
        document.addEventListener("DOMContentLoaded", patchLinks);
    }} else {{
        patchLinks();
    }}
}})();
</script>
"""
                if "</body>" in content:
                    content = content.replace("</body>", f"{nav_script}</body>", 1)

        res = Response(content=content, media_type=mime or "text/html")
        if effective_token:
            res.set_cookie(
                key="marlow_preview_token",
                value=effective_token,
                max_age=86400,
                path="/",
                samesite="lax",
                httponly=False,
            )
        return res
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.post("/api/projects/{project_id}/pause")
async def pause_project_execution(
    project_id: str,
    authorization: Optional[str] = Header(default=None),
):
    """Pause autonomous loops for this project."""
    user = await _require_auth_user(authorization)
    try:
        agent_loop_runner.pause_project(project_id)
        proj = await project_service.update_project(user["id"], project_id, {"status": "paused"})
        return {"status": "paused", "project": proj}
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.post("/api/projects/{project_id}/resume")
async def resume_project_execution(
    project_id: str,
    authorization: Optional[str] = Header(default=None),
):
    """Resume paused execution for this project."""
    user = await _require_auth_user(authorization)
    try:
        agent_loop_runner.resume_project(project_id)
        proj = await project_service.update_project(user["id"], project_id, {"status": "active"})
        return {"status": "active", "project": proj}
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.post("/api/projects/{project_id}/loop/repair")
async def run_project_qa_repair_loop(
    project_id: str,
    authorization: Optional[str] = Header(default=None),
):
    """Execute Finch->Clover->Rowan->Sable->Ash->Marlow bug detection and repair loop."""
    user = await _require_auth_user(authorization)
    try:
        ws = await project_service.get_workspace(user["id"], project_id)
        proj = ws["project"]
        rep = await agent_loop_runner.run_bug_detection_and_repair_loop(
            project_id=project_id,
            project_name=proj["name"],
            workdir=proj["path"],
            operating_mode=proj["operating_mode"],
        )
        return {
            "project_id": rep.project_id,
            "passed": rep.passed,
            "status": rep.status,
            "cycles_executed": rep.cycles_executed,
            "syntax_valid": rep.syntax_valid,
            "security_issues": rep.security_issues,
            "ash_latency_ms": rep.ash_latency_ms,
            "decision_id": rep.decision_id,
            "test_output": rep.test_output,
            "history": rep.history,
        }
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.get("/api/projects/{project_id}/conversations")
async def list_project_conversations(
    project_id: str,
    authorization: Optional[str] = Header(default=None),
):
    user = await _require_auth_user(authorization)
    try:
        return await project_service.list_conversations(user["id"], project_id)
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.post("/api/projects/{project_id}/conversations")
async def create_project_conversation(
    project_id: str,
    req: ConversationRequest,
    authorization: Optional[str] = Header(default=None),
):
    user = await _require_auth_user(authorization)
    try:
        return await project_service.create_conversation(user["id"], project_id, title=req.title)
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.patch("/api/projects/{project_id}/conversations/{conversation_id}")
async def rename_project_conversation(
    project_id: str,
    conversation_id: str,
    req: ConversationRequest,
    authorization: Optional[str] = Header(default=None),
):
    user = await _require_auth_user(authorization)
    try:
        return await project_service.rename_conversation(user["id"], project_id, conversation_id, req.title)
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.delete("/api/projects/{project_id}/conversations/{conversation_id}")
async def delete_project_conversation(
    project_id: str,
    conversation_id: str,
    authorization: Optional[str] = Header(default=None),
):
    user = await _require_auth_user(authorization)
    try:
        await project_service.delete_conversation(user["id"], project_id, conversation_id)
        return {"status": "deleted", "conversation_id": conversation_id}
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.post("/api/projects/{project_id}/chat")
async def send_project_chat_message(
    project_id: str,
    req: ChatMessageRequest,
    authorization: Optional[str] = Header(default=None),
):
    """Send message to Marlow or @AgentName within isolated project workspace."""
    user = await _require_auth_user(authorization)
    try:
        return await project_service.send_chat_message(
            user_id=user["id"],
            username=user["username"],
            project_id=project_id,
            conversation_id=req.conversation_id,
            content=req.content,
            attachments=req.attachments,
            execute_build=req.execute_build,
        )
    except ProjectError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@app.get("/api/settings/status")
async def get_system_settings_status():
    """Return safe boolean configuration indicators without leaking secrets."""
    return {
        "gemini_configured": bool(settings.gemini_api_key and "your_gemini" not in settings.gemini_api_key),
        "hf_configured": bool(settings.hf_token and "your_huggingface" not in settings.hf_token),
        "github_oauth_configured": bool(
            settings.github_client_id
            and settings.github_client_secret
            and "your_github_oauth" not in settings.github_client_id
        ),
        "google_oauth_configured": bool(
            settings.google_client_id
            and settings.google_client_secret
            and "your_google_oauth" not in settings.google_client_id
        ),
        "git_isolate_worktrees": settings.git_isolate_worktrees,
        "require_human_merge_approval": settings.require_human_merge_approval,
        "allow_unrestricted_bash": settings.allow_unrestricted_bash,
    }


# --- WebSocket Real-Time Synchronization Hub ---

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Bidirectional WebSocket endpoint for 2D Minecraft HQ client and React dashboard."""
    await ws_manager.connect(websocket)

    # Immediately dispatch full snapshot upon connection
    snapshot = build_organization_snapshot()
    await ws_manager.send_personal_message(snapshot, websocket)

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type", "")
            payload = data.get("payload", {})
            msg_id = data.get("id")

            logger.info(f"Received WS message: {msg_type}")

            # 1. Handshake
            if msg_type == "hello":
                await ws_manager.send_personal_message(
                    {
                        "v": 1,
                        "type": "hello.ack",
                        "id": msg_id,
                        "payload": {
                            "server": "Marlow AI Organization",
                            "version": "1.0.0",
                            "active_agents": 18,
                            "departments": 8,
                        },
                    },
                    websocket,
                )

            # 2. Snapshot Request
            elif msg_type == "snapshot.request":
                current_snapshot = build_organization_snapshot()
                if msg_id:
                    current_snapshot["id"] = msg_id
                await ws_manager.send_personal_message(current_snapshot, websocket)

            # 3. New Goal Prompt
            elif msg_type == "goal.new":
                title = payload.get("title", "New Project Goal")
                prompt = payload.get("prompt", title)
                goal = multi_agent_orchestrator.create_goal(title=title, description=prompt)
                asyncio.create_task(
                    multi_agent_orchestrator.plan_and_decompose_goal(
                        goal_id=goal.id,
                        requirement_prompt=prompt,
                    )
                )
                await ws_manager.send_personal_message(
                    {
                        "v": 1,
                        "type": "goal.ack",
                        "id": msg_id,
                        "payload": {"goal_id": goal.id, "status": "initiated"},
                    },
                    websocket,
                )

            # 4. Create Task
            elif msg_type == "task.create":
                task = global_task_graph.create_task(
                    title=payload.get("title", "Untitled Task"),
                    description=payload.get("description"),
                    assignee=payload.get("assignee"),
                    deps=payload.get("deps", []),
                )
                await ws_manager.broadcast({
                    "v": 1,
                    "type": "task.upsert",
                    "payload": task.model_dump(),
                })

            # 5. Answer Decision
            elif msg_type == "decision.answer":
                dec_id = payload.get("decision_id")
                option = payload.get("option")
                text = payload.get("text")
                if dec_id:
                    try:
                        dec = decision_manager.answer_decision(dec_id, option=option, text=text)
                        await ws_manager.broadcast({
                            "v": 1,
                            "type": "decision.upsert",
                            "payload": dec.model_dump(),
                        })
                    except Exception as err:
                        logger.warning(f"Error answering decision {dec_id}: {err}")

            # 6. Reassign Model
            elif msg_type == "agent.set_model":
                agent_id = payload.get("agent_id")
                model = payload.get("model")
                if agent_id and model:
                    try:
                        global_model_router.reassign_agent_model(agent_id, model)
                        await ws_manager.broadcast({
                            "v": 1,
                            "type": "agent.model_changed",
                            "payload": {"agent_id": agent_id, "model": model},
                        })
                    except Exception as err:
                        logger.warning(f"Error reassigning model: {err}")

            # 7. Pause / Resume Agent
            elif msg_type == "agent.pause":
                aid = payload.get("agent_id")
                if aid:
                    try:
                        ag = agent_org.get(aid)
                        ag.paused = True
                        await ws_manager.broadcast({
                            "v": 1,
                            "type": "agent.state",
                            "payload": {"agent_id": aid, "paused": True},
                        })
                    except KeyError:
                        pass

            elif msg_type == "agent.resume":
                aid = payload.get("agent_id")
                if aid:
                    try:
                        ag = agent_org.get(aid)
                        ag.paused = False
                        await ws_manager.broadcast({
                            "v": 1,
                            "type": "agent.state",
                            "payload": {"agent_id": aid, "paused": False},
                        })
                    except KeyError:
                        pass

            # 8. Interactive Terminal Action
            elif msg_type == "interactive.action":
                obj_id = payload.get("object_id")
                action_id = payload.get("action_id")
                params = payload.get("params", {})
                if obj_id and action_id:
                    res = await interactive_registry.execute_action(obj_id, action_id, params)
                    await ws_manager.send_personal_message(
                        {
                            "v": 1,
                            "type": "interactive.result",
                            "id": msg_id,
                            "payload": res,
                        },
                        websocket,
                    )

    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket unhandled error: {e}")
        ws_manager.disconnect(websocket)


# Mount compiled React Control Center dashboard if available
from pathlib import Path
from fastapi.staticfiles import StaticFiles

web_dist = Path(__file__).resolve().parent.parent / "web" / "dist"
if web_dist.exists():
    app.mount("/", StaticFiles(directory=str(web_dist), html=True), name="control_center")

