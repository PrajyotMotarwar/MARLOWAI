"""Test Phase 6: All 18 AI Agents, System Prompts, and Tool Execution Sandbox."""

import pytest
from pathlib import Path
from marlow.ai.agents import agent_org, AGENT_PROFILES
from marlow.ai.tools import SandboxedToolbox, ToolSecurityError
from marlow.server.protocol import Department


def test_eighteen_agent_profiles():
    assert len(agent_org.list_all()) == 18

    expected_agents = [
        ("marlow", "Marlow", Department.EXECUTIVE, "moonshotai/Kimi-K3.1-Pro"),
        ("tove", "Tove", Department.EXECUTIVE, "MiniMaxAI/MiniMax-M2.7"),
        ("juniper", "Juniper", Department.RESEARCH_ARCH, "deepseek-ai/DeepSeek-V3.2"),
        ("alder", "Alder", Department.RESEARCH_ARCH, "Qwen/Qwen3.5-397B-A17B"),
        ("kit", "Kit", Department.SOFTWARE_DEV, "Qwen/Qwen3-Coder-Next"),
        ("wren", "Wren", Department.SOFTWARE_DEV, "moonshotai/Kimi-K2.7-Code"),
        ("birch", "Birch", Department.SOFTWARE_DEV, "deepseek-ai/DeepSeek-Coder-V2-Instruct"),
        ("fern", "Fern", Department.SOFTWARE_DEV, "moonshotai/Kimi-K3.1-Pro"),
        ("finch", "Finch", Department.QA, "ByteDance-Seed/Seed-Coder-8B-Instruct"),
        ("rowan", "Rowan", Department.QA, "deepseek-ai/DeepSeek-V3.2"),
        ("clover", "Clover", Department.QA, "moonshotai/Kimi-K2.7-Code"),
        ("sable", "Sable", Department.SECURITY, "zai-org/GLM-5.3"),
        ("moss", "Moss", Department.INFRA_OPS, "MiniMaxAI/MiniMax-M2.7"),
        ("reed", "Reed", Department.SOFTWARE_DEV, "Qwen/Qwen3-Coder-Next"),
        ("bramble", "Bramble", Department.AI_ML, "deepseek-ai/DeepSeek-V3.2"),
        ("maple", "Maple", Department.INFRA_OPS, "Qwen/Qwen3-Coder-Next"),
        ("ash", "Ash", Department.QA, "zai-org/GLM-5.3-Flash"),
        ("piper", "Piper", Department.DOCUMENTATION, "moonshotai/Kimi-K3.1-Pro"),
    ]

    for aid, name, dept, default_model in expected_agents:
        agent = agent_org.get(aid)
        assert agent.profile.name == name
        assert agent.profile.department == dept
        assert agent.profile.default_model == default_model
        assert len(agent.profile.system_prompt) > 50


def test_sandboxed_toolbox(tmp_path: Path):
    toolbox = SandboxedToolbox(str(tmp_path))

    # Test file writing & reading
    res = toolbox.write_file("src/main.py", "print('hello from worktree')")
    assert "Successfully wrote" in res

    content = toolbox.read_file("src/main.py")
    assert content == "print('hello from worktree')"

    files = toolbox.list_files()
    assert any("main.py" in f for f in files)

    # Path traversal attack should be blocked
    with pytest.raises(ToolSecurityError, match="Path traversal denied"):
        toolbox.read_file("../../secret.txt")

    # Dangerous command should be blocked
    with pytest.raises(ToolSecurityError, match="blocked by safety policy"):
        toolbox.run_command("rm -rf /")
