"""Test configuration loading."""

from marlow.config import settings


def test_settings_loaded():
    assert settings.host == "127.0.0.1"
    assert settings.port == 8000
    assert settings.ws_port == 7878
    assert settings.git_isolate_worktrees is True
    assert settings.require_human_merge_approval is True
    assert settings.gemini_api_key is not None
