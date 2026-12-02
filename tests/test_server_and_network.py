"""Test Phase 8: FastAPI REST Endpoints, WebSocket Hub, and Network Synchronization."""

import pytest
from fastapi.testclient import TestClient

from marlow.core.decisions import decision_manager
from marlow.server.app import app
from marlow.server.protocol import DecisionKind


@pytest.fixture
def client():
    return TestClient(app)


def test_health_check(client):
    """Verify health endpoints."""
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_snapshot_endpoint(client):
    """Verify full state snapshot endpoint returns all 18 agents, 8 departments, and 15 interactive objects."""
    res = client.get("/api/snapshot")
    assert res.status_code == 200
    data = res.json()
    assert data["type"] == "snapshot"
    payload = data["payload"]

    assert len(payload["agents"]) == 18
    assert len(payload["departments"]) == 8
    assert len(payload["interactive_objects"]) >= 15
    assert "metrics" in payload


def test_agents_rest_endpoints(client):
    """Verify listing agents, single agent retrieval, pause/resume, and model reassignment."""
    # List all 18 agents
    res = client.get("/api/agents")
    assert res.status_code == 200
    agents = res.json()
    assert len(agents) == 18

    # Get single agent
    kit_res = client.get("/api/agents/kit")
    assert kit_res.status_code == 200
    kit_data = kit_res.json()
    assert kit_data["name"] == "Kit"
    assert "workstation_pos" in kit_data

    # Reassign Kit's model
    reassign_res = client.post("/api/agents/kit/model", json={"model": "qwen3-coder-30b"})
    assert reassign_res.status_code == 200
    assert reassign_res.json()["assigned_model"] == "qwen3-coder-30b"

    # Verify updated
    kit_res_updated = client.get("/api/agents/kit")
    assert kit_res_updated.json()["assigned_model"] == "qwen3-coder-30b"

    # Pause and Resume
    pause_res = client.post("/api/agents/kit/pause")
    assert pause_res.status_code == 200
    assert pause_res.json()["status"] == "paused"

    resume_res = client.post("/api/agents/kit/resume")
    assert resume_res.status_code == 200
    assert resume_res.json()["status"] == "resumed"


def test_departments_rest_endpoint(client):
    """Verify department listing."""
    res = client.get("/api/departments")
    assert res.status_code == 200
    depts = res.json()
    assert len(depts) == 8


def test_tasks_and_decisions_rest_endpoints(client):
    """Verify task creation and decision answering via REST."""
    # Create task
    task_res = client.post(
        "/api/tasks",
        json={
            "title": "Build Auth Middleware",
            "description": "JWT token verification",
            "assignee": "kit",
            "priority": 1,
        },
    )
    assert task_res.status_code == 200
    task_data = task_res.json()
    assert task_data["title"] == "Build Auth Middleware"
    task_id = task_data["id"]

    # Verify in list
    tasks_list = client.get("/api/tasks").json()
    assert any(t["id"] == task_id for t in tasks_list)

    # Create and answer decision
    dec = decision_manager.create_decision(
        agent_id="sable",
        kind=DecisionKind.PERMISSION,
        question="Allow CORS from all origins in development?",
        options=["Allow", "Deny"],
    )
    dec_id = dec.id

    answer_res = client.post(f"/api/decisions/{dec_id}/answer", json={"option": "Allow", "text": "Approved for dev mode"})
    assert answer_res.status_code == 200
    assert answer_res.json()["status"] == "answered"
    assert answer_res.json()["answer"]["option"] == "Allow"


def test_rooms_rest_endpoint(client):
    """Verify room registry REST response."""
    res = client.get("/api/rooms")
    assert res.status_code == 200
    rooms = res.json()
    assert len(rooms) == 20


def test_interactive_rest_endpoints(client):
    """Verify interactive objects REST endpoints."""
    # List all
    res = client.get("/api/interactive")
    assert res.status_code == 200
    objs = res.json()
    assert len(objs) >= 15

    # Get single object state
    tc_res = client.get("/api/interactive/testing_computer")
    assert tc_res.status_code == 200
    assert tc_res.json()["name"] == "Testing Computer"

    # Execute action
    action_res = client.post(
        "/api/interactive/testing_computer/action",
        json={"action_id": "run_all_tests", "params": {}},
    )
    assert action_res.status_code == 200
    assert action_res.json()["status"] == "success"


def test_websocket_connection_and_protocol(client):
    """Verify WebSocket handshake, snapshot reception, and interactive action handling."""
    with client.websocket_connect("/ws") as ws:
        # 1. First message upon connect is the initial snapshot
        initial_msg = ws.receive_json()
        assert initial_msg["type"] == "snapshot"
        assert len(initial_msg["payload"]["agents"]) == 18

        # 2. Handshake message
        ws.send_json({"type": "hello", "id": "req-1", "payload": {}})
        ack_msg = ws.receive_json()
        assert ack_msg["type"] == "hello.ack"
        assert ack_msg["id"] == "req-1"
        assert ack_msg["payload"]["active_agents"] == 18

        # 3. Snapshot request
        ws.send_json({"type": "snapshot.request", "id": "req-2"})
        snap_msg = ws.receive_json()
        assert snap_msg["type"] == "snapshot"
        assert snap_msg["id"] == "req-2"

        # 4. Interactive Action
        ws.send_json({
            "type": "interactive.action",
            "id": "req-3",
            "payload": {
                "object_id": "testing_computer",
                "action_id": "run_all_tests",
            },
        })
        # We may receive the real-time agent.state broadcast for Finch first, then interactive.result
        received_msgs = []
        for _ in range(3):
            msg = ws.receive_json()
            received_msgs.append(msg)
            if msg.get("type") == "interactive.result":
                break

        act_res = next((m for m in received_msgs if m.get("type") == "interactive.result"), None)
        assert act_res is not None, f"interactive.result not found in {received_msgs}"
        assert act_res["id"] == "req-3"
        assert act_res["payload"]["status"] == "success"
        assert act_res["payload"]["agent"] == "finch"
