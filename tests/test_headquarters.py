"""Test Virtual Headquarters 20-Room directory, bounds, and 18 agent workstations."""

from marlow.game.rooms import room_registry


def test_twenty_rooms_present():
    rooms = room_registry.list_all_rooms()
    assert len(rooms) == 20

    room_ids = {r.room_id for r in rooms}
    assert room_ids == set(range(1, 21))

    expected_names = [
        "Executive Office",
        "Research Laboratory",
        "Architecture Room",
        "Backend Development Office",
        "Frontend Development Office",
        "Database Laboratory",
        "UI/UX Design Studio",
        "Testing Laboratory",
        "Code Review Room",
        "Debugging Laboratory",
        "Security Center",
        "Server Room",
        "API Integration Room",
        "AI/ML Innovation Laboratory",
        "Data Engineering Department",
        "Performance Analysis Room",
        "Digital Library",
        "Conference Room",
        "Project Showcase Room",
        "Employee Lounge",
    ]

    for expected in expected_names:
        assert any(r.name == expected for r in rooms), f"Missing room: {expected}"


def test_eighteen_agent_workstations():
    workstations = room_registry.list_all_workstations()
    assert len(workstations) == 18

    expected_agents = [
        "marlow", "tove", "juniper", "alder",
        "kit", "wren", "birch", "fern",
        "finch", "rowan", "clover", "sable",
        "moss", "reed", "bramble", "maple",
        "ash", "piper"
    ]

    for agent_id in expected_agents:
        ws = room_registry.get_workstation(agent_id)
        assert ws is not None, f"Missing workstation for agent: {agent_id}"
        assert len(ws.desk_pos) == 3
        assert len(ws.chair_pos) == 3
        assert len(ws.monitor_pos) == 3


def test_room_spatial_containment():
    # Research Lab center is (-28, 0, 14)
    room = room_registry.get_room_at(-28, 1, 14)
    assert room is not None
    assert room.name == "Research Laboratory"

    # Executive Office on Level 2 center is (0, 7, 0)
    exec_room = room_registry.get_room_at(0, 8, 0)
    assert exec_room is not None
    assert exec_room.name == "Executive Office"
