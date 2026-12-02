"""End-to-end tests for Auth Recovery, User-Isolated Projects, Chat Mentions, Checkpoints & Bug-Repair Loops."""

import uuid
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from marlow.ai.agent_loop import LoopReviewResult, agent_loop_runner
from marlow.ai.tools import SandboxedToolbox
from marlow.server.app import app


@pytest.fixture
def client():
    return TestClient(app)


def _create_user_and_token(client: TestClient, suffix: str):
    res = client.post(
        "/api/auth/register",
        json={
            "username": f"user_{suffix}",
            "email": f"user_{suffix}@example.com",
            "password": "Password123!",
            "full_name": f"Dev {suffix}",
            "github_link": "https://github.com/octocat",
        },
    )
    assert res.status_code == 200
    data = res.json()
    return data["user"], data["token"]


def test_password_recovery_and_profile_update(client: TestClient):
    suffix = uuid.uuid4().hex[:6]
    user, token = _create_user_and_token(client, suffix)

    # Forgot password issues recovery token
    forgot = client.post("/api/auth/forgot-password", json={"email": user["email"]})
    assert forgot.status_code == 200
    rec_token = forgot.json()["recovery_token"]

    # Wrong token fails
    bad_reset = client.post(
        "/api/auth/reset-password",
        json={"email": user["email"], "recovery_token": "wrong_code", "new_password": "NewPassword99!"},
    )
    assert bad_reset.status_code == 400

    # Valid reset succeeds
    ok_reset = client.post(
        "/api/auth/reset-password",
        json={"email": user["email"], "recovery_token": rec_token, "new_password": "NewPassword99!"},
    )
    assert ok_reset.status_code == 200

    # Login with new password works
    login_res = client.post(
        "/api/auth/login",
        json={"identifier": user["email"], "password": "NewPassword99!", "remember_me": True},
    )
    assert login_res.status_code == 200

    # Update profile
    prof = client.patch(
        "/api/auth/profile",
        headers={"Authorization": f"Bearer {token}"},
        json={"full_name": "Updated Architect", "role": "Principal Lead"},
    )
    assert prof.status_code == 200
    assert prof.json()["user"]["full_name"] == "Updated Architect"


def test_isolated_projects_conversations_and_deterministic_agent_chat(client: TestClient):
    user_a, token_a = _create_user_and_token(client, uuid.uuid4().hex[:6])
    user_b, token_b = _create_user_and_token(client, uuid.uuid4().hex[:6])

    # Create project for User A
    create_res = client.post(
        "/api/projects",
        headers={"Authorization": f"Bearer {token_a}"},
        json={
            "name": "Student Management System",
            "description": "Build a complete student registration and attendance management platform.",
            "category": "Web Application",
            "language": "Python",
            "tech_stack": "FastAPI, React, PostgreSQL",
            "operating_mode": "supervised",
        },
    )
    assert create_res.status_code == 200
    proj_id = create_res.json()["project"]["id"]
    conv_id = create_res.json()["default_conversation_id"]

    # User A sees project; User B MUST NOT see or access it (data isolation!)
    list_a = client.get("/api/projects", headers={"Authorization": f"Bearer {token_a}"}).json()
    list_b = client.get("/api/projects", headers={"Authorization": f"Bearer {token_b}"}).json()
    assert any(p["id"] == proj_id for p in list_a)
    assert all(p["id"] != proj_id for p in list_b)

    forbidden_res = client.get(f"/api/projects/{proj_id}", headers={"Authorization": f"Bearer {token_b}"})
    assert forbidden_res.status_code == 403

    # Workspace contains initial Marlow kickoff greeting
    ws = client.get(f"/api/projects/{proj_id}", headers={"Authorization": f"Bearer {token_a}"}).json()
    assert ws["project"]["name"] == "Student Management System"
    assert len(ws["messages"]) >= 1
    assert "Marlow" in ws["messages"][0]["sender_name"]

    # Create & rename & delete extra conversation
    c2 = client.post(
        f"/api/projects/{proj_id}/conversations",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"title": "Security Discussion"},
    ).json()
    ren = client.patch(
        f"/api/projects/{proj_id}/conversations/{c2['id']}",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"title": "Renamed Discussion"},
    )
    assert ren.status_code == 200 and ren.json()["title"] == "Renamed Discussion"
    del_res = client.delete(
        f"/api/projects/{proj_id}/conversations/{c2['id']}",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert del_res.status_code == 200

    # Supervised build request triggers approval decision rather than executing immediately
    plan_res = client.post(
        f"/api/projects/{proj_id}/chat",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"conversation_id": conv_id, "content": "Build a student management app now"},
    )
    assert plan_res.status_code == 200
    replies = plan_res.json()["agent_replies"]
    assert replies[0]["category"] == "approval_request"
    assert replies[0]["decision_id"] is not None

    # Approve & build executes real files + tests inside isolated workspace
    build_res = client.post(
        f"/api/projects/{proj_id}/chat",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"conversation_id": conv_id, "content": "Approve & Build", "execute_build": True},
    )
    assert build_res.status_code == 200
    assert "Pytest Run**: PASSED" in build_res.json()["agent_replies"][0]["content"]

    # Read generated source file safely
    file_res = client.get(
        f"/api/projects/{proj_id}/files?path=src/app.py",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert file_res.status_code == 200
    assert "FastAPI" in file_res.json()["content"]

    # Direct @Sable & @Rowan mention commands execute real checks
    sable_res = client.post(
        f"/api/projects/{proj_id}/chat",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"conversation_id": conv_id, "content": "@Sable audit security now"},
    )
    assert sable_res.status_code == 200
    assert sable_res.json()["agent_replies"][0]["sender_id"] == "sable"
    assert "SECURE" in sable_res.json()["agent_replies"][0]["content"]

    rowan_res = client.post(
        f"/api/projects/{proj_id}/chat",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"conversation_id": conv_id, "content": "@Rowan review syntax"},
    )
    assert rowan_res.status_code == 200
    assert rowan_res.json()["agent_replies"][0]["sender_id"] == "rowan"

    # Disconnecting GitHub blocks new project creation (compulsory GitHub enforcement)
    client.post("/api/auth/github/unlink", headers={"Authorization": f"Bearer {token_a}"})
    blocked_proj = client.post(
        "/api/projects",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"name": "Blocked Project", "description": "Should require GitHub link"},
    )
    assert blocked_proj.status_code == 403


@pytest.mark.asyncio
async def test_bounded_agent_loop_and_bug_repair_cycle(tmp_path: Path):
    # 1. Test Bug Detection & Repair Loop with real failing pytest -> Clover repair -> Pass!
    work_dir = tmp_path / "repair_demo"
    work_dir.mkdir()
    toolbox = SandboxedToolbox(str(work_dir))

    toolbox.write_file(
        "tests/test_calc.py",
        "def add(a, b):\n    return a - b  # intentional bug\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    )

    async def clover_fix_hook(tb: SandboxedToolbox, cycle: int, failure_output: str) -> str:
        tb.write_file(
            "tests/test_calc.py",
            "def add(a, b):\n    return a + b  # repaired by Clover\n\ndef test_add():\n    assert add(2, 3) == 5\n",
        )
        return "Fixed subtraction typo to addition."

    rep = await agent_loop_runner.run_bug_detection_and_repair_loop(
        project_id="prj_test_repair",
        project_name="RepairDemo",
        workdir=str(work_dir),
        max_repair_cycles=2,
        repair_hook=clover_fix_hook,
    )
    assert rep.passed is True
    assert rep.cycles_executed == 1
    assert rep.decision_id is not None

    # 2. Test bounded iterative loop max_iterations escalation
    from marlow.ai.agents import agent_org

    kit = agent_org.get("kit")
    orig_exec = kit.execute_task

    async def always_mock_exec(task_id: str, instructions: str, context: str = ""):
        return {"agent_id": "kit", "task_id": task_id, "model_used": "test-model", "response": "attempt"}

    kit.execute_task = always_mock_exec  # type: ignore
    try:
        async def failing_evaluator(res):
            return LoopReviewResult(success=False, feedback="Keep trying")

        loop_res = await agent_loop_runner.execute_agent_task(
            agent_id="kit",
            task_id="t_max_iter",
            task_prompt="Test bounded iterations",
            project_id="prj_test_repair",
            max_iterations=2,
            evaluator=failing_evaluator,
        )
        assert loop_res["status"] == "needs_human_review"
        assert loop_res["iterations"] == 2
        ckpts = await agent_loop_runner.get_checkpoints("prj_test_repair")
        assert any(c["task_id"] == "t_max_iter" and c["iteration"] == 2 for c in ckpts)
    finally:
        kit.execute_task = orig_exec  # type: ignore


@pytest.mark.asyncio
async def test_agentcraft_delegation_and_speech_bubble_events(monkeypatch):
    """Verify Main Agent delegates work to specialized agents and emits agent.say events."""
    from marlow.ai.router import GenerationResult, global_model_router
    from marlow.core.bus import global_bus

    captured_says = []

    async def _collect_say(event):
        captured_says.append(event.get("payload", event))

    global_bus.subscribe("agent.say", _collect_say)

    async def fake_generate(model_id: str, prompt: str, system_instruction: str = None, **kwargs):
        if "Available Team Specialists" in prompt:
            content = (
                '{"reply": "Sure! Asking Wren (Designer) and Kit (Developer) to build the login page.", '
                '"bubble": "Coordinating Wren & Kit on the login page!", '
                '"delegations": ['
                '{"agent_id": "wren", "state": "working", "activity": "Designing login UI", "task": "Design the login page"}, '
                '{"agent_id": "kit", "state": "editing", "activity": "Coding login endpoint", "task": "Implement auth logic"}'
                ']}'
            )
        else:
            content = "Prepared the design & implementation for the login page cleanly."
        return GenerationResult(
            content=content,
            model_used="gemini-3-flash-preview",
            provider_used="google",
            was_fallback=False,
            prompt_tokens=20,
            completion_tokens=20,
        )

    monkeypatch.setattr(global_model_router, "generate", fake_generate)

    client = TestClient(app)
    _, token = _create_user_and_token(client, uuid.uuid4().hex[:6])

    create_res = client.post(
        "/api/projects",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "E-commerce Website",
            "description": "Modern store with auth, catalog, cart, and payments.",
            "operating_mode": "balanced",
        },
    )
    assert create_res.status_code == 200
    proj_id = create_res.json()["project"]["id"]
    conv_id = create_res.json()["default_conversation_id"]

    chat_res = client.post(
        f"/api/projects/{proj_id}/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"conversation_id": conv_id, "content": "Create a login page for my website"},
    )
    assert chat_res.status_code == 200
    replies = chat_res.json()["agent_replies"]
    senders = [r["sender_id"] for r in replies]
    assert "marlow" in senders
    assert "wren" in senders
    assert "kit" in senders

    said_agents = {e["agent_id"] for e in captured_says}
    assert {"marlow", "wren", "kit"}.issubset(said_agents)


@pytest.mark.asyncio
async def test_autonomous_zero_approval_build_peer_discussions_and_live_preview():
    """Default autonomous build needs zero approvals, emits peer discussions, and serves live preview HTML."""
    from marlow.core.bus import global_bus

    captured_says = []

    async def _collect_say(event):
        captured_says.append(event.get("payload", event))

    global_bus.subscribe("agent.say", _collect_say)

    client = TestClient(app)
    _, token = _create_user_and_token(client, uuid.uuid4().hex[:6])

    create_res = client.post(
        "/api/projects",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Inventory Tracker App",
            "description": "Real-time warehouse stock dashboard with alerts and search.",
        },
    )
    assert create_res.status_code == 200
    proj = create_res.json()["project"]
    assert proj["operating_mode"] == "autonomous"
    proj_id = proj["id"]
    conv_id = create_res.json()["default_conversation_id"]

    build_res = client.post(
        f"/api/projects/{proj_id}/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "conversation_id": conv_id,
            "content": "Build the Inventory Tracker App cleanly.",
            "execute_build": True,
        },
    )
    assert build_res.status_code == 200
    data = build_res.json()
    assert data["agent_replies"][0]["decision_id"] is None
    assert "Pytest Run**: PASSED" in data["agent_replies"][0]["content"]

    ws_res = client.get(f"/api/projects/{proj_id}", headers={"Authorization": f"Bearer {token}"})
    assert ws_res.status_code == 200
    ws = ws_res.json()
    assert ws["project"]["status"] == "completed"
    assert ws["project"]["progress"] == 100
    assert "src/static/index.html" in ws["files"]

    # Verify peer-to-peer discussion events (`to` populated for conference table discussion)
    peer_turns = [e for e in captured_says if e.get("project_id") == proj_id and e.get("to")]
    assert len(peer_turns) >= 2
    assert any(e["agent_id"] == "finch" and e["to"] == "clover" for e in peer_turns)

    # Verify live HTML preview endpoint with query token serves HTTP 200 text/html
    preview_res = client.get(f"/api/projects/{proj_id}/preview/src/static/index.html?token={token}")
    assert preview_res.status_code == 200
    assert "text/html" in preview_res.headers.get("content-type", "")
    assert "Inventory Tracker App" in preview_res.text


@pytest.mark.asyncio
async def test_agentcraft_office_18_agents_events_and_memory_library():
    """Verify all 18 agents have 9-area office anchors, emit Section 14 telemetry events, and serve Memory Library."""
    from marlow.core.bus import global_bus
    from marlow.game.agents_manager import OFFICE_AGENT_ANCHORS

    events_seen = set()

    async def _collect_all(event):
        etype = event.get("type")
        if etype:
            events_seen.add(etype)

    global_bus.subscribe("*", _collect_all)

    client = TestClient(app)
    _, token = _create_user_and_token(client, uuid.uuid4().hex[:6])

    # 1. All 18 agents exist and expose office coordinates, area, file, and recent activity fields
    agents_res = client.get("/api/agents")
    assert agents_res.status_code == 200
    agents_list = agents_res.json()
    assert len(agents_list) == 18
    for a in agents_list:
        assert a["id"] in OFFICE_AGENT_ANCHORS
        assert isinstance(a.get("office_pos"), list) and len(a["office_pos"]) == 3
        assert a.get("area") == OFFICE_AGENT_ANCHORS[a["id"]]["area"]

    # 2. Build project & check Section 14 WebSocket event types + Memory Library endpoint
    create_res = client.post(
        "/api/projects",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Office Telemetry App",
            "description": "Verify 18-agent office movement, monitor telemetry & memory library.",
        },
    )
    assert create_res.status_code == 200
    proj_id = create_res.json()["project"]["id"]
    conv_id = create_res.json()["default_conversation_id"]

    build_res = client.post(
        f"/api/projects/{proj_id}/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "conversation_id": conv_id,
            "content": "Build Office Telemetry App cleanly.",
            "execute_build": True,
        },
    )
    assert build_res.status_code == 200

    for expected_evt in (
        "agent_state_changed",
        "agent_position_changed",
        "agent_activity_updated",
        "agent_message",
        "task_created",
        "task_completed",
        "project_progress_updated",
    ):
        assert expected_evt in events_seen, f"Missing expected bus event: {expected_evt}"

    mem_res = client.get(f"/api/projects/{proj_id}/memory", headers={"Authorization": f"Bearer {token}"})
    assert mem_res.status_code == 200
    mem_data = mem_res.json()
    assert mem_data["project_name"] == "Office Telemetry App"
    assert "ARCHITECTURE.md" in mem_data["documents"]
    assert "REQUIREMENTS.md" in mem_data["documents"]


def test_delete_project_workspace_and_ownership_isolation():
    """Verify DELETE /api/projects/{project_id} enforces ownership, deletes DB rows, and cleans folder."""
    from pathlib import Path

    client = TestClient(app)
    _, owner_token = _create_user_and_token(client, f"own_{uuid.uuid4().hex[:5]}")
    _, other_token = _create_user_and_token(client, f"oth_{uuid.uuid4().hex[:5]}")

    create_res = client.post(
        "/api/projects",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "name": "Disposable Demo App",
            "description": "Project created to test safe owner-only project deletion.",
        },
    )
    assert create_res.status_code == 200
    proj = create_res.json()["project"]
    proj_id = proj["id"]
    proj_path = Path(proj["path"])
    assert proj_path.exists()

    # Non-owner cannot delete another user's project
    forbidden_res = client.delete(
        f"/api/projects/{proj_id}",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert forbidden_res.status_code == 403
    assert proj_path.exists()

    # Owner deletes project cleanly
    del_res = client.delete(
        f"/api/projects/{proj_id}",
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert del_res.status_code == 200
    assert del_res.json()["deleted_project_id"] == proj_id
    assert not proj_path.exists()

    # Gone from DB & list
    assert client.get(f"/api/projects/{proj_id}", headers={"Authorization": f"Bearer {owner_token}"}).status_code == 404
    listed_ids = [p["id"] for p in client.get("/api/projects", headers={"Authorization": f"Bearer {owner_token}"}).json()]
    assert proj_id not in listed_ids


@pytest.mark.asyncio
async def test_github_repos_list_and_import_workspace(monkeypatch):
    """Verify /api/auth/github/repos returns linked repos and /api/projects/import-github pulls code cleanly."""
    import asyncio
    from pathlib import Path

    client = TestClient(app)
    suffix = uuid.uuid4().hex[:6]
    res = client.post(
        "/api/auth/register",
        json={
            "username": f"ghdev_{suffix}",
            "email": f"ghdev_{suffix}@example.com",
            "password": "Password123!",
            "full_name": "GitHub Repo Tester",
            "github_link": "https://github.com/octocat/hello-world",
        },
    )
    assert res.status_code == 200
    token = res.json()["token"]

    # 1. Verify /api/auth/github/repos includes user's linked repo even offline
    repos_res = client.get("/api/auth/github/repos", headers={"Authorization": f"Bearer {token}"})
    assert repos_res.status_code == 200
    repos_data = repos_res.json()
    assert repos_data["username"] == "octocat"
    assert any(r["full_name"].lower() == "octocat/hello-world" for r in repos_data["repos"])

    # 2. Mock git clone subprocess offline to verify isolated pull + .git exclusion
    async def _fake_exec(*cmd, **kwargs):
        if len(cmd) >= 5 and cmd[0] == "git" and cmd[1] == "clone":
            dest = Path(cmd[-1])
            (dest / ".git").mkdir(parents=True, exist_ok=True)
            (dest / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
            (dest / "src").mkdir(parents=True, exist_ok=True)
            (dest / "src" / "main.py").write_text("print('pulled from github')\n", encoding="utf-8")
            (dest / "README.md").write_text("# Hello World\n", encoding="utf-8")

        class _Proc:
            returncode = 0

            async def communicate(self):
                return b"Cloned", b""

        return _Proc()

    monkeypatch.setattr(asyncio, "create_subprocess_exec", _fake_exec)

    import_res = client.post(
        "/api/projects/import-github",
        headers={"Authorization": f"Bearer {token}"},
        json={"repo_url": "https://github.com/octocat/hello-world"},
    )
    assert import_res.status_code == 200
    imp = import_res.json()
    assert imp["cloned"] is True
    assert imp["files_pulled"] >= 2
    proj_id = imp["project"]["id"]

    ws_res = client.get(f"/api/projects/{proj_id}", headers={"Authorization": f"Bearer {token}"})
    assert ws_res.status_code == 200
    files = ws_res.json()["files"]
    assert "src/main.py" in files
    assert "README.md" in files
    assert all(not f.startswith(".git/") and "/.git/" not in f for f in files)
