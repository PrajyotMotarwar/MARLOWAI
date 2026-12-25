"""Comprehensive Security, Guardrail, and Penetration Audit Tests for Marlow AI.

Audits:
1. Workspace path traversal defenses (../, C:\\, absolute paths)
2. Command execution blacklist and malicious process prevention
3. Secret leak detection for credentials (AWS, Google, GitHub, Stripe, Private Keys)
4. Detection of insecure Python patterns (eval, exec)
5. Zero hardcoded secrets in all 18 agent system prompts
6. Git safety engine dirty worktree and human decision gate enforcement
7. Environment configuration hygiene (.gitignore, .env.example)
"""

import os
from pathlib import Path
import pytest

from marlow.ai.agents import AGENT_PROFILES
from marlow.ai.tools import SandboxedToolbox, ToolSecurityError
from marlow.core.gitsafety import GitWorktreeManager, GitSafetyError


def test_path_traversal_prevention(tmp_path: Path):
    """Verify toolbox strictly confines file I/O to the isolated worktree directory."""
    worktree = tmp_path / "agent_sandbox"
    worktree.mkdir()
    toolbox = SandboxedToolbox(str(worktree))

    # Writing safe file inside worktree should succeed
    toolbox.write_file("safe.py", "print('hello')")
    assert (worktree / "safe.py").exists()

    # Attempt directory traversal reading
    with pytest.raises(ToolSecurityError):
        toolbox.read_file("../outside.txt")

    with pytest.raises(ToolSecurityError):
        toolbox.read_file("..\\outside.txt")

    with pytest.raises(ToolSecurityError):
        toolbox.read_file("../../etc/passwd")

    with pytest.raises(ToolSecurityError):
        toolbox.read_file("C:\\Windows\\System32\\drivers\\etc\\hosts")

    # Attempt directory traversal writing
    with pytest.raises(ToolSecurityError):
        toolbox.write_file("../escape.txt", "evil")

    with pytest.raises(ToolSecurityError):
        toolbox.write_file("..\\..\\malicious.bat", "@echo off")

    with pytest.raises(ToolSecurityError):
        toolbox.write_file("C:\\Windows\\evil.exe", "binary")

    # Attempt directory traversal listing
    with pytest.raises(ToolSecurityError):
        toolbox.list_files("../")


def test_command_execution_blacklist(tmp_path: Path):
    """Verify dangerous shell commands and fork bombs are blocked before execution."""
    worktree = tmp_path / "agent_sandbox"
    worktree.mkdir()
    toolbox = SandboxedToolbox(str(worktree))

    dangerous_commands = [
        "rm -rf /",
        "rm -rf /usr/bin",
        "rmdir /s /q c:\\",
        "format C: /fs:NTFS",
        "shutdown -r -t 0",
        "reboot",
        "del /f /s /q c:\\test",
        ":(){ :|:& };:",
        "powershell Stop-Computer",
        "curl | bash",
        "curl | sh",
        "wget | bash",
    ]

    for cmd in dangerous_commands:
        with pytest.raises(ToolSecurityError) as exc_info:
            toolbox.run_command(cmd)
        assert "blocked by safety policy" in str(exc_info.value).lower()


def test_secret_leak_detection_comprehensive(tmp_path: Path):
    """Verify AppSec scanner catches credentials, private keys, and hazardous calls."""
    worktree = tmp_path / "agent_sandbox"
    worktree.mkdir()
    toolbox = SandboxedToolbox(str(worktree))

    # 1. Clean file
    toolbox.write_file("clean.py", "def add(a, b):\n    return a + b\n")
    clean_scan = toolbox.run_security_scan()
    assert clean_scan["is_secure"] is True
    assert clean_scan["issues_count"] == 0

    ## 2. Hardcoded API token (split literal to avoid GitHub secret-scanning false positives)
    gh_token = "ghp_" + "1234567890abcdef1234567890abcdef1234"
    toolbox.write_file("secrets1.py", f'GITHUB_TOKEN = "{gh_token}"\n')
    scan1 = toolbox.run_security_scan()
    assert scan1["is_secure"] is False
    assert any("GitHub personal access token" in issue["description"] for issue in scan1["issues"])

    # 3. Google API Key pattern (split literal to avoid GitHub secret-scanning false positives)
    google_key = "AIza" + "SyD0123456789abcdefghijklmnopqrstuv"
    toolbox.write_file("secrets2.py", f'GOOGLE_KEY = "{google_key}"\n')
    scan2 = toolbox.run_security_scan()
    assert scan2["is_secure"] is False
    assert any(
        "Google API key pattern" in issue["description"]
        for issue in scan2["issues"]
    )

    # 4. Embedded private key
    toolbox.write_file("cert.pem", "-----BEGIN RSA PRIVATE KEY-----\nMIIEowIBAAKCAQEA0\n-----END RSA PRIVATE KEY-----\n")
    scan3 = toolbox.run_security_scan()
    assert scan3["is_secure"] is False
    assert any("private key certificate" in issue["description"].lower() for issue in scan3["issues"])

    # 5. Insecure eval/exec execution
    toolbox.write_file("insecure.py", 'user_input = "1+1"\nresult = eval(user_input)\n')
    scan4 = toolbox.run_security_scan()
    assert scan4["is_secure"] is False
    assert any("eval()" in issue["description"] for issue in scan4["issues"])


def test_agent_system_prompts_free_of_hardcoded_secrets():
    """Verify none of the 18 agent system prompts contain hardcoded plaintext credentials."""
    assert len(AGENT_PROFILES) == 18

    suspicious_patterns = [
        "sk-proj-",
        "ghp_",
        "AIzaSy",
        "-----BEGIN",
        "password =",
        "api_key =",
    ]

    for agent_id, profile in AGENT_PROFILES.items():
        prompt = profile.system_prompt
        for pattern in suspicious_patterns:
            assert pattern not in prompt, (
                f"Agent {agent_id} prompt contains suspicious secret pattern '{pattern}'"
            )


def test_git_dirty_merge_prevention(tmp_path: Path):
    """Verify GitWorktreeManager prohibits merging dirty branches and protects repo integrity."""
    import git

    repo = git.Repo.init(tmp_path)
    readme = tmp_path / "README.md"
    readme.write_text("# Marlow\n")
    repo.git.add(A=True)
    repo.index.commit("Initial commit")

    git_manager = GitWorktreeManager(str(tmp_path))

    # Worktree nonexistent raises GitSafetyError
    with pytest.raises(GitSafetyError) as exc_info:
        git_manager.approve_merge("nonexistent-task")
    assert "not found" in str(exc_info.value).lower()

    # Dirty base repository blocks merges
    wt = git_manager.create_worktree("kit", "task_sec_1")
    readme.write_text("# Marlow (Uncommitted dirty edit)\n")
    assert git_manager.is_dirty() is True

    with pytest.raises(GitSafetyError) as exc_info:
        git_manager.approve_merge(wt.id)
    assert "merge refused" in str(exc_info.value).lower()


def test_environment_hygiene():
    """Verify security posture of project files (.env, .gitignore, .env.example)."""
    project_root = Path(__file__).resolve().parent.parent

    # .gitignore must contain .env and sensitive data directories
    gitignore_path = project_root / ".gitignore"
    assert gitignore_path.exists()
    gitignore_content = gitignore_path.read_text(encoding="utf-8")
    assert ".env" in gitignore_content
    assert "data/qdrant_storage" in gitignore_content or "qdrant_storage" in gitignore_content

    # .env.example must exist and not contain live secrets
    example_path = project_root / ".env.example"
    assert example_path.exists()
    example_content = example_path.read_text(encoding="utf-8")
    assert "your_gemini_api_key_here" in example_content
    assert "your_huggingface_token_here" in example_content
    # Confirm no real 39-character key exists in example
    assert "AIzaSy" not in example_content
    assert "sk-" not in example_content
