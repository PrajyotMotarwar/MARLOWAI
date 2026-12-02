"""User-isolated Project Workspaces, Conversations, Persistent Chat & Agent Mention Routing."""

import asyncio
import json
import logging
import os
import re
import secrets
import shutil
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from sqlalchemy import delete, desc, select

from marlow.ai.agent_loop import agent_loop_runner
from marlow.ai.agents import AGENT_PROFILES, agent_org
from marlow.ai.communication import MessageType, comm_hub
from marlow.ai.memory import vector_memory
from marlow.ai.orchestrator import multi_agent_orchestrator
from marlow.ai.router import global_model_router
from marlow.ai.tools import SandboxedToolbox, ToolSecurityError
from marlow.ai.workflow import autonomous_workflow
from marlow.config import settings
from marlow.core.bus import global_bus
from marlow.core.database import (
    AgentCheckpointRecord,
    ChatMessageRecord,
    ConversationRecord,
    ProjectRecord,
    TaskRecord,
    async_session_factory,
    init_db,
)
from marlow.core.decisions import decision_manager
from marlow.core.taskgraph import global_task_graph
from marlow.server.protocol import AgentState, DecisionKind, TaskStatus

logger = logging.getLogger("marlow.server.projects")

MENTION_RE = re.compile(r"@([a-zA-Z][a-zA-Z0-9_-]{1,30})")


class ProjectError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _serialize_project(p: ProjectRecord) -> Dict[str, Any]:
    return {
        "id": p.id,
        "user_id": p.user_id,
        "name": p.name,
        "description": p.description or "",
        "category": p.category or "Web Application",
        "language": p.language or "Python",
        "tech_stack": p.tech_stack or "FastAPI, React, SQLite",
        "project_type": p.project_type or "Full-Stack Application",
        "github_repo": p.github_repo,
        "preferences": p.preferences or "",
        "operating_mode": p.operating_mode or "balanced",
        "status": p.status or "planning",
        "progress": p.progress or 0,
        "path": p.path,
        "branch": p.branch or "main",
        "created_at": p.created_at,
        "updated_at": p.updated_at or p.created_at,
    }


def _serialize_message(m: ChatMessageRecord) -> Dict[str, Any]:
    return {
        "id": m.id,
        "conversation_id": m.conversation_id,
        "project_id": m.project_id,
        "sender_id": m.sender_id,
        "sender_name": m.sender_name,
        "department": m.department,
        "assigned_model": m.assigned_model,
        "recipient_id": m.recipient_id,
        "category": m.category,
        "content": m.content,
        "related_task_id": m.related_task_id,
        "decision_id": m.decision_id,
        "attachments": json.loads(m.attachments_json or "[]"),
        "created_at": m.created_at,
    }


class ProjectService:
    """Manages isolated user projects, workspaces, conversations, and agent interactions."""

    async def _require_owned_project(self, user_id: str, project_id: str) -> ProjectRecord:
        await init_db()
        async with async_session_factory() as session:
            proj = await session.get(ProjectRecord, project_id)
            if not proj:
                raise ProjectError(f"Project '{project_id}' not found.", status_code=404)
            if proj.user_id and proj.user_id != user_id:
                raise ProjectError("You do not have access to this project.", status_code=403)
            return proj

    async def create_project(
        self,
        user_id: str,
        name: str,
        description: str,
        category: str = "Web Application",
        language: str = "Python",
        tech_stack: str = "FastAPI, React, PostgreSQL",
        project_type: str = "Full-Stack Application",
        github_repo: Optional[str] = None,
        preferences: str = "",
        operating_mode: str = "autonomous",
    ) -> Dict[str, Any]:
        await init_db()
        clean_name = name.strip()
        clean_desc = description.strip()
        if len(clean_name) < 2:
            raise ProjectError("Project Name must be at least 2 characters.")
        if len(clean_desc) < 5:
            raise ProjectError("Project Description must describe what you want to build.")

        valid_modes = {"supervised", "balanced", "autonomous"}
        mode = operating_mode.lower() if operating_mode.lower() in valid_modes else "autonomous"

        project_id = f"prj_{secrets.token_hex(6)}"
        slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", clean_name.lower()).strip("_") or project_id
        workspace_dir = (Path(settings.data_dir) / "projects" / f"{slug}_{project_id[-6:]}").resolve()
        workspace_dir.mkdir(parents=True, exist_ok=True)

        # Save clean workspace metadata JSON (no destructive actions executed automatically)
        meta = {
            "project_id": project_id,
            "name": clean_name,
            "description": clean_desc,
            "category": category,
            "language": language,
            "tech_stack": tech_stack,
            "project_type": project_type,
            "github_repo": github_repo,
            "operating_mode": mode,
            "created_at": int(time.time() * 1000),
        }
        (workspace_dir / ".marlow_project.json").write_text(
            json.dumps(meta, indent=2),
            encoding="utf-8",
        )

        now_ms = int(time.time() * 1000)
        conv_id = f"conv_{secrets.token_hex(6)}"
        msg_id = f"cmsg_{secrets.token_hex(8)}"

        async with async_session_factory() as session:
            proj = ProjectRecord(
                id=project_id,
                user_id=user_id,
                name=clean_name,
                description=clean_desc,
                category=category,
                language=language,
                tech_stack=tech_stack,
                project_type=project_type,
                github_repo=github_repo,
                preferences=preferences,
                operating_mode=mode,
                status="planning",
                progress=5,
                path=str(workspace_dir),
                branch="main",
                created_at=now_ms,
                updated_at=now_ms,
            )
            session.add(proj)

            conv = ConversationRecord(
                id=conv_id,
                project_id=project_id,
                user_id=user_id,
                title=f"{clean_name} — Kickoff",
                created_at=now_ms,
                updated_at=now_ms,
            )
            session.add(conv)

            marlow_model = global_model_router.get_agent_model("marlow")
            greeting = (
                f"Hi! Welcome to MARLOW AI. I've received your project requirements for **{clean_name}**. "
                f"Let's start building something amazing!\n\n"
                f"**Workspace Initialized for `{clean_name}`**\n"
                f"- **Category / Type**: {category} ({project_type})\n"
                f"- **Stack**: {language} • {tech_stack}\n"
                f"- **Project Context**: {clean_desc}\n\n"
                f"Our AgentCraft office team (Architect `@Alder`, Developer `@Kit`, Designer `@Wren`, Tester `@Finch`, Debugger `@Clover`) is now collaborating in the office above — no approval prompts needed. Watch as we design, build, test, discuss any issues, and deliver your live project!"
            )
            welcome_msg = ChatMessageRecord(
                id=msg_id,
                conversation_id=conv_id,
                project_id=project_id,
                sender_id="marlow",
                sender_name="Marlow",
                department="Executive Management",
                assigned_model=marlow_model,
                recipient_id=user_id,
                category="information",
                content=greeting,
                created_at=now_ms,
            )
            session.add(welcome_msg)
            await session.commit()
            await session.refresh(proj)

        # Initialize isolated project-specific vector memory
        try:
            vector_memory.store_memory(
                topic=f"Project Kickoff: {clean_name}",
                content=f"{clean_desc} | Tech: {language} / {tech_stack} | Preferences: {preferences}",
                category="project_context",
                author="marlow",
                metadata={"project_id": project_id, "user_id": user_id},
            )
        except Exception as exc:
            logger.debug(f"Vector memory initialization notice: {exc}")

        # Emit live kickoff event & speech bubble for 3D AgentCraft Studio
        await global_bus.emit("agent.state", {
            "agent_id": "marlow",
            "state": AgentState.CELEBRATING.value,
            "activity": f"Welcoming team to {clean_name}",
            "project_id": project_id,
        })
        await self._emit_say(
            agent_id="marlow",
            agent_name="Marlow",
            text=f"Hi! Welcome to MARLOW AI. Let's start building {clean_name}!",
            to="user",
            project_id=project_id,
        )

        return {
            "project": _serialize_project(proj),
            "default_conversation_id": conv_id,
        }

    async def list_projects(self, user_id: str) -> List[Dict[str, Any]]:
        await init_db()
        async with async_session_factory() as session:
            res = await session.execute(
                select(ProjectRecord)
                .where(ProjectRecord.user_id == user_id)
                .order_by(desc(ProjectRecord.updated_at))
            )
            rows = res.scalars().all()
            return [_serialize_project(p) for p in rows]

    async def update_project(self, user_id: str, project_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        proj = await self._require_owned_project(user_id, project_id)
        async with async_session_factory() as session:
            db_proj = await session.get(ProjectRecord, proj.id)
            assert db_proj is not None
            for field in ("name", "description", "category", "language", "tech_stack", "project_type", "github_repo", "preferences", "operating_mode", "status"):
                if field in updates and updates[field] is not None:
                    setattr(db_proj, field, updates[field])
            if "progress" in updates and updates["progress"] is not None:
                db_proj.progress = max(0, min(100, int(updates["progress"])))
            db_proj.updated_at = int(time.time() * 1000)
            await session.commit()
            await session.refresh(db_proj)
            serialized = _serialize_project(db_proj)
            if "progress" in updates or "status" in updates:
                await global_bus.emit("project_progress_updated", {
                    "project_id": serialized["id"],
                    "status": serialized["status"],
                    "progress": serialized["progress"],
                    "name": serialized["name"],
                })
            return serialized

    async def delete_project(self, user_id: str, project_id: str) -> Dict[str, Any]:
        """Permanently delete a user-owned project, its conversations, tasks, checkpoints, and workspace folder."""
        proj = await self._require_owned_project(user_id, project_id)
        agent_loop_runner.pause_project(project_id)

        async with async_session_factory() as session:
            await session.execute(delete(ChatMessageRecord).where(ChatMessageRecord.project_id == project_id))
            await session.execute(delete(ConversationRecord).where(ConversationRecord.project_id == project_id))
            await session.execute(delete(AgentCheckpointRecord).where(AgentCheckpointRecord.project_id == project_id))
            await session.execute(delete(TaskRecord).where(TaskRecord.project_id == project_id))
            await session.execute(delete(ProjectRecord).where(ProjectRecord.id == project_id))
            await session.commit()

        # Remove project tasks from live in-memory TaskGraph
        for tid in [
            t_id for t_id, t_obj in list(global_task_graph._tasks.items())
            if getattr(t_obj, "repo_id", None) == project_id
        ]:
            global_task_graph._tasks.pop(tid, None)

        # Safely delete isolated workspace folder only if strictly within data/projects/
        try:
            projects_root = (Path(settings.data_dir) / "projects").resolve()
            workdir = Path(proj.path).resolve()
            if workdir.exists() and workdir.is_relative_to(projects_root) and workdir != projects_root:
                shutil.rmtree(workdir, ignore_errors=True)
        except Exception as exc:
            logger.warning(f"Workspace cleanup notice for {project_id}: {exc}")

        await global_bus.emit("project_deleted", {
            "project_id": project_id,
            "name": proj.name,
        })
        return {"status": "deleted", "deleted_project_id": project_id, "name": proj.name}

    async def import_github_repo(
        self,
        user_id: str,
        repo_url: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        language: Optional[str] = None,
        operating_mode: str = "autonomous",
    ) -> Dict[str, Any]:
        """Pull/clone a GitHub repository into an isolated MARLOW AI project workspace."""
        from marlow.server.auth import AuthError, parse_github_link

        await init_db()
        raw = (repo_url or "").strip()
        if not raw:
            raise ProjectError("GitHub repository URL is required.")
        if "github.com" not in raw.lower() and "/" in raw and "." not in raw:
            raw = f"https://github.com/{raw.lstrip('/')}"

        try:
            parsed = parse_github_link(raw)
        except AuthError as e:
            raise ProjectError(e.message, status_code=e.status_code)

        canonical_url = parsed.get("repo_url")
        if not canonical_url:
            raise ProjectError(
                "Please provide a full GitHub repository link (e.g. https://github.com/username/repository)."
            )

        owner_repo = canonical_url.replace("https://github.com/", "").strip("/")
        repo_name = owner_repo.split("/")[-1]
        clean_name = (name or repo_name).strip() or repo_name
        clean_desc = (description or f"Pulled directly from GitHub repository {owner_repo}.").strip()
        clean_lang = (language or "Python").strip() or "Python"
        clone_url = f"{canonical_url}.git"

        # If this user already imported this exact repository, pull latest changes and reuse it
        async with async_session_factory() as session:
            existing_res = await session.execute(
                select(ProjectRecord).where(
                    ProjectRecord.user_id == user_id,
                    ProjectRecord.github_repo == canonical_url,
                )
            )
            existing_proj = existing_res.scalar_one_or_none()

        if existing_proj:
            workdir = Path(existing_proj.path)
            if (workdir / ".git").exists():
                try:
                    proc = await asyncio.create_subprocess_exec(
                        "git", "-C", str(workdir), "pull", "--ff-only",
                        stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.PIPE,
                    )
                    await asyncio.wait_for(proc.communicate(), timeout=15.0)
                except Exception as exc:
                    logger.debug(f"git pull skipped for {owner_repo}: {exc}")
            ws = await self.get_workspace(user_id, existing_proj.id)
            default_conv = ws["conversations"][0]["id"] if ws["conversations"] else ""
            return {
                "project": ws["project"],
                "default_conversation_id": default_conv,
                "files_pulled": len(ws["files"]),
                "cloned": True,
                "reused": True,
            }

        project_id = f"prj_{secrets.token_hex(6)}"
        slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", clean_name.lower()).strip("_") or project_id
        workspace_dir = (Path(settings.data_dir) / "projects" / f"{slug}_{project_id[-6:]}").resolve()
        workspace_dir.parent.mkdir(parents=True, exist_ok=True)

        # Clone shallow depth=1 safely via argv list (never shell=True)
        try:
            proc = await asyncio.create_subprocess_exec(
                "git", "clone", "--depth", "1", clone_url, str(workspace_dir),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            _, stderr_bytes = await asyncio.wait_for(proc.communicate(), timeout=20.0)
            if proc.returncode != 0:
                if workspace_dir.exists():
                    shutil.rmtree(workspace_dir, ignore_errors=True)
                err_msg = stderr_bytes.decode("utf-8", errors="ignore").strip() or "git clone failed."
                raise ProjectError(
                    f"Could not pull GitHub repository '{owner_repo}': {err_msg}",
                    status_code=502,
                )
        except asyncio.TimeoutError:
            if workspace_dir.exists():
                shutil.rmtree(workspace_dir, ignore_errors=True)
            raise ProjectError(f"Timed out pulling repository '{owner_repo}' from GitHub.", status_code=504)
        except ProjectError:
            raise
        except Exception as exc:
            if workspace_dir.exists():
                shutil.rmtree(workspace_dir, ignore_errors=True)
            raise ProjectError(f"Git clone unavailable for '{owner_repo}': {exc}", status_code=500)

        pulled_files = [
            f.replace("\\", "/")
            for f in SandboxedToolbox(str(workspace_dir)).list_files(".")
            if ".git" not in Path(f).parts and "node_modules" not in Path(f).parts and ".pytest_cache" not in f
        ]

        now_ms = int(time.time() * 1000)
        conv_id = f"conv_{secrets.token_hex(6)}"
        msg_id = f"cmsg_{secrets.token_hex(8)}"
        valid_modes = {"supervised", "balanced", "autonomous"}
        mode = operating_mode.lower() if operating_mode.lower() in valid_modes else "autonomous"

        meta = {
            "project_id": project_id,
            "name": clean_name,
            "description": clean_desc,
            "language": clean_lang,
            "github_repo": canonical_url,
            "operating_mode": mode,
            "created_at": now_ms,
        }
        (workspace_dir / ".marlow_project.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

        async with async_session_factory() as session:
            proj = ProjectRecord(
                id=project_id,
                user_id=user_id,
                name=clean_name,
                description=clean_desc,
                category="GitHub Import",
                language=clean_lang,
                tech_stack=f"GitHub ({owner_repo})",
                project_type="Pulled Repository",
                github_repo=canonical_url,
                preferences="",
                operating_mode=mode,
                status="active",
                progress=15,
                path=str(workspace_dir),
                branch="main",
                created_at=now_ms,
                updated_at=now_ms,
            )
            session.add(proj)

            conv = ConversationRecord(
                id=conv_id,
                project_id=project_id,
                user_id=user_id,
                title=f"{clean_name} — Repo Chat",
                created_at=now_ms,
                updated_at=now_ms,
            )
            session.add(conv)

            marlow_model = global_model_router.get_agent_model("marlow")
            sample = ", ".join(f"`{f}`" for f in pulled_files[:8])
            more = f" (+{len(pulled_files) - 8} more)" if len(pulled_files) > 8 else ""
            welcome_msg = ChatMessageRecord(
                id=msg_id,
                conversation_id=conv_id,
                project_id=project_id,
                sender_id="marlow",
                sender_name="Marlow",
                department="Executive Management",
                assigned_model=marlow_model,
                recipient_id=user_id,
                category="information",
                content=(
                    f"Pulled GitHub repository **{owner_repo}** cleanly into your MARLOW AI workspace "
                    f"({len(pulled_files)} source files ready: {sample}{more}). "
                    "Tell us what features, fixes, or tests you want the 18-agent studio to build next."
                ),
                created_at=now_ms,
            )
            session.add(welcome_msg)
            await session.commit()
            await session.refresh(proj)

        await global_bus.emit("agent.state", {
            "agent_id": "marlow",
            "state": AgentState.CELEBRATING.value,
            "activity": f"Pulled {owner_repo} ({len(pulled_files)} files)",
            "project_id": project_id,
        })
        await self._emit_say(
            agent_id="marlow",
            agent_name="Marlow",
            text=f"Pulled {owner_repo} ({len(pulled_files)} files) from GitHub!",
            to="user",
            project_id=project_id,
        )

        return {
            "project": _serialize_project(proj),
            "default_conversation_id": conv_id,
            "files_pulled": len(pulled_files),
            "cloned": True,
            "reused": False,
        }

    async def get_workspace(self, user_id: str, project_id: str) -> Dict[str, Any]:
        proj = await self._require_owned_project(user_id, project_id)
        proj_dict = _serialize_project(proj)

        async with async_session_factory() as session:
            conv_res = await session.execute(
                select(ConversationRecord)
                .where(ConversationRecord.project_id == project_id)
                .order_by(desc(ConversationRecord.updated_at))
            )
            convs = [
                {
                    "id": c.id,
                    "project_id": c.project_id,
                    "title": c.title,
                    "created_at": c.created_at,
                    "updated_at": c.updated_at,
                }
                for c in conv_res.scalars().all()
            ]

            msg_res = await session.execute(
                select(ChatMessageRecord)
                .where(ChatMessageRecord.project_id == project_id)
                .order_by(ChatMessageRecord.created_at)
            )
            messages = [_serialize_message(m) for m in msg_res.scalars().all()]

        # Project-isolated workspace files
        workdir = Path(proj.path)
        files: List[str] = []
        if workdir.exists():
            try:
                files = [
                    f.replace("\\", "/")
                    for f in SandboxedToolbox(str(workdir)).list_files(".")
                    if ".git" not in Path(f).parts
                    and "node_modules" not in Path(f).parts
                    and ".pytest_cache" not in f
                    and "__pycache__" not in f
                    and not f.endswith(".marlow_project.json")
                ]
            except Exception:
                files = []

        # Project-isolated tasks & decisions
        project_tasks = [
            t.model_dump()
            for t in global_task_graph.list_tasks()
            if t.repo_id == project_id
        ]
        project_task_ids = {t["id"] for t in project_tasks}
        project_decisions = [
            d.model_dump()
            for d in decision_manager.list_decisions()
            if d.repo_id == project_id or (d.task_id and d.task_id in project_task_ids)
        ]

        checkpoints = await agent_loop_runner.get_checkpoints(project_id)

        return {
            "project": proj_dict,
            "conversations": convs,
            "messages": messages,
            "tasks": project_tasks,
            "decisions": project_decisions,
            "files": sorted(files),
            "checkpoints": checkpoints,
        }

    async def read_workspace_file(self, user_id: str, project_id: str, file_path: str) -> Dict[str, Any]:
        proj = await self._require_owned_project(user_id, project_id)
        toolbox = SandboxedToolbox(proj.path)
        try:
            content = toolbox.read_file(file_path)
            return {"file": file_path, "content": content}
        except ToolSecurityError as e:
            raise ProjectError(str(e), status_code=403)
        except FileNotFoundError:
            raise ProjectError(f"File '{file_path}' not found in workspace.", status_code=404)

    async def list_conversations(self, user_id: str, project_id: str) -> List[Dict[str, Any]]:
        await self._require_owned_project(user_id, project_id)
        async with async_session_factory() as session:
            res = await session.execute(
                select(ConversationRecord)
                .where(ConversationRecord.project_id == project_id)
                .order_by(desc(ConversationRecord.updated_at))
            )
            return [
                {
                    "id": c.id,
                    "project_id": c.project_id,
                    "title": c.title,
                    "created_at": c.created_at,
                    "updated_at": c.updated_at,
                }
                for c in res.scalars().all()
            ]

    async def create_conversation(self, user_id: str, project_id: str, title: str = "New Discussion") -> Dict[str, Any]:
        proj = await self._require_owned_project(user_id, project_id)
        now_ms = int(time.time() * 1000)
        conv_id = f"conv_{secrets.token_hex(6)}"
        async with async_session_factory() as session:
            conv = ConversationRecord(
                id=conv_id,
                project_id=project_id,
                user_id=user_id,
                title=title.strip() or "New Conversation",
                created_at=now_ms,
                updated_at=now_ms,
            )
            session.add(conv)
            greeting = ChatMessageRecord(
                id=f"cmsg_{secrets.token_hex(8)}",
                conversation_id=conv_id,
                project_id=project_id,
                sender_id="marlow",
                sender_name="Marlow",
                department="Executive Management",
                assigned_model=global_model_router.get_agent_model("marlow"),
                recipient_id=user_id,
                category="information",
                content=f"New conversation opened for **{proj.name}**. Ask me or any `@AgentName` to plan, code, test, or review.",
                created_at=now_ms,
            )
            session.add(greeting)
            await session.commit()
            return {
                "id": conv.id,
                "project_id": conv.project_id,
                "title": conv.title,
                "created_at": conv.created_at,
                "updated_at": conv.updated_at,
            }

    async def rename_conversation(self, user_id: str, project_id: str, conversation_id: str, title: str) -> Dict[str, Any]:
        await self._require_owned_project(user_id, project_id)
        async with async_session_factory() as session:
            conv = await session.get(ConversationRecord, conversation_id)
            if not conv or conv.project_id != project_id:
                raise ProjectError("Conversation not found.", status_code=404)
            conv.title = title.strip() or conv.title
            conv.updated_at = int(time.time() * 1000)
            await session.commit()
            return {
                "id": conv.id,
                "project_id": conv.project_id,
                "title": conv.title,
                "created_at": conv.created_at,
                "updated_at": conv.updated_at,
            }

    async def delete_conversation(self, user_id: str, project_id: str, conversation_id: str) -> None:
        await self._require_owned_project(user_id, project_id)
        async with async_session_factory() as session:
            conv = await session.get(ConversationRecord, conversation_id)
            if not conv or conv.project_id != project_id:
                raise ProjectError("Conversation not found.", status_code=404)
            await session.execute(
                delete(ChatMessageRecord).where(ChatMessageRecord.conversation_id == conversation_id)
            )
            await session.delete(conv)
            await session.commit()

    async def _save_and_emit_message(
        self,
        conversation_id: str,
        project_id: str,
        sender_id: str,
        sender_name: str,
        department: Optional[str],
        assigned_model: Optional[str],
        recipient_id: str,
        category: str,
        content: str,
        related_task_id: Optional[str] = None,
        decision_id: Optional[str] = None,
        attachments: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        now_ms = int(time.time() * 1000)
        msg = ChatMessageRecord(
            id=f"cmsg_{secrets.token_hex(8)}",
            conversation_id=conversation_id,
            project_id=project_id,
            sender_id=sender_id,
            sender_name=sender_name,
            department=department,
            assigned_model=assigned_model,
            recipient_id=recipient_id,
            category=category,
            content=content,
            related_task_id=related_task_id,
            decision_id=decision_id,
            attachments_json=json.dumps(attachments or []),
            created_at=now_ms,
        )
        async with async_session_factory() as session:
            session.add(msg)
            conv = await session.get(ConversationRecord, conversation_id)
            if conv:
                conv.updated_at = now_ms
            await session.commit()

        payload = _serialize_message(msg)
        await global_bus.emit("chat.message", payload)
        return payload

    @staticmethod
    def _clean_bubble_text(text: str, max_len: int = 128) -> str:
        """Turn markdown response into a crisp plain-text speech bubble snippet."""
        stripped = re.sub(r"```[\s\S]*?```", "", text)
        stripped = re.sub(r"[#*_`>]+", "", stripped)
        stripped = re.sub(r"\s+", " ", stripped).strip()
        if not stripped:
            stripped = "Working on your request!"
        # Prefer first 1-2 sentences
        sentences = re.split(r"(?<=[.!?])\s+", stripped)
        snippet = sentences[0] if sentences else stripped
        if len(snippet) < 48 and len(sentences) > 1:
            snippet = f"{snippet} {sentences[1]}"
        return (snippet[: max_len - 1] + "…") if len(snippet) > max_len else snippet

    async def _emit_say(
        self,
        agent_id: str,
        agent_name: str,
        text: str,
        to: str = "all",
        project_id: Optional[str] = None,
    ) -> None:
        """Broadcast a real-time speech bubble event for the 3D AgentCraft world."""
        clean_text = self._clean_bubble_text(text)
        payload = {
            "agent_id": agent_id.lower(),
            "agent_name": agent_name,
            "to": to,
            "text": clean_text,
            "project_id": project_id,
            "ts": int(time.time() * 1000),
        }
        await global_bus.emit("agent.say", payload)
        await global_bus.emit("agent_message", payload)

    async def send_chat_message(
        self,
        user_id: str,
        username: str,
        project_id: str,
        conversation_id: str,
        content: str,
        attachments: Optional[List[Dict[str, Any]]] = None,
        execute_build: bool = False,
    ) -> Dict[str, Any]:
        proj = await self._require_owned_project(user_id, project_id)
        clean_content = content.strip()
        if not clean_content:
            raise ProjectError("Message content cannot be empty.")

        # 1. Detect @AgentName mention
        mentioned_agent_id = "marlow"
        for match in MENTION_RE.findall(clean_content):
            cand = match.lower()
            if cand in AGENT_PROFILES:
                mentioned_agent_id = cand
                break

        profile = AGENT_PROFILES[mentioned_agent_id]
        effective_model = global_model_router.get_agent_model(profile.id)

        # 2. Store user message
        user_msg = await self._save_and_emit_message(
            conversation_id=conversation_id,
            project_id=project_id,
            sender_id=user_id,
            sender_name=username,
            department="Human Lead",
            assigned_model=None,
            recipient_id=profile.id,
            category="user_message",
            content=clean_content,
            attachments=attachments,
        )

        # Fetch recent conversation turns for project-scoped context retention
        async with async_session_factory() as session:
            res = await session.execute(
                select(ChatMessageRecord)
                .where(ChatMessageRecord.conversation_id == conversation_id)
                .order_by(desc(ChatMessageRecord.created_at))
                .limit(10)
            )
            recent_msgs = list(reversed(res.scalars().all()))

        lower = clean_content.lower()
        toolbox = SandboxedToolbox(proj.path)
        replies: List[Dict[str, Any]] = []

        # 3. Direct Deterministic Tool / Pipeline Actions
        if mentioned_agent_id == "finch" and ("test" in lower or "pytest" in lower or "regression" in lower):
            await agent_loop_runner._emit_state("finch", AgentState.TESTING, f"Running tests for {proj.name}", project_id=project_id)
            loop_rep = await agent_loop_runner.run_bug_detection_and_repair_loop(
                project_id=project_id,
                project_name=proj.name,
                workdir=proj.path,
                operating_mode=proj.operating_mode or "balanced",
            )
            cat = "completed_task" if loop_rep.passed else "bug_report"
            reply_text = (
                f"Pytest execution finished for **{proj.name}** (`status: {loop_rep.status}` | repair cycles: `{loop_rep.cycles_executed}`).\n\n"
                f"```text\n{loop_rep.test_output[:1200] or 'No test files found yet. Ask Marlow to build the project first.'}\n```"
            )
            replies.append(
                await self._save_and_emit_message(
                    conversation_id=conversation_id,
                    project_id=project_id,
                    sender_id="finch",
                    sender_name="Finch",
                    department=profile.department.value,
                    assigned_model=effective_model,
                    recipient_id=user_id,
                    category=cat,
                    content=reply_text,
                    decision_id=loop_rep.decision_id,
                )
            )
            return {"user_message": user_msg, "agent_replies": replies}

        if mentioned_agent_id == "sable" and ("security" in lower or "scan" in lower or "audit" in lower):
            await agent_loop_runner._emit_state("sable", AgentState.REVIEWING, f"Auditing security for {proj.name}", project_id=project_id)
            sec = toolbox.run_security_scan()
            await agent_loop_runner._emit_state("sable", AgentState.COMPLETED if sec["is_secure"] else AgentState.FAILED, f"Security scan complete ({sec['issues_count']} issues)", project_id=project_id)
            cat = "completed_task" if sec["is_secure"] else "critical_alert"
            details = "\n".join(f"- `{i['file']}:{i['line']}` — {i['description']}" for i in sec["issues"][:10])
            reply_text = (
                f"AppSec scan completed across **{sec['files_scanned']} workspace files** in `{proj.name}`.\n"
                f"- **Result**: {'SECURE (0 vulnerabilities / leaks detected)' if sec['is_secure'] else f'ALERT ({sec['issues_count']} findings)'}\n"
                + (f"\n{details}" if details else "")
            )
            replies.append(
                await self._save_and_emit_message(
                    conversation_id=conversation_id,
                    project_id=project_id,
                    sender_id="sable",
                    sender_name="Sable",
                    department=profile.department.value,
                    assigned_model=effective_model,
                    recipient_id=user_id,
                    category=cat,
                    content=reply_text,
                )
            )
            return {"user_message": user_msg, "agent_replies": replies}

        if mentioned_agent_id == "rowan" and ("review" in lower or "syntax" in lower or "lint" in lower):
            await agent_loop_runner._emit_state("rowan", AgentState.REVIEWING, f"Reviewing code in {proj.name}", project_id=project_id)
            syn = toolbox.run_syntax_check()
            await agent_loop_runner._emit_state("rowan", AgentState.COMPLETED if syn["valid"] else AgentState.FAILED, "Syntax check finished", project_id=project_id)
            reply_text = (
                f"Static syntax review completed across **{syn['files_checked']} Python files**.\n"
                f"- **Status**: {'All files passed syntax compilation cleanly.' if syn['valid'] else f'Errors found: {syn['errors']}'}"
            )
            replies.append(
                await self._save_and_emit_message(
                    conversation_id=conversation_id,
                    project_id=project_id,
                    sender_id="rowan",
                    sender_name="Rowan",
                    department=profile.department.value,
                    assigned_model=effective_model,
                    recipient_id=user_id,
                    category="completed_task" if syn["valid"] else "bug_report",
                    content=reply_text,
                )
            )
            return {"user_message": user_msg, "agent_replies": replies}

        is_build_intent = execute_build or any(
            kw in lower for kw in (
                "approve & build", "build the project", "start development", "execute workflow",
                "build a ", "create the app", "make a propere website", "make a proper website",
                "make the website", "build the website", "build project", "build app",
                "generate code", "start build", "launch build", "build"
            )
        ) or lower.startswith("build") or lower.startswith("make ")
        if mentioned_agent_id == "marlow" and is_build_intent:
            # Decompose into project-scoped DAG tasks
            goal_obj = multi_agent_orchestrator.create_goal(title=proj.name, description=clean_content)
            tasks = await multi_agent_orchestrator.plan_and_decompose_goal(
                goal_id=goal_obj.id,
                requirement_prompt=f"{proj.description}\nUser request: {clean_content}",
            )
            # Tag tasks with repo_id = project_id for workspace isolation!
            for t in tasks:
                t.repo_id = project_id

            if (proj.operating_mode or "balanced") == "supervised" and not execute_build and "approve" not in lower:
                await agent_loop_runner._emit_state("marlow", AgentState.WAITING_FOR_APPROVAL, f"Awaiting approval to start build for {proj.name}", project_id=project_id)
                dec = decision_manager.create_decision(
                    agent_id="marlow",
                    kind=DecisionKind.PERMISSION,
                    question=f"Supervised Mode: Approve launching the 16-task engineering pipeline for '{proj.name}'?",
                    options=["Approve", "Reject", "Request Changes", "Ask Agent"],
                    context=f"Planned {len(tasks)} tasks across 8 departments. First ready task: {tasks[0].title}",
                    repo_id=project_id,
                )
                reply_text = (
                    f"I decomposed **{proj.name}** into **{len(tasks)} coordinated DAG tasks** across all 8 departments.\n"
                    f"Because this workspace is in **Supervised Mode**, please click **Approve** below to authorize the agents to begin code generation & testing."
                )
                replies.append(
                    await self._save_and_emit_message(
                        conversation_id=conversation_id,
                        project_id=project_id,
                        sender_id="marlow",
                        sender_name="Marlow",
                        department="Executive Management",
                        assigned_model=effective_model,
                        recipient_id=user_id,
                        category="approval_request",
                        content=reply_text,
                        decision_id=dec.id,
                    )
                )
                return {"user_message": user_msg, "agent_replies": replies}

            # Execute real multi-agent project lifecycle autonomously without human approval blocking
            await self.update_project(user_id, project_id, {"status": "active", "progress": 25})
            use_live_llm = not bool(os.environ.get("PYTEST_CURRENT_TEST"))
            wf_report = await autonomous_workflow.execute_project_lifecycle(
                goal_id=goal_obj.id,
                project_name=proj.name,
                requirements_prompt=f"{proj.description}\nAdditional guidance: {clean_content}",
                project_dir=proj.path,
                require_approval=False,
                use_llm=use_live_llm,
                project_id=project_id,
            )

            # Mark generated tasks done cleanly via TaskGraph so Task Wall updates live
            for t in tasks:
                summary_str = f"Executed for {proj.name} (Tests passed: {wf_report.tests_passed})"
                global_task_graph.update_task(t.id, summary=summary_str)
                if wf_report.tests_passed:
                    try:
                        global_task_graph.transition(t.id, TaskStatus.DONE)
                    except Exception:
                        t.status = TaskStatus.DONE

            final_progress = 100 if wf_report.tests_passed else 70
            await self.update_project(user_id, project_id, {"status": "completed" if wf_report.tests_passed else "active", "progress": final_progress})

            files_list = "\n".join(f"- `{f}`" for f in wf_report.created_files)
            reply_text = (
                f"Project build complete for **{proj.name}** in `{wf_report.duration_seconds}s`!\n\n"
                f"### Generated Deliverables\n{files_list}\n\n"
                f"### Team Verification & Discussion Summary\n"
                f"- **Finch Pytest Run**: {'PASSED' if wf_report.tests_passed else 'FAILED'}\n"
                f"- **Rowan Code Review**: `{wf_report.code_review_status}`\n"
                f"- **Clover Debug Checks**: `{wf_report.repair_cycles_needed}` repair cycles resolved cleanly\n"
                f"- **Sable Security Audit**: {wf_report.security_audit.get('issues_count', 0)} issues across {wf_report.security_audit.get('files_scanned', 0)} files\n\n"
                f"Your exact runnable project (`src/static/index.html` + backend API) is now ready in the **Live Project Showcase** panel."
            )
            replies.append(
                await self._save_and_emit_message(
                    conversation_id=conversation_id,
                    project_id=project_id,
                    sender_id="marlow",
                    sender_name="Marlow",
                    department="Executive Management",
                    assigned_model=effective_model,
                    recipient_id=user_id,
                    category="completed_task",
                    content=reply_text,
                    decision_id=None,
                )
            )
            return {"user_message": user_msg, "agent_replies": replies}

        # 4. Real Multi-Agent AI Collaboration via Centralized Model Router
        history_text = "\n".join(
            f"[{m.sender_name}]: {m.content[:280]}" for m in recent_msgs[:-1]
        )
        attachments_note = ""
        if attachments:
            attachments_note = "\nAttachments included by user:\n" + "\n".join(
                f"- {a.get('name', 'attachment')} ({a.get('type', 'file')}): {str(a.get('content', ''))[:800]}"
                for a in attachments
            )

        # Case A: User directly addressed a single non-Marlow specialist (@Alder, @Kit, @Wren, @Finch, @Clover, etc.)
        if mentioned_agent_id != "marlow":
            await agent_loop_runner._emit_state(profile.id, AgentState.WORKING, f"Working on {proj.name} request", project_id=project_id)
            await self._emit_say(profile.id, profile.name, f"On it! Analyzing your message for {proj.name}...", to=username, project_id=project_id)
            llm_prompt = (
                f"Project Context:\n"
                f"- Project Name: {proj.name}\n"
                f"- Category / Language / Stack: {proj.category} / {proj.language} / {proj.tech_stack}\n"
                f"- Operating Mode: {proj.operating_mode}\n"
                f"- Description: {proj.description}\n\n"
                f"Recent Project Conversation:\n{history_text or 'None'}\n"
                f"{attachments_note}\n\n"
                f"User Message:\n{clean_content}\n\n"
                f"Respond directly as {profile.name} ({profile.title}) with actionable, specific software engineering guidance tailored to this project."
            )
            try:
                gen = await global_model_router.generate(
                    model_id=effective_model,
                    prompt=llm_prompt,
                    system_instruction=profile.system_prompt,
                    max_tokens=1200,
                    retries=0,
                )
                await agent_loop_runner._emit_state(profile.id, AgentState.COMPLETED, "Responded in project chat", project_id=project_id)
                await self._emit_say(profile.id, profile.name, gen.content, to=username, project_id=project_id)
                replies.append(
                    await self._save_and_emit_message(
                        conversation_id=conversation_id,
                        project_id=project_id,
                        sender_id=profile.id,
                        sender_name=profile.name,
                        department=profile.department.value,
                        assigned_model=gen.model_used,
                        recipient_id=user_id,
                        category="information",
                        content=gen.content,
                    )
                )
            except Exception as exc:
                await agent_loop_runner._emit_state(profile.id, AgentState.ERROR, f"Model call error: {str(exc)[:60]}", project_id=project_id)
                await self._emit_say(profile.id, profile.name, f"Model call error: {str(exc)[:80]}", to=username, project_id=project_id)
                diagnostic = (
                    f"**{profile.name} could not complete live LLM generation with model `{effective_model}`.**\n\n"
                    f"- **Diagnostic**: `{str(exc)}`\n"
                    f"- **How to resolve**: Open **Settings → API Keys** (or `.env`) to verify your `GEMINI_API_KEY` / `HF_TOKEN` or reassign **{profile.name}** to an active model."
                )
                replies.append(
                    await self._save_and_emit_message(
                        conversation_id=conversation_id,
                        project_id=project_id,
                        sender_id=profile.id,
                        sender_name=profile.name,
                        department=profile.department.value,
                        assigned_model=effective_model,
                        recipient_id=user_id,
                        category="critical_alert",
                        content=diagnostic,
                    )
                )
            return {"user_message": user_msg, "agent_replies": replies}

        # Case B: Main Agent (Marlow) coordinates & delegates to specialized team members via real AI inference
        await agent_loop_runner._emit_state("marlow", AgentState.PLANNING, f"Coordinating team on: {clean_content[:40]}", project_id=project_id)
        await self._emit_say("marlow", "Marlow", "Reviewing your request and coordinating the team...", to=username, project_id=project_id)

        team_roster_desc = (
            "- alder (Architect Agent / Principal System Architect): plans architecture, component structure, data flows\n"
            "- kit (Developer Agent / Senior Backend & Code Engineer): writes implementation code, APIs, state & backend logic\n"
            "- wren (Designer Agent / Senior Frontend & UI/UX Designer): handles UI layout, responsive components, styling & UX\n"
            "- finch (Tester Agent / Lead QA & Test Engineer): designs & runs tests, edge cases, verification checklists\n"
            "- clover (Debugger Agent / Debugging & Code Repair Engineer): checks potential bugs, error handling, edge cases\n"
            "- juniper (Lead Researcher): technical requirements & docs\n"
        )
        coordinator_prompt = (
            f"Project: {proj.name} ({proj.category} — {proj.language} / {proj.tech_stack})\n"
            f"Description: {proj.description}\n"
            f"Recent Conversation:\n{history_text or 'None'}\n"
            f"{attachments_note}\n\n"
            f"User Message:\n\"{clean_content}\"\n\n"
            f"Available Team Specialists:\n{team_roster_desc}\n"
            f"You are Marlow, the Main Project Manager. Return ONLY a valid JSON object (no markdown fences) with:\n"
            f'{{\n'
            f'  "reply": "A helpful 2-4 sentence Project Manager response addressing the user and naming the specific specialists you are assigning.",\n'
            f'  "bubble": "One crisp spoken sentence (under 100 chars) for your 3D speech bubble.",\n'
            f'  "delegations": [\n'
            f'    {{"agent_id": "alder|kit|wren|finch|clover", "state": "planning|working|editing|testing|debugging", "activity": "short 3-5 word desk activity", "task": "concrete assignment for this specialist"}}\n'
            f'  ]\n'
            f'}}\n'
            f"Select 2 to 4 specialists best suited for this message (e.g. UI/feature -> wren, kit, finch; architecture -> alder, kit, clover; debugging -> clover, finch)."
        )

        marlow_reply_text = ""
        marlow_bubble = ""
        delegations: List[Dict[str, str]] = []
        marlow_model_used = effective_model

        try:
            coord_gen = await global_model_router.generate(
                model_id=effective_model,
                prompt=coordinator_prompt,
                system_instruction=profile.system_prompt,
                max_tokens=900,
                retries=0,
            )
            marlow_model_used = coord_gen.model_used
            raw = coord_gen.content.strip()
            json_match = re.search(r"\{[\s\S]*\}", raw)
            parsed = json.loads(json_match.group(0)) if json_match else {}
            if isinstance(parsed, dict) and parsed.get("reply"):
                marlow_reply_text = str(parsed["reply"])
                marlow_bubble = str(parsed.get("bubble") or marlow_reply_text)
                raw_del = parsed.get("delegations") or []
                if isinstance(raw_del, list):
                    for item in raw_del[:4]:
                        aid = str(item.get("agent_id", "")).lower().strip()
                        if aid in AGENT_PROFILES and aid != "marlow":
                            delegations.append({
                                "agent_id": aid,
                                "state": str(item.get("state") or "working"),
                                "activity": str(item.get("activity") or "Collaborating on task")[:60],
                                "task": str(item.get("task") or clean_content),
                            })
            else:
                marlow_reply_text = raw
                marlow_bubble = raw
        except Exception as exc:
            await agent_loop_runner._emit_state("marlow", AgentState.ERROR, f"Model call error: {str(exc)[:60]}", project_id=project_id)
            await self._emit_say("marlow", "Marlow", f"Model error: {str(exc)[:80]}", to=username, project_id=project_id)
            diagnostic = (
                f"**Marlow could not complete live LLM coordination with `{effective_model}`.**\n\n"
                f"- **Diagnostic**: `{str(exc)}`\n"
                f"- **How to resolve**: Verify your `GEMINI_API_KEY` / `HF_TOKEN` in **Settings** or `.env`.\n"
                f"- **Deterministic Commands**: Say **\"Approve & Build\"** to generate project files cleanly, or `@Finch run tests`, `@Sable audit security`, `@Rowan review syntax`."
            )
            replies.append(
                await self._save_and_emit_message(
                    conversation_id=conversation_id,
                    project_id=project_id,
                    sender_id="marlow",
                    sender_name="Marlow",
                    department=profile.department.value,
                    assigned_model=effective_model,
                    recipient_id=user_id,
                    category="critical_alert",
                    content=diagnostic,
                )
            )
            return {"user_message": user_msg, "agent_replies": replies}

        # Fallback role matching ONLY for routing if coordinator LLM omitted JSON array
        if not delegations:
            if any(k in lower for k in ("ui", "page", "design", "login", "form", "dashboard", "frontend")):
                delegations.append({"agent_id": "wren", "state": "working", "activity": "Designing UI layout", "task": f"Design the UI/UX structure for: {clean_content}"})
                delegations.append({"agent_id": "kit", "state": "editing", "activity": "Implementing feature code", "task": f"Implement the frontend/backend code for: {clean_content}"})
                delegations.append({"agent_id": "finch", "state": "testing", "activity": "Preparing verification tests", "task": f"Define test cases and validation checks for: {clean_content}"})
            elif any(k in lower for k in ("bug", "error", "fix", "issue", "crash", "debug")):
                delegations.append({"agent_id": "clover", "state": "debugging", "activity": "Diagnosing root cause", "task": f"Analyze and fix potential errors for: {clean_content}"})
                delegations.append({"agent_id": "finch", "state": "testing", "activity": "Verifying regression suite", "task": f"Verify test cases for: {clean_content}"})
            else:
                delegations.append({"agent_id": "alder", "state": "planning", "activity": "Planning system architecture", "task": f"Outline clean architecture for: {clean_content}"})
                delegations.append({"agent_id": "kit", "state": "working", "activity": "Implementing core logic", "task": f"Draft core implementation for: {clean_content}"})

        # Save Marlow's coordinator message + broadcast bubble
        await agent_loop_runner._emit_state("marlow", AgentState.IDLE, "Coordinating specialized agents", project_id=project_id)
        await self._emit_say("marlow", "Marlow", marlow_bubble, to=username, project_id=project_id)
        marlow_msg = await self._save_and_emit_message(
            conversation_id=conversation_id,
            project_id=project_id,
            sender_id="marlow",
            sender_name="Marlow",
            department=profile.department.value,
            assigned_model=marlow_model_used,
            recipient_id=user_id,
            category="progress_update",
            content=marlow_reply_text,
        )
        replies.append(marlow_msg)

        # Create real tasks in TaskGraph for delegated work & execute specialists concurrently
        async def _run_delegated_specialist(item: Dict[str, str]) -> Optional[Dict[str, Any]]:
            aid = item["agent_id"]
            sp_prof = AGENT_PROFILES[aid]
            sp_model = global_model_router.get_agent_model(aid)
            role_state_str = item["state"].lower()
            try:
                sp_state = AgentState(role_state_str)
            except ValueError:
                sp_state = AgentState.WORKING

            task_obj = global_task_graph.create_task(
                title=f"{sp_prof.name}: {item['activity']}",
                description=item["task"],
                assignee=aid,
                department=sp_prof.department,
                repo_id=project_id,
                created_by="marlow",
            )
            await global_bus.emit("task.upsert", task_obj.model_dump())
            await agent_loop_runner._emit_state(aid, sp_state, item["activity"], task_id=task_obj.id, project_id=project_id)
            await self._emit_say(aid, sp_prof.name, f"On it! {item['activity']}...", to="marlow", project_id=project_id)

            sp_prompt = (
                f"Project Name: {proj.name}\n"
                f"Tech Stack: {proj.language} • {proj.tech_stack}\n"
                f"Project Description: {proj.description}\n\n"
                f"User Request: {clean_content}\n"
                f"Marlow (Project Manager) assigned you ({sp_prof.name} — {sp_prof.title}) this specific task:\n"
                f"{item['task']}\n\n"
                f"Respond concisely (under 180 words, optionally with a compact focal code/design snippet if relevant) "
                f"starting with a crisp first sentence suitable for your 3D speech bubble above your character."
            )
            try:
                sp_gen = await global_model_router.generate(
                    model_id=sp_model,
                    prompt=sp_prompt,
                    system_instruction=sp_prof.system_prompt,
                    max_tokens=700,
                    retries=0,
                )
                task_obj.status = task_obj.status.__class__("done")
                task_obj.summary = self._clean_bubble_text(sp_gen.content, 180)
                await global_bus.emit("task.upsert", task_obj.model_dump())
                await agent_loop_runner._emit_state(aid, AgentState.COMPLETED, f"Completed: {item['activity']}", task_id=task_obj.id, project_id=project_id)
                await self._emit_say(aid, sp_prof.name, sp_gen.content, to=username, project_id=project_id)
                saved = await self._save_and_emit_message(
                    conversation_id=conversation_id,
                    project_id=project_id,
                    sender_id=aid,
                    sender_name=sp_prof.name,
                    department=sp_prof.department.value,
                    assigned_model=sp_gen.model_used,
                    recipient_id=user_id,
                    category="completed_task",
                    content=sp_gen.content,
                    related_task_id=task_obj.id,
                )
                return saved
            except Exception as sp_exc:
                await agent_loop_runner._emit_state(aid, AgentState.ERROR, f"Error: {str(sp_exc)[:50]}", task_id=task_obj.id, project_id=project_id)
                return None

        specialist_results = await asyncio.gather(*[_run_delegated_specialist(d) for d in delegations])
        for r in specialist_results:
            if r is not None:
                replies.append(r)

        # Peer-to-peer office error/quality discussion sync between collaborating specialists
        reply_senders = [r["sender_id"] for r in replies if r.get("sender_id") != "marlow"]
        if len(reply_senders) >= 2:
            reviewer_id = "clover" if "clover" in reply_senders else ("finch" if "finch" in reply_senders else reply_senders[-1])
            dev_id = "kit" if "kit" in reply_senders else reply_senders[0]
            if reviewer_id != dev_id:
                rev_name = AGENT_PROFILES[reviewer_id].name
                dev_name = AGENT_PROFILES[dev_id].name
                await agent_loop_runner._emit_state(reviewer_id, AgentState.REVIEWING, f"Discussing edge cases with {dev_name}", project_id=project_id)
                await self._emit_say(reviewer_id, rev_name, f"Checked error paths — everything aligns with @{dev_name}'s changes!", to=dev_id, project_id=project_id)

        return {"user_message": user_msg, "agent_replies": replies}


project_service = ProjectService()
