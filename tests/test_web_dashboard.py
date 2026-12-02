"""Test Phase 9: React & TypeScript Control Center Dashboard Integration."""

from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from marlow.server.app import app


@pytest.fixture
def client():
    return TestClient(app)


def test_web_dist_files_exist():
    """Verify React Vite production build artifacts exist."""
    dist_dir = Path("marlow/web/dist")
    assert dist_dir.exists(), "marlow/web/dist does not exist. Run 'npm run build' in marlow/web."
    index_file = dist_dir / "index.html"
    assert index_file.exists(), "marlow/web/dist/index.html not found."

    html_content = index_file.read_text(encoding="utf-8")
    assert "MARLOW AI - Control Center" in html_content
    assert "<div id=\"root\"></div>" in html_content


def test_fastapi_serves_dashboard(client):
    """Verify FastAPI root route delivers the compiled Control Center React application."""
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers.get("content-type", "")
    assert "MARLOW AI - Control Center" in res.text


def test_api_routes_unaffected_by_static_mount(client):
    """Verify API endpoints still function alongside static frontend mount."""
    health_res = client.get("/health")
    assert health_res.status_code == 200
    assert health_res.json()["status"] == "ok"

    snapshot_res = client.get("/api/snapshot")
    assert snapshot_res.status_code == 200
    data = snapshot_res.json()
    assert len(data["payload"]["agents"]) == 18
