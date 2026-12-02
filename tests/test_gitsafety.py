"""Test Git worktree safety and isolation."""

import git
from pathlib import Path
from marlow.core.gitsafety import GitWorktreeManager, GitSafetyError


def test_worktree_isolation_and_diff(tmp_path: Path):
    # Initialize a mock repo
    repo = git.Repo.init(tmp_path)
    readme = tmp_path / "README.md"
    readme.write_text("# Test Repo\nInitial content\n")
    repo.git.add(A=True)
    repo.index.commit("Initial commit")
    # Ensure branch is main
    try:
        repo.git.branch("-M", "main")
    except Exception:
        pass

    manager = GitWorktreeManager(str(tmp_path))
    assert manager.is_dirty() is False

    # Create worktree for agent kit on task t1
    wt = manager.create_worktree("kit", "t1")
    assert wt.id == "kit-t1"
    assert Path(wt.path).exists()

    # Edit file inside worktree
    wt_readme = Path(wt.path) / "README.md"
    wt_readme.write_text("# Test Repo\nInitial content\nAdded by Kit\n")

    # Commit in worktree
    commit_sha = manager.commit_worktree("kit-t1", "Kit: add new feature")
    assert commit_sha != "Nothing to commit."

    # Check diff
    diff = manager.get_diff("kit-t1")
    assert "Added by Kit" in diff

    # Approve merge into main
    merged = manager.approve_merge("kit-t1")
    assert merged is True
    assert "Added by Kit" in (tmp_path / "README.md").read_text()


def test_merge_refused_when_dirty(tmp_path: Path):
    repo = git.Repo.init(tmp_path)
    file = tmp_path / "file.txt"
    file.write_text("v1\n")
    repo.git.add(A=True)
    repo.index.commit("v1")
    try:
        repo.git.branch("-M", "main")
    except Exception:
        pass

    manager = GitWorktreeManager(str(tmp_path))
    manager.create_worktree("kit", "t2")

    # Make main repo dirty
    file.write_text("uncommitted change in user checkout\n")
    assert manager.is_dirty() is True

    # Approve merge should fail safely
    import pytest
    with pytest.raises(GitSafetyError, match="Merge refused"):
        manager.approve_merge("kit-t2")
