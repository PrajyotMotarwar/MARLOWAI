"""Tests for In-Game UI, Overlays, Screens, and Interactive Terminals."""

from marlow.game.ingame_ui import ingame_ui


def test_ingame_ui_lifecycle():
    assert ingame_ui.is_screen_open is False

    # Open roster
    ingame_ui.open_roster()
    assert ingame_ui.active_screen == "roster"
    assert ingame_ui.is_screen_open is True

    # Close
    ingame_ui.close_screen()
    assert ingame_ui.is_screen_open is False
    assert ingame_ui.active_screen is None

    # Open kanban
    ingame_ui.open_kanban()
    assert ingame_ui.active_screen == "kanban"
    ingame_ui.close_screen()

    # Open mission
    ingame_ui.open_mission_dispatcher()
    assert ingame_ui.active_screen == "mission"
    ingame_ui.close_screen()

    # Open comms
    ingame_ui.open_comms_feed()
    assert ingame_ui.active_screen == "comms"
    ingame_ui.close_screen()

    # Open help
    ingame_ui.open_help()
    assert ingame_ui.active_screen == "help"
    ingame_ui.close_screen()

    # Open terminal
    ingame_ui.open_terminal("console_terminal")
    assert ingame_ui.active_screen == "terminal"
    assert ingame_ui.active_terminal_id == "console_terminal"
    ingame_ui.close_screen()


def test_hud_update():
    ingame_ui.setup_hud()
    ingame_ui.update_hud(active_count=18, tasks_count=5, clock="14:30")
    assert ingame_ui.is_screen_open is False
