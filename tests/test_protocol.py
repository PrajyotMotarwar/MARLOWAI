"""Test protocol models and serialization."""

from marlow.server.protocol import (
    Agent,
    AgentRole,
    AgentState,
    Department,
    ProtocolMessage,
    Station,
)


def test_agent_model_serialization():
    agent = Agent(
        id="marlow",
        name="Marlow",
        role=AgentRole.LEAD,
        department=Department.EXECUTIVE,
        title="Main Orchestrator",
        color="#3D4580",
        model="gemini-4-argon",
        assigned_model="gemini-4-argon",
        state=AgentState.IDLE,
        activity="Monitoring organization",
        station=Station.EXEC_OFFICE,
    )

    data = agent.model_dump()
    assert data["id"] == "marlow"
    assert data["department"] == "Executive Management"
    assert data["state"] == "idle"

    # Test round trip
    restored = Agent.model_validate(data)
    assert restored.name == "Marlow"
    assert restored.role == AgentRole.LEAD


def test_protocol_envelope():
    msg = ProtocolMessage(
        v=1,
        type="agent.upsert",
        id="req-123",
        payload={"agent": {"id": "kit", "state": "working"}}
    )
    dumped = msg.model_dump()
    assert dumped["v"] == 1
    assert dumped["type"] == "agent.upsert"
    assert dumped["payload"]["agent"]["id"] == "kit"
