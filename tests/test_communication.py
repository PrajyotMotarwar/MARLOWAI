"""Test Phase 7: Agent-to-Agent Communication and Structured Handoffs."""

from marlow.ai.communication import comm_hub, MessageType


def test_agent_message_delivery():
    # Kit messages Wren about API schema
    msg = comm_hub.send_message(
        sender_id="kit",
        recipient_id="wren",
        content="Authentication endpoints are ready at /api/v1/auth/login",
        message_type=MessageType.HANDOVER,
        task_id="t4",
        artifacts=["schemas/auth.json"],
    )

    assert msg.id.startswith("msg_")
    assert msg.sender_id == "kit"
    assert msg.recipient_id == "wren"
    assert msg.task_id == "t4"
    assert "schemas/auth.json" in msg.artifacts

    # Verify conversation retrieval
    thread = comm_hub.get_conversation_between("kit", "wren")
    assert any(m.id == msg.id for m in thread)

    # Verify task handoff lookup
    handoffs = comm_hub.get_task_handoffs("t4")
    assert len(handoffs) > 0
    assert handoffs[0].task_id == "t4"


def test_broadcast_message():
    comm_hub.send_message(
        sender_id="marlow",
        recipient_id="all",
        content="Sprint kickoff for E-Commerce platform",
        message_type=MessageType.STATUS_UPDATE,
    )

    # Any agent should receive 'all' broadcasts
    juniper_inbox = comm_hub.get_messages_for_agent("juniper")
    assert any("Sprint kickoff" in m.content for m in juniper_inbox)
