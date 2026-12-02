"""Tests for MARLOW AI's Universal Multi-Domain & Static/Dynamic Architecture Synthesizer."""

from pathlib import Path
import pytest
from marlow.ai.workflow import autonomous_workflow
from marlow.ai.domain_classifier import classify_project_intent, detect_project_domain


@pytest.mark.asyncio
async def test_static_portfolio_website_generation(tmp_path: Path):
    """Verify that a request for a static portfolio generates a multi-page static website."""
    project_name = "Vance Photography"
    prompt = "Build a static portfolio website for an editorial and architectural photographer with gallery, about me, packages, and contact booking."

    # 1. Classifier verifies static mode
    intent = classify_project_intent(project_name, prompt)
    assert intent.mode == "static"
    assert intent.domain == "portfolio_static"

    # 2. Autonomous Multi-Agent Lifecycle
    project_dir = tmp_path / "portfolio_ws"
    report = await autonomous_workflow.execute_project_lifecycle(
        goal_id="g-static-01",
        project_name=project_name,
        requirements_prompt=prompt,
        project_dir=str(project_dir),
        require_approval=False,
    )

    # 3. Check created files
    assert report.website_mode == "static"
    assert "src/static/index.html" in report.created_files
    assert "src/static/about.html" in report.created_files
    assert "src/static/portfolio.html" in report.created_files
    assert "src/static/services.html" in report.created_files
    assert "src/static/contact.html" in report.created_files
    assert "src/static/styles.css" in report.created_files
    assert report.tests_passed is True


@pytest.mark.asyncio
async def test_dynamic_ecommerce_website_generation(tmp_path: Path):
    """Verify that a request for an e-commerce website builds a dynamic full-stack store."""
    project_name = "UrbanKicks Sneaker Store"
    prompt = "Build a dynamic e-commerce website with product catalog, shopping cart, orders tracking, and inventory management."

    intent = classify_project_intent(project_name, prompt)
    assert intent.mode == "dynamic"
    assert intent.domain == "ecommerce"

    project_dir = tmp_path / "ecom_ws"
    report = await autonomous_workflow.execute_project_lifecycle(
        goal_id="g-ecom-02",
        project_name=project_name,
        requirements_prompt=prompt,
        project_dir=str(project_dir),
        require_approval=False,
    )

    assert report.website_mode == "dynamic"
    assert "src/models.py" in report.created_files
    assert "src/app.py" in report.created_files
    assert "src/static/index.html" in report.created_files
    assert "src/static/products.html" in report.created_files
    assert "src/static/cart.html" in report.created_files
    assert "src/static/orders.html" in report.created_files
    assert "src/static/admin.html" in report.created_files
    assert report.tests_passed is True

    # Check model contents
    models_txt = (project_dir / "src/models.py").read_text(encoding="utf-8")
    assert "Product" in models_txt
    assert "Order" in models_txt


@pytest.mark.asyncio
async def test_dynamic_student_portal_generation(tmp_path: Path):
    """Verify that a student management request generates an academic portal suite."""
    project_name = "Stanford Scholar Portal"
    prompt = "Build a student management system with courses, attendance ledger, examination grades, and student directory."

    intent = classify_project_intent(project_name, prompt)
    assert intent.domain == "student_portal"

    project_dir = tmp_path / "student_ws"
    report = await autonomous_workflow.execute_project_lifecycle(
        goal_id="g-student-03",
        project_name=project_name,
        requirements_prompt=prompt,
        project_dir=str(project_dir),
        require_approval=False,
    )

    assert "src/static/students.html" in report.created_files
    assert "src/static/courses.html" in report.created_files
    assert "src/static/attendance.html" in report.created_files
    assert "src/static/grades.html" in report.created_files
    assert report.tests_passed is True


@pytest.mark.asyncio
async def test_universal_custom_prompt_generation(tmp_path: Path):
    """Verify that an arbitrary custom requirement (like a Gym Fitness Tracker) synthesizes tailored code."""
    project_name = "IronPulse Fitness"
    prompt = "Create a fitness gym workout tracker with exercises, workout logs, and performance statistics."

    project_dir = tmp_path / "custom_ws"
    report = await autonomous_workflow.execute_project_lifecycle(
        goal_id="g-custom-04",
        project_name=project_name,
        requirements_prompt=prompt,
        project_dir=str(project_dir),
        require_approval=False,
    )

    assert "src/models.py" in report.created_files
    assert "src/app.py" in report.created_files
    assert "src/static/index.html" in report.created_files
    assert "src/static/records.html" in report.created_files
    assert "src/static/analytics.html" in report.created_files
    assert report.tests_passed is True

    # Check generated entity
    models_txt = (project_dir / "src/models.py").read_text(encoding="utf-8")
    assert "Workout" in models_txt
