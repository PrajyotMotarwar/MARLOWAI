"""Test Phase 10: Automated Software Development Workflows, Self-Healing QA, and Security Audits."""

from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from marlow.ai.tools import SandboxedToolbox
from marlow.ai.workflow import autonomous_workflow
from marlow.core.decisions import decision_manager
from marlow.server.app import app
from marlow.server.protocol import DecisionKind, DecisionStatus


@pytest.fixture
def client():
    return TestClient(app)


@pytest.mark.asyncio
async def test_end_to_end_project_lifecycle(tmp_path: Path):
    """Verify the 12-stage automated lifecycle generates real files, tests, security audits, and merge decisions."""
    project_dir = tmp_path / "inventory_service"

    report = await autonomous_workflow.execute_project_lifecycle(
        goal_id="g-lifecycle-101",
        project_name="Inventory Service",
        requirements_prompt="Build an inventory microservice with FastAPI, SQLite, and automated pytest suite.",
        project_dir=str(project_dir),
    )

    # 1. Verify all 12 stages generated files
    expected_files = [
        "REQUIREMENTS.md",
        "ARCHITECTURE.md",
        "src/models.py",
        "src/app.py",
        "src/static/index.html",
        "src/api_client.py",
        "tests/test_service.py",
        "Dockerfile",
        "docker-compose.yml",
        "README.md",
    ]
    for rel_path in expected_files:
        assert (project_dir / rel_path).exists(), f"Expected file '{rel_path}' was not generated."
        assert rel_path in report.created_files

    # 2. Verify verifiable testing assertions (Finch)
    assert report.tests_passed is True
    assert report.tests_summary.get("exit_code") == 0
    assert report.code_review_status == "APPROVED"

    # 3. Verify security audit (Sable)
    assert report.security_audit["is_secure"] is True
    assert report.security_audit["issues_count"] == 0
    assert report.security_audit["files_scanned"] >= 5

    # 4. Verify human merge approval decision surfaced (Marlow)
    assert report.decision_id is not None
    assert report.is_ready_for_merge is True

    dec = decision_manager.get_decision(report.decision_id)
    assert dec is not None
    assert dec.kind == DecisionKind.MERGE
    assert dec.status == DecisionStatus.OPEN

    # 5. Verify human operator can approve merge
    answered = decision_manager.answer_decision(report.decision_id, option="Approve", text="Verified clean.")
    assert answered.status == DecisionStatus.ANSWERED
    assert answered.answer.option == "Approve"


def test_security_scanner_detects_secrets(tmp_path: Path):
    """Verify Sable's AppSec scanner flags hardcoded credentials and dangerous operations."""
    toolbox = SandboxedToolbox(str(tmp_path))

    # Clean file
    toolbox.write_file("clean.py", "def add(a, b): return a + b\n")
    clean_scan = toolbox.run_security_scan()
    assert clean_scan["is_secure"] is True
    assert clean_scan["issues_count"] == 0

    # Leaked private key & token
    leaked_code = '''
API_SECRET = "dummy_stripe_key"
def run_unsafe(input_data):
    eval(input_data)
'''
    toolbox.write_file("config.py", leaked_code)
    dirty_scan = toolbox.run_security_scan()
    assert dirty_scan["is_secure"] is False
    assert dirty_scan["issues_count"] >= 2


def test_syntax_checker(tmp_path: Path):
    """Verify syntax validator identifies broken code."""
    toolbox = SandboxedToolbox(str(tmp_path))

    # Valid syntax
    toolbox.write_file("valid.py", "x = 42\n")
    valid_res = toolbox.run_syntax_check()
    assert valid_res["valid"] is True
    assert len(valid_res["errors"]) == 0

    # Broken syntax
    toolbox.write_file("broken.py", "def syntax_err(\n")
    broken_res = toolbox.run_syntax_check()
    assert broken_res["valid"] is False
    assert len(broken_res["errors"]) >= 1


def test_workflow_rest_api_endpoint(client, tmp_path: Path):
    """Verify triggering workflow via REST API."""
    workdir = str(tmp_path / "api_workflow_project")

    res = client.post(
        "/api/workflows/run",
        json={
            "project_name": "API Gateway",
            "prompt": "Build an API Gateway microservice with health checks.",
            "workdir": workdir,
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "completed"
    assert data["project_name"] == "API Gateway"
    assert data["tests_passed"] is True
    assert len(data["created_files"]) >= 8
    assert data["decision_id"] is not None
