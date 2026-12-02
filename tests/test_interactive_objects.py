"""Test Phase 8: 15 Interactive Headquarters Voxel Objects and In-Game Modal UI."""

import pytest
from marlow.game.interactive import interactive_registry, in_game_modal, InteractiveRegistry
from marlow.server.protocol import AgentState


def test_fifteen_interactive_objects_registered():
    """Verify that all 15 interactive objects from the specification are registered."""
    expected_objects = [
        "research_terminal",
        "dev_computer",
        "testing_computer",
        "security_scanner",
        "database_terminal",
        "deployment_console",
        "communication_hub",
        "project_hologram",
        "server_rack",
        "analytics_monitor",
        "agent_info_terminal",
        "task_management_board",
        "memory_archive",
        "conference_table",
        "showcase_display",
    ]

    all_objs = interactive_registry.list_all()
    obj_ids = [o.id for o in all_objs]

    for expected in expected_objects:
        assert expected in obj_ids, f"Expected interactive object '{expected}' not found in registry."
        obj_def = interactive_registry.get(expected)
        assert obj_def is not None
        assert len(obj_def.name) > 0
        assert len(obj_def.actions) >= 1
        assert len(obj_def.room_name) > 0


def test_interactive_state_payload_generation():
    """Verify state payload generation for diverse terminal categories."""
    # Testing Computer
    tc_payload = interactive_registry.get_state_payload("testing_computer")
    assert tc_payload["name"] == "Testing Computer"
    assert "test_summary" in tc_payload
    assert tc_payload["test_summary"]["passed"] > 0
    assert len(tc_payload["actions"]) >= 2

    # Dev Computer
    dev_payload = interactive_registry.get_state_payload("dev_computer")
    assert "live_code_preview" in dev_payload
    assert "active_file" in dev_payload

    # Security Scanner
    sec_payload = interactive_registry.get_state_payload("security_scanner")
    assert "security_report" in sec_payload
    assert sec_payload["security_report"]["credential_status"] == "SECURE"

    # Analytics Monitor
    analytics_payload = interactive_registry.get_state_payload("analytics_monitor")
    assert "model_metrics" in analytics_payload

    # Agent Info Terminal
    agent_payload = interactive_registry.get_state_payload("agent_info_terminal")
    assert "agents" in agent_payload
    assert len(agent_payload["agents"]) == 18

    # Task Board
    kanban_payload = interactive_registry.get_state_payload("task_management_board")
    assert "columns" in kanban_payload
    assert "todo" in kanban_payload["columns"]


@pytest.mark.asyncio
async def test_interactive_action_execution():
    """Verify executing actions on interactive objects."""
    # 1. Run all tests on testing computer
    res = await interactive_registry.execute_action("testing_computer", "run_all_tests")
    assert res["status"] == "success"
    assert "Pytest" in res["output"]
    assert res["agent"] == "finch"

    # 2. Run security scan on security scanner
    sec_res = await interactive_registry.execute_action("security_scanner", "run_sec_scan")
    assert sec_res["status"] == "success"
    assert "Security scan complete" in sec_res["output"]
    assert sec_res["agent"] == "sable"

    # 3. Convene meeting at conference table
    meet_res = await interactive_registry.execute_action("conference_table", "convene_meeting")
    assert meet_res["status"] == "success"
    assert "assembled" in meet_res["message"]


def test_in_game_modal_lifecycle():
    """Verify modal open and close logic."""
    assert not in_game_modal.is_open

    payload = in_game_modal.open("testing_computer")
    assert in_game_modal.is_open
    assert in_game_modal.active_object_id == "testing_computer"
    assert payload["name"] == "Testing Computer"

    in_game_modal.close()
    assert not in_game_modal.is_open
    assert in_game_modal.active_object_id is None
