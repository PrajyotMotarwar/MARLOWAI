"""Test Phase 4: 18 AI Characters, Skins, Animations, and Navigation."""

from pathlib import Path
from PIL import Image
from marlow.game.agents_manager import agents_manager
from marlow.game.characters import AgentCharacter
from marlow.game.skin_generator import AGENT_PALETTES
from marlow.server.protocol import AgentState, Department


def test_eighteen_agent_skins():
    assert len(AGENT_PALETTES) == 18
    skins_dir = Path(__file__).parent.parent / "marlow" / "game" / "assets" / "textures" / "entity" / "agent"

    for agent_id in AGENT_PALETTES.keys():
        skin_path = skins_dir / f"{agent_id}.png"
        assert skin_path.exists(), f"Skin missing for {agent_id}"

        # Verify dimension is 64x64 RGBA
        with Image.open(skin_path) as img:
            assert img.size == (64, 64)
            assert img.mode == "RGBA"


def test_agents_manager_registration():
    agents = agents_manager.list_agents()
    assert len(agents) == 18

    # Check key agent assignments
    marlow = agents_manager.get_agent("marlow")
    assert marlow.name == "Marlow"
    assert marlow.department == Department.EXECUTIVE
    assert marlow.assigned_model == "gemini-4-argon"

    kit = agents_manager.get_agent("kit")
    assert kit.name == "Kit"
    assert kit.department == Department.SOFTWARE_DEV
    assert kit.assigned_model == "qwen3-coder-next"

    sable = agents_manager.get_agent("sable")
    assert sable.name == "Sable"
    assert sable.department == Department.SECURITY
    assert sable.assigned_model == "gemini-4-argon"


def test_agent_state_synchronization():
    kit = agents_manager.get_agent("kit")
    assert kit.current_state == AgentState.IDLE

    # Update state
    success = agents_manager.sync_agent_state(
        "kit",
        state=AgentState.EDITING,
        task_id="t101",
        activity="Writing FastAPI auth routes"
    )
    assert success is True
    assert kit.current_state == AgentState.EDITING
    assert kit.current_task_id == "t101"
    assert "FastAPI auth routes" in kit.current_activity

    nameplate_text = kit._format_nameplate_text()
    assert "Kit" in nameplate_text
    assert "EDITING" in nameplate_text
    assert "[t101]" in nameplate_text


def test_character_posture_and_animation():
    char = AgentCharacter(
        agent_id="test_agent",
        name="Test",
        department=Department.SOFTWARE_DEV,
        model_name="Test Model",
        assigned_model="test-model",
        color_hex="#FFFFFF",
        start_pos=(0.0, 1.0, 0.0),
    )

    assert char.is_sitting is False
    char.sit()
    assert char.is_sitting is True

    char.stand()
    assert char.is_sitting is False

    # Test animation step
    char.update(dt=0.1)
    assert char.anim_timer > 0.0


def test_agent_navigation_waypoint():
    char = AgentCharacter(
        agent_id="runner",
        name="Runner",
        department=Department.QA,
        model_name="Test Model",
        assigned_model="test-model",
        color_hex="#FFFFFF",
        start_pos=(0.0, 1.0, 0.0),
    )

    reached = []
    def on_reached():
        reached.append(True)

    char.walk_to((5.0, 1.0, 0.0), on_reached=on_reached)
    assert char.target_pos == (5.0, 1.0, 0.0)

    # In headless mode before ticking update(dt), target_pos stays registered and callback hasn't fired yet
    assert reached == []
