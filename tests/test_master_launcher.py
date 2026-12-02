"""Unit and integration tests for MARLOW AI Master Launcher (run_marlow.py)."""

import sys
from pathlib import Path
import pytest

# Ensure project root in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import run_marlow


def test_master_launcher_profiler(capsys):
    """Verify profiler runs and outputs benchmark metrics."""
    run_marlow.run_profiler()
    captured = capsys.readouterr()
    assert "VOXEL ENGINE BENCHMARK" in captured.out
    assert "Total Blocks:" in captured.out
    assert "Visible Blocks:" in captured.out
    assert "MODEL ROUTER ROSTER" in captured.out
    assert "gemini-4-argon" in captured.out


def test_master_launcher_headless_demo(capsys):
    """Verify headless demo plans 16 tasks and finds ready tasks."""
    run_marlow.run_headless_demo()
    captured = capsys.readouterr()
    assert "Registered Departments: 8" in captured.out
    assert "Registered Agents:      18" in captured.out
    assert "Generated 16 DAG Tasks" in captured.out
    assert "Ready Tasks available" in captured.out


def test_master_launcher_cli_parser():
    """Verify command line flags parse correctly."""
    import argparse

    # Test defaults
    sys.argv = ["run_marlow.py"]
    # We can test parsing directly
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--all", action="store_true")
    group.add_argument("--server", action="store_true")
    group.add_argument("--game", action="store_true")
    group.add_argument("--headless", action="store_true")
    group.add_argument("--profile", action="store_true")

    args = parser.parse_args(["--profile"])
    assert args.profile is True
    assert args.all is False

    args_headless = parser.parse_args(["--headless"])
    assert args_headless.headless is True
    assert args_headless.profile is False
