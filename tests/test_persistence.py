"""Test Phase 11: Relational Persistence, Telemetry History, and DB Endpoints."""

import pytest
from fastapi.testclient import TestClient

from marlow.core.database import init_db, persistence_manager
from marlow.core.decisions import decision_manager
from marlow.core.taskgraph import global_task_graph
from marlow.server.app import app
from marlow.server.protocol import DecisionKind


@pytest.fixture
def client():
    return TestClient(app)


@pytest.mark.asyncio
async def test_database_initialization_and_sync():
    """Verify database initialization, schema creation, and state persistence."""
    await init_db()

    # Create dummy task & decision to verify saving
    task = global_task_graph.create_task(
        title="Database Migration Validation",
        description="Verify alembic schema upgrades",
        assignee="birch",
    )
    dec = decision_manager.create_decision(
        agent_id="birch",
        kind=DecisionKind.PERMISSION,
        question="Apply schema migration in production?",
    )

    counts = await persistence_manager.save_organization_state()
    assert counts["agents"] == 18
    assert counts["tasks"] >= 1
    assert counts["decisions"] >= 1


@pytest.mark.asyncio
async def test_telemetry_history():
    """Verify recording and querying historical telemetry snapshots."""
    history = await persistence_manager.get_telemetry_history(limit=5)
    assert isinstance(history, list)
    if len(history) > 0:
        entry = history[0]
        assert "timestamp" in entry
        assert "total_calls" in entry
        assert "models" in entry


def test_memory_and_db_rest_endpoints(client):
    """Verify REST API endpoints for memory and persistence."""
    # 1. Store memory
    store_res = client.post(
        "/api/memory",
        json={
            "topic": "Redis Pub/Sub Event Bus Channel Convention",
            "content": "All internal agent events broadcast to marlow.events.* topics.",
            "category": "infrastructure",
            "author": "moss",
        },
    )
    assert store_res.status_code == 200
    assert store_res.json()["status"] == "stored"

    # 2. Search memory
    search_res = client.get("/api/memory?q=Redis+PubSub")
    assert search_res.status_code == 200
    entries = search_res.json()
    assert len(entries) > 0
    assert any("Redis" in e["topic"] for e in entries)

    # 3. Database Sync & Load endpoints
    sync_res = client.post("/api/db/sync")
    assert sync_res.status_code == 200
    assert sync_res.json()["status"] == "synced"

    load_res = client.post("/api/db/load")
    assert load_res.status_code == 200
    assert load_res.json()["status"] == "loaded"

    # 4. Telemetry History endpoint
    hist_res = client.get("/api/metrics/history?limit=10")
    assert hist_res.status_code == 200
    assert isinstance(hist_res.json(), list)
