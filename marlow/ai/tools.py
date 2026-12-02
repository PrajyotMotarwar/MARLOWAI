"""Sandboxed tool execution library for Marlow AI agents."""

import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional
from marlow.config import settings


class ToolSecurityError(Exception):
    """Raised when an agent attempts an unauthorized or unsafe action."""
    pass


class SandboxedToolbox:
    """Executes safe development tools within an isolated worktree directory."""

    # Disallowed dangerous host commands unless explicitly approved
    BLOCKED_PATTERNS = [
        "rm -rf /", "rmdir /s /q c:", "format ", "mkfs", "dd if=",
        "shutdown", "reboot", "del /f /s /q c:\\", "del /s /q c:\\",
        ":(){ :|:& };:", "stop-computer", "curl | bash", "curl | sh",
        "wget | bash", "wget | sh"
    ]

    def __init__(self, worktree_dir: str) -> None:
        self.worktree_dir = Path(worktree_dir).resolve()
        self.worktree_dir.mkdir(parents=True, exist_ok=True)

    def _resolve_safe_path(self, relative_or_absolute_path: str) -> Path:
        """Resolve path and ensure it does not escape the worktree directory."""
        target = (self.worktree_dir / relative_or_absolute_path).resolve()
        try:
            target.relative_to(self.worktree_dir)
        except ValueError:
            raise ToolSecurityError(
                f"Path traversal denied: '{relative_or_absolute_path}' escapes worktree root '{self.worktree_dir}'."
            )
        return target

    def read_file(self, file_path: str) -> str:
        """Read text from a file inside the worktree."""
        path = self._resolve_safe_path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File '{file_path}' does not exist.")
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()

    def write_file(self, file_path: str, content: str) -> str:
        """Write text to a file inside the worktree, creating parent directories if needed."""
        path = self._resolve_safe_path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully wrote {len(content)} characters to {file_path}."

    def list_files(self, sub_dir: str = ".") -> List[str]:
        """List files and directories in worktree relative to sub_dir."""
        target_dir = self._resolve_safe_path(sub_dir)
        if not target_dir.is_dir():
            raise NotADirectoryError(f"'{sub_dir}' is not a directory.")

        results = []
        for root, dirs, files in os.walk(target_dir):
            rel_root = Path(root).relative_to(self.worktree_dir)
            for f in files:
                results.append(str(rel_root / f))
        return results

    def run_tests(self, test_path: str = "tests") -> Dict[str, Any]:
        """Execute pytest within the worktree and return parsed summary."""
        target = self.worktree_dir / test_path
        if not target.exists():
            return {"passed": False, "output": f"Test path '{test_path}' not found."}

        try:
            res = subprocess.run(
                ["python", "-m", "pytest", str(target), "-v"],
                cwd=str(self.worktree_dir),
                capture_output=True,
                text=True,
                timeout=45,
            )
            return {
                "exit_code": res.returncode,
                "passed": res.returncode == 0,
                "stdout": res.stdout,
                "stderr": res.stderr,
            }
        except subprocess.TimeoutExpired:
            return {"passed": False, "output": "Test run timed out after 45 seconds."}
        except Exception as e:
            return {"passed": False, "output": f"Test runner error: {e}"}

    def run_command(self, cmd: str) -> str:
        """Execute a development command within the worktree under safety policies."""
        cmd_lower = cmd.lower()
        for pattern in self.BLOCKED_PATTERNS:
            if pattern in cmd_lower:
                raise ToolSecurityError(f"Command blocked by safety policy: '{cmd}'")

        try:
            res = subprocess.run(
                cmd,
                cwd=str(self.worktree_dir),
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
            )
            return f"Exit code {res.returncode}\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        except subprocess.TimeoutExpired:
            return f"Command '{cmd}' timed out after 30 seconds."
        except Exception as e:
            return f"Execution error: {e}"

    def run_security_scan(self) -> Dict[str, Any]:
        """Sable's AppSec scanner detecting leaked credentials and dangerous calls."""
        import re

        secret_regexes = [
            (re.compile(r'(?i)(api[_-]?key|secret|token|password|auth_token)\s*[:=]\s*["\']([^"\']{8,})["\']'), "Hardcoded secret or credential"),
            (re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'), "Embedded private key certificate"),
            (re.compile(r'(?i)AIzaSy[0-9A-Za-z-_]{33}'), "Google API key pattern"),
            (re.compile(r'ghp_[0-9A-Za-z]{36}'), "GitHub personal access token"),
            (re.compile(r'sk_live_[0-9a-zA-Z]{24}'), "Stripe live secret key"),
            (re.compile(r'\beval\s*\('), "Potentially dangerous eval() execution"),
            (re.compile(r'\bexec\s*\('), "Potentially dangerous exec() execution"),
        ]

        issues: List[Dict[str, Any]] = []
        files_scanned = 0

        for root, dirs, files in os.walk(self.worktree_dir):
            if ".git" in root or "__pycache__" in root or "node_modules" in root:
                continue
            for fname in files:
                fpath = Path(root) / fname
                files_scanned += 1
                try:
                    content = fpath.read_text(encoding="utf-8", errors="replace")
                except Exception:
                    continue

                for pattern, desc in secret_regexes:
                    for match in pattern.finditer(content):
                        # Filter out innocuous mock/example tokens
                        matched_str = match.group(0)
                        if "example" in matched_str.lower() or "mock" in matched_str.lower() or "placeholder" in matched_str.lower():
                            continue
                        rel_path = fpath.relative_to(self.worktree_dir)
                        issues.append({
                            "file": str(rel_path),
                            "match": matched_str[:40],
                            "description": desc,
                            "line": content[:match.start()].count("\n") + 1,
                        })

        return {
            "is_secure": len(issues) == 0,
            "issues_count": len(issues),
            "issues": issues,
            "files_scanned": files_scanned,
        }

    def run_syntax_check(self) -> Dict[str, Any]:
        """Verify python syntax across all source files."""
        import py_compile

        errors: List[Dict[str, str]] = []
        files_checked = 0

        for root, dirs, files in os.walk(self.worktree_dir):
            if ".git" in root or "__pycache__" in root:
                continue
            for fname in files:
                if fname.endswith(".py"):
                    fpath = Path(root) / fname
                    files_checked += 1
                    try:
                        py_compile.compile(str(fpath), doraise=True)
                    except py_compile.PyCompileError as e:
                        errors.append({
                            "file": str(fpath.relative_to(self.worktree_dir)),
                            "error": str(e),
                        })

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "files_checked": files_checked,
        }

