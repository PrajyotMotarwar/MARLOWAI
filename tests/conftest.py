"""Shared pytest fixtures for clean singleton isolation across test modules."""

import pytest
from marlow.ai.agents import agent_org
from marlow.game.agents_manager import agents_manager


@pytest.fixture(autouse=True)
def _isolate_agents_manager_between_tests():
    yield
    agents_manager.reset_states()
    agent_org.reset_states()
