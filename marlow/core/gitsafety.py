"""Git safety and worktree isolation system for Marlow AI."""

import os
import shutil
from pathlib import Path
from typing import Dict, List, Optional
import git
from marlow.server.protocol import Worktree


class GitSafetyError(Exception):
    """Raised on git safety violations or merge failures."""
    pass


class GitWorktreeManager:
    """Manages isolated git worktrees, safe branch switching, diff generation, and merge gating."""

    def __init__(self, repo_path: str) -> None:
        self.repo_path = Path(repo_path).resolve()
        if not (self.repo_path / ".git").exists():
            raise GitSafetyError(f"Directory '{self.repo_path}' is not a valid git repository.")
        self.repo = git.Repo(self.repo_path)
        # Store worktrees inside .git/marlow_worktrees to avoid polluting user workspace
        self.worktrees_root = self.repo_path / ".git" / "marlow_worktrees"
        self.worktrees_root.mkdir(parents=True, exist_ok=True)
        self._worktrees: Dict[str, Worktree] = {}

    def is_dirty(self) -> bool:
        """Check if base user repository has uncommitted tracked/untracked changes."""
        return self.repo.is_dirty(untracked_files=True)

    def get_base_branch(self) -> str:
        """Get the active base branch of the main repo."""
        try:
            return self.repo.active_branch.name
        except TypeError:
            return "main"

    def create_worktree(
        self,
        agent_id: str,
        task_id: str,
        start_branch: Optional[str] = None
    ) -> Worktree:
        """Create an isolated git worktree for an agent's task."""
        branch_name = f"marlow/{agent_id}/{task_id}"
        worktree_id = f"{agent_id}-{task_id}"
        worktree_path = self.worktrees_root / worktree_id

        base_branch = start_branch or self.get_base_branch()

        # If worktree already exists, return info
        if worktree_id in self._worktrees and worktree_path.exists():
            return self._worktrees[worktree_id]

        if worktree_path.exists():
            shutil.rmtree(worktree_path, ignore_errors=True)

        try:
            # Check if branch exists
            if branch_name in [h.name for h in self.repo.heads]:
                self.repo.git.worktree("add", str(worktree_path), branch_name)
            else:
                self.repo.git.worktree("add", "-b", branch_name, str(worktree_path), base_branch)
        except git.GitCommandError as e:
            raise GitSafetyError(f"Failed to create worktree: {e}")

        # Set safe local git config on worktree to block network pushes
        wt_repo = git.Repo(worktree_path)
        try:
            with wt_repo.config_writer() as cw:
                cw.set_value("user", "name", f"Marlow AI {agent_id.capitalize()}")
                cw.set_value("user", "email", f"{agent_id}@marlow.ai")
                cw.set_value('remote "origin"', "url", "")  # Disable push URL
        finally:
            wt_repo.close()

        wt_info = Worktree(
            id=worktree_id,
            agent_id=agent_id,
            task_id=task_id,
            branch=branch_name,
            base=base_branch,
            path=str(worktree_path),
            status="active",
            ahead=0,
            files=0,
            additions=0,
            deletions=0,
        )
        self._worktrees[worktree_id] = wt_info
        return wt_info

    def get_diff(self, worktree_id: str) -> str:
        """Generate unified git diff comparing worktree to its base branch."""
        wt = self._worktrees.get(worktree_id)
        if not wt:
            raise GitSafetyError(f"Worktree '{worktree_id}' not found.")

        wt_repo = git.Repo(wt.path)
        try:
            diff_text = wt_repo.git.diff(wt.base, wt.branch)
            if not diff_text and wt_repo.is_dirty(untracked_files=True):
                diff_text = wt_repo.git.diff("HEAD")
            return diff_text
        except git.GitCommandError as e:
            raise GitSafetyError(f"Failed to compute diff: {e}")
        finally:
            wt_repo.close()

    def commit_worktree(self, worktree_id: str, message: str) -> str:
        """Stage all changes in worktree and commit with agent authorship."""
        wt = self._worktrees.get(worktree_id)
        if not wt:
            raise GitSafetyError(f"Worktree '{worktree_id}' not found.")

        wt_repo = git.Repo(wt.path)
        try:
            wt_repo.git.add(A=True)
            if not wt_repo.is_dirty():
                return "Nothing to commit."
            commit = wt_repo.index.commit(message)
            return commit.hexsha[:7]
        except git.GitCommandError as e:
            raise GitSafetyError(f"Commit failed: {e}")
        finally:
            wt_repo.close()

    def approve_merge(self, worktree_id: str) -> bool:
        """Merge worktree branch into base branch after explicit human approval."""
        wt = self._worktrees.get(worktree_id)
        if not wt:
            raise GitSafetyError(f"Worktree '{worktree_id}' not found.")

        # Safety Gate 1: Never merge into a dirty user checkout
        if self.is_dirty():
            raise GitSafetyError("Merge refused: Base repository checkout has uncommitted changes.")

        try:
            # Execute merge into base
            self.repo.git.checkout(wt.base)
            self.repo.git.merge("--no-ff", wt.branch, "-m", f"Merge {wt.branch} (Approved by human)")

            # Cleanup worktree
            wt.status = "merged"
            try:
                self.repo.git.worktree("remove", "--force", wt.path)
            except Exception:
                # On Windows, worktree remove can complain if git process holds lock; prune handles it
                self.repo.git.worktree("prune")
            return True
        except git.GitCommandError as e:
            raise GitSafetyError(f"Merge conflict or error: {e}")

    def remove_worktree(self, worktree_id: str) -> None:
        """Remove worktree and clean temporary files."""
        wt = self._worktrees.get(worktree_id)
        if wt:
            try:
                self.repo.git.worktree("remove", "--force", wt.path)
            except Exception:
                shutil.rmtree(wt.path, ignore_errors=True)
            wt.status = "abandoned"
            del self._worktrees[worktree_id]
