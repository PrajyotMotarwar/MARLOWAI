"""Test human-in-the-loop decisions."""

import pytest
from marlow.core.decisions import DecisionManager, DecisionError
from marlow.server.protocol import DecisionKind, DecisionStatus


def test_decision_lifecycle():
    dm = DecisionManager()

    # Create question decision
    d1 = dm.create_decision(
        agent_id="juniper",
        kind=DecisionKind.QUESTION,
        question="Which database engine should we use?",
        options=["PostgreSQL", "SQLite", "MongoDB"]
    )

    assert d1.id == "d1"
    assert d1.status == DecisionStatus.OPEN
    assert len(dm.get_open_decisions()) == 1

    # Answer decision
    answered = dm.answer_decision(d1.id, option="PostgreSQL", text="Use PostgreSQL for scalability")
    assert answered.status == DecisionStatus.ANSWERED
    assert answered.answer.option == "PostgreSQL"
    assert answered.answer.text == "Use PostgreSQL for scalability"
    assert len(dm.get_open_decisions()) == 0


def test_cannot_answer_twice():
    dm = DecisionManager()
    d1 = dm.create_decision(agent_id="kit", kind=DecisionKind.PERMISSION, question="Run bash command?")
    dm.answer_decision(d1.id, option="Allow once")

    with pytest.raises(DecisionError, match="already"):
        dm.answer_decision(d1.id, option="Deny")
