"""Test MARLOW AI's Dynamic Domain-Aware Generation for The Cherish & Co."""

from pathlib import Path
import pytest
from marlow.ai.workflow import autonomous_workflow
from marlow.ai.domain_templates import detect_project_domain


@pytest.mark.asyncio
async def test_cherish_co_domain_detection_and_lifecycle(tmp_path: Path):
    """Verify that prompting Marlow for The Cherish & Co builds real financial models & dashboard."""
    project_name = "The Cherish & Co"
    requirements = """
    # PROJECT: THE CHERISH & CO – BUSINESS FINANCE & SALES ANALYTICS PLATFORM
    Build a complete financial management platform with sales, expenses, operating surplus,
    profit margin, vendor spending, and Cherish AI assistant.
    """

    # 1. Domain Detection
    domain = detect_project_domain(project_name, requirements)
    assert domain == "cherish_finance"

    # 2. Run Autonomous 12-Stage Lifecycle
    project_dir = tmp_path / "cherish_workspace"
    report = await autonomous_workflow.execute_project_lifecycle(
        goal_id="g-cherish-999",
        project_name=project_name,
        requirements_prompt=requirements,
        project_dir=str(project_dir),
        require_approval=False,
    )

    # 3. Check Generated Deliverables (Complete Multi-Page Suite)
    assert "src/models.py" in report.created_files
    assert "src/app.py" in report.created_files
    assert "src/static/index.html" in report.created_files
    assert "src/static/expenses.html" in report.created_files
    assert "src/static/sales.html" in report.created_files
    assert "src/static/analytics.html" in report.created_files
    assert "src/static/vendors.html" in report.created_files
    assert "src/static/reports.html" in report.created_files
    assert "src/static/settings.html" in report.created_files
    assert "src/static/login.html" in report.created_files
    assert "src/static/styles.css" in report.created_files
    assert "src/static/shared.js" in report.created_files
    assert "tests/test_service.py" in report.created_files

    # 4. Inspect code content on disk (Birch & Kit & Wren)
    models_content = (project_dir / "src/models.py").read_text(encoding="utf-8")
    assert "CherishFinanceDatabase" in models_content
    assert "Expense" in models_content
    assert "Sale" in models_content
    assert "Suvarna" in models_content
    assert "Artist Katta" in models_content
    assert "105216" in models_content or "7829" in models_content

    app_content = (project_dir / "src/app.py").read_text(encoding="utf-8")
    assert "/api/finance/kpi" in app_content
    assert "/api/expenses" in app_content
    assert "/api/sales" in app_content
    assert "/api/ai/ask" in app_content

    html_content = (project_dir / "src/static/index.html").read_text(encoding="utf-8")
    assert "The Cherish & Co" in html_content
    assert "Operating Surplus" in html_content
    assert "expenses.html" in html_content
    assert "sales.html" in html_content
    assert "analytics.html" in html_content

    expenses_content = (project_dir / "src/static/expenses.html").read_text(encoding="utf-8")
    assert "Expense Management" in expenses_content
    assert "index.html" in expenses_content
    assert "sales.html" in expenses_content

    analytics_content = (project_dir / "src/static/analytics.html").read_text(encoding="utf-8")
    assert "Financial Analytics" in analytics_content
    assert "Monthly Sales vs Expenses" in analytics_content

    # 5. Finch's QA execution passed with zero errors
    assert report.tests_passed is True
    assert report.code_review_status == "APPROVED"
    assert report.security_audit["is_secure"] is True
