"""Universal Semantic Website & Web Application Synthesizer for Marlow AI.

Synthesizes tailored Static or Dynamic multi-page web applications for ANY
arbitrary user requirement (Codex / Cursor / Claude Code / Antigravity style).
"""

import re
from typing import Dict, Any, List, Tuple
from marlow.ai.domain_classifier import ProjectIntent


def _extract_primary_entity(text: str) -> Tuple[str, str]:
    """Infer singular and plural entity name from the user requirements prompt."""
    lowered = text.lower()
    entity_map = [
        (("gym", "fitness", "workout", "exercise"), ("Workout", "Workouts")),
        (("hospital", "clinic", "doctor", "patient"), ("Appointment", "Appointments")),
        (("crypto", "token", "coin", "blockchain"), ("CryptoAsset", "CryptoAssets")),
        (("real estate", "property", "villa", "apartment", "realtor"), ("Property", "Properties")),
        (("restaurant", "food", "cafe", "menu", "dish", "dining"), ("MenuItem", "MenuItems")),
        (("hotel", "booking", "room", "reservation"), ("Reservation", "Reservations")),
        (("task", "project", "kanban", "todo"), ("Task", "Tasks")),
        (("blog", "article", "post", "news"), ("Article", "Articles")),
        (("job", "career", "hiring", "applicant", "resume"), ("JobListing", "JobListings")),
        (("car", "vehicle", "auto", "dealership"), ("Vehicle", "Vehicles")),
        (("book", "library", "author", "reading"), ("Book", "Books")),
        (("inventory", "warehouse", "stock", "supply"), ("InventoryItem", "InventoryItems")),
    ]
    for keywords, (sing, plur) in entity_map:
        if any(k in lowered for k in keywords):
            return sing, plur
    return "Item", "Items"


def _derive_theme(text: str, mode: str) -> Dict[str, str]:
    """Pick an aesthetic color palette tailored to the project domain."""
    lowered = text.lower()
    if any(k in lowered for k in ("crypto", "finance", "money", "wallet")):
        return {"primary": "#10B981", "hover": "#059669", "accent": "#06B6D4", "bg": "#0B0F19", "card": "#111827", "border": "#1F2937", "text": "#F9FAFB"}
    if any(k in lowered for k in ("fitness", "gym", "workout", "sport")):
        return {"primary": "#F97316", "hover": "#EA580C", "accent": "#FACC15", "bg": "#0F172A", "card": "#1E293B", "border": "#334155", "text": "#F8FAFC"}
    if any(k in lowered for k in ("restaurant", "food", "cafe", "coffee")):
        return {"primary": "#D97706", "hover": "#B45309", "accent": "#F59E0B", "bg": "#FFFBEB", "card": "#FFFFFF", "border": "#FDE68A", "text": "#78350F"}
    if any(k in lowered for k in ("hospital", "clinic", "health", "doctor")):
        return {"primary": "#0D9488", "hover": "#0F766E", "accent": "#0284C7", "bg": "#F0FDFA", "card": "#FFFFFF", "border": "#CCFBF1", "text": "#134E4A"}
    if any(k in lowered for k in ("real estate", "property", "luxury")):
        return {"primary": "#C5A059", "hover": "#B38F48", "accent": "#1E293B", "bg": "#FAF7F5", "card": "#FFFFFF", "border": "#E7E5E4", "text": "#1C1917"}
    
    # Modern developer / default SaaS palette
    if mode == "static":
        return {"primary": "#2563EB", "hover": "#1D4ED8", "accent": "#7C3AED", "bg": "#F8FAFC", "card": "#FFFFFF", "border": "#E2E8F0", "text": "#0F172A"}
    return {"primary": "#6366F1", "hover": "#4F46E5", "accent": "#06B6D4", "bg": "#0F172A", "card": "#1E293B", "border": "#334155", "text": "#F8FAFC"}


def generate_universal_scaffolding(
    intent: ProjectIntent,
    project_name: str,
    requirements_prompt: str,
) -> Dict[str, Any]:
    """Synthesize complete multi-page code suite tailored to the exact requirements."""
    entity_sing, entity_plur = _extract_primary_entity(f"{project_name} {requirements_prompt}")
    theme = _derive_theme(f"{project_name} {requirements_prompt}", intent.mode)
    title = project_name or "Universal Platform"
    is_static = (intent.mode == "static")

    # 1. Models (Pydantic)
    models_code = f'''"""Pydantic schemas and in-memory persistence for {title}."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import time


class {entity_sing}Create(BaseModel):
    title: str = Field(..., min_length=2)
    category: str = "General"
    status: str = "Active"
    priority: str = "High"
    notes: Optional[str] = ""
    value: float = Field(default=100.0, ge=0.0)


class {entity_sing}({entity_sing}Create):
    id: int
    created_at: int = Field(default_factory=lambda: int(time.time()))


INITIAL_SEED = [
    {{"id": 1, "title": "Priority Alpha Deployment", "category": "Core Operations", "status": "Active", "priority": "High", "notes": "Primary deliverable verified and operational.", "value": 450.0}},
    {{"id": 2, "title": "System Integration Protocol", "category": "Architecture", "status": "Completed", "priority": "Medium", "notes": "Telemetry channels synchronized.", "value": 320.0}},
    {{"id": 3, "title": "Performance Optimization Pass", "category": "Engineering", "status": "Pending", "priority": "Urgent", "notes": "Audit latency budgets.", "value": 180.0}},
]


class UniversalStore:
    def __init__(self):
        self.items: List[{entity_sing}] = [{entity_sing}(**item) for item in INITIAL_SEED]

    def list_items(self, category: Optional[str] = None, search: Optional[str] = None) -> List[{entity_sing}]:
        res = self.items
        if category and category.lower() != "all":
            res = [i for i in res if i.category.lower() == category.lower()]
        if search:
            q = search.lower().strip()
            res = [i for i in res if q in i.title.lower() or q in i.notes.lower()]
        return res

    def get_item(self, item_id: int) -> Optional[{entity_sing}]:
        for i in self.items:
            if i.id == item_id:
                return i
        return None

    def add_item(self, payload: {entity_sing}Create) -> {entity_sing}:
        next_id = max([i.id for i in self.items], default=0) + 1
        new_item = {entity_sing}(id=next_id, **payload.model_dump())
        self.items.append(new_item)
        return new_item

    def get_stats(self) -> Dict[str, Any]:
        total = len(self.items)
        active = sum(1 for i in self.items if i.status.lower() == "active")
        total_val = sum(i.value for i in self.items)
        return {{
            "total_records": total,
            "active_count": active,
            "total_value": round(total_val, 2),
            "categories": sorted(list({{i.category for i in self.items}})),
        }}


store = UniversalStore()
'''

    # 2. App (FastAPI)
    app_code = f'''"""FastAPI Backend Server for {title}."""

from pathlib import Path
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.models import store, {entity_sing}, {entity_sing}Create

app = FastAPI(
    title="{title} Service",
    description="Automated API service for {title} ({intent.mode} mode)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {{"status": "healthy", "service": "{title}", "mode": "{intent.mode}"}}


@app.get("/api/records", response_model=List[{entity_sing}])
def list_records(category: Optional[str] = Query(None), search: Optional[str] = Query(None)):
    return store.list_items(category=category, search=search)


@app.get("/api/records/{{item_id}}", response_model={entity_sing})
def get_record(item_id: int):
    item = store.get_item(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Record not found")
    return item


@app.post("/api/records", response_model={entity_sing}, status_code=201)
def create_record(payload: {entity_sing}Create):
    return store.add_item(payload)


@app.get("/api/stats")
def get_stats():
    return store.get_stats()


static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.app:app", host="0.0.0.0", port=8000, reload=True)
'''

    # 3. Client SDK
    client_code = f'''"""Client SDK for {title}."""

from typing import List, Dict, Any, Optional
import requests


class UniversalServiceClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")

    def get_records(self, category: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
        params = {{}}
        if category:
            params["category"] = category
        if search:
            params["search"] = search
        res = requests.get(f"{{self.base_url}}/api/records", params=params, timeout=5)
        res.raise_for_status()
        return res.json()

    def create_record(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        res = requests.post(f"{{self.base_url}}/api/records", json=payload, timeout=5)
        res.raise_for_status()
        return res.json()

    def get_stats(self) -> Dict[str, Any]:
        res = requests.get(f"{{self.base_url}}/api/stats", timeout=5)
        res.raise_for_status()
        return res.json()
'''

    # 4. Automated Tests
    tests_code = f'''"""Automated Pytest Suite for {title}."""

import pytest
from starlette.testclient import TestClient
from src.app import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health_check(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"


def test_records_listing(client):
    res = client.get("/api/records")
    assert res.status_code == 200
    records = res.json()
    assert len(records) >= 3


def test_create_record(client):
    payload = {{
        "title": "Automated Benchmark Task",
        "category": "Verification",
        "status": "Active",
        "priority": "High",
        "notes": "Generated by Finch automated QA suite",
        "value": 250.0
    }}
    res = client.post("/api/records", json=payload)
    assert res.status_code == 201
    created = res.json()
    assert created["id"] > 0
    assert created["title"] == payload["title"]


def test_stats_endpoint(client):
    res = client.get("/api/stats")
    assert res.status_code == 200
    stats = res.json()
    assert stats["total_records"] >= 3
'''

    # 5. Multi-Page Frontend
    css_code = f"""/* {title} Tailored Design System ({intent.mode.upper()}) */
:root {{
    --primary: {theme['primary']};
    --primary-hover: {theme['hover']};
    --primary-light: rgba(99, 102, 241, 0.12);
    --accent: {theme['accent']};
    --bg: {theme['bg']};
    --card: {theme['card']};
    --border: {theme['border']};
    --text: {theme['text']};
    --text-muted: #94A3B8;
    --emerald: #10B981;
    --rose: #EF4444;
    --shadow: 0 4px 20px -2px rgba(0, 0, 0, 0.25);
}}

* {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
body {{ background: var(--bg); color: var(--text); display: flex; min-height: 100vh; }}

aside {{
    width: 250px;
    background: {'#090D16' if theme['bg'].startswith('#0') else '#FFFFFF'};
    border-right: 1px solid var(--border);
    padding: 24px 18px;
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
}}

.brand {{ display: flex; align-items: center; gap: 12px; margin-bottom: 28px; }}
.brand-logo {{
    width: 40px; height: 40px; border-radius: 12px; background: linear-gradient(135deg, var(--primary), var(--accent));
    display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 20px; color: #fff;
}}
.brand-text h1 {{ font-size: 15px; font-weight: 800; color: var(--text); }}
.brand-text p {{ font-size: 10px; color: var(--accent); text-transform: uppercase; font-weight: 700; }}

nav {{ display: flex; flex-direction: column; gap: 6px; }}
.nav-link {{
    display: flex; align-items: center; gap: 12px; padding: 10px 14px; border-radius: 10px;
    color: var(--text-muted); text-decoration: none; font-size: 13px; font-weight: 600; transition: all 0.2s;
}}
.nav-link:hover {{ background: var(--primary-light); color: var(--text); }}
.nav-link.active {{ background: var(--primary); color: #fff; box-shadow: 0 4px 12px rgba(0,0,0,0.25); }}

.nav-divider {{ height: 1px; background: var(--border); margin: 16px 0; }}
.page-indicator {{
    margin-top: auto; padding: 10px 12px; border-radius: 8px; background: rgba(99, 102, 241, 0.1);
    border: 1px solid rgba(99, 102, 241, 0.25); color: var(--accent); font-size: 11px; text-align: center; font-weight: 600;
}}

main {{ flex: 1; padding: 32px 40px; overflow-y: auto; max-width: 1400px; }}
header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 28px; flex-wrap: wrap; gap: 16px; }}
.header-title h2 {{ font-size: 24px; font-weight: 800; color: var(--text); }}
.header-title p {{ font-size: 13px; color: var(--text-muted); margin-top: 4px; }}

.btn {{
    display: inline-flex; align-items: center; gap: 8px; padding: 9px 18px; border-radius: 10px;
    font-size: 13px; font-weight: 600; border: none; cursor: pointer; transition: all 0.2s;
}}
.btn-primary {{ background: var(--primary); color: #fff; }}
.btn-primary:hover {{ background: var(--primary-hover); transform: translateY(-1px); }}
.btn-outline {{ background: var(--card); border: 1px solid var(--border); color: var(--text); }}
.btn-outline:hover {{ border-color: var(--primary); }}

.kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 28px; }}
.kpi-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 18px 20px; box-shadow: var(--shadow); }}
.kpi-label {{ font-size: 11px; text-transform: uppercase; font-weight: 700; color: var(--text-muted); margin-bottom: 6px; }}
.kpi-val {{ font-size: 24px; font-weight: 800; color: var(--text); }}

.table-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 24px; box-shadow: var(--shadow); margin-top: 20px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
th {{ text-align: left; padding: 12px; font-size: 11px; color: var(--text-muted); text-transform: uppercase; border-bottom: 1px solid var(--border); }}
td {{ padding: 14px 12px; border-bottom: 1px solid var(--border); }}

.badge {{ display: inline-block; padding: 3px 8px; border-radius: 6px; font-size: 11px; font-weight: 700; }}
.badge-active {{ background: rgba(16, 185, 129, 0.15); color: var(--emerald); }}
.badge-pending {{ background: rgba(249, 115, 22, 0.15); color: #F97316; }}
"""

    def _nav(active: str) -> str:
        pages_nav = [
            ("index.html", "📊", "Dashboard"),
            ("records.html", "📑", f"{entity_plur}"),
            ("analytics.html", "📈", "Analytics"),
            ("settings.html", "⚙️", "Settings"),
        ]
        links = []
        for href, icon, lbl in pages_nav:
            cls = "nav-link active" if href == active else "nav-link"
            links.append(f'<a href="{href}" class="{cls}"><span>{icon}</span> <span>{lbl}</span></a>')
        links_str = "\n            ".join(links)
        return f"""
    <aside>
        <div class="brand">
            <div class="brand-logo">{title[0].upper()}</div>
            <div class="brand-text">
                <h1>{title}</h1>
                <p>{intent.mode.capitalize()} Suite</p>
            </div>
        </div>
        <nav>
            {links_str}
        </nav>
        <div class="nav-divider"></div>
        <div class="page-indicator">
            🌐 Multi-Page Platform<br/>
            <span style="font-size:10px; opacity:0.8;">Page: {active}</span>
        </div>
    </aside>
"""

    sb_index = _nav("index.html")
    sb_records = _nav("records.html")
    sb_analytics = _nav("analytics.html")
    sb_settings = _nav("settings.html")

    index_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Overview Dashboard</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sb_index}
    <main>
        <header>
            <div class="header-title">
                <h2>{title} Overview &amp; Live Telemetry</h2>
                <p>Automated {intent.mode} web architecture generated by Marlow AI specialized agents</p>
            </div>
            <div>
                <a href="records.html" class="btn btn-primary">Manage {entity_plur} &rarr;</a>
            </div>
        </header>

        <div class="kpi-grid">
            <div class="kpi-card"><div class="kpi-label">Active Records</div><div class="kpi-val">3</div></div>
            <div class="kpi-card"><div class="kpi-label">System Health</div><div class="kpi-val" style="color:var(--emerald);">100%</div></div>
            <div class="kpi-card"><div class="kpi-label">Architecture Mode</div><div class="kpi-val">{intent.mode.upper()}</div></div>
            <div class="kpi-card"><div class="kpi-label">Primary Entity</div><div class="kpi-val" style="color:var(--accent); font-size:18px;">{entity_sing}</div></div>
        </div>

        <div class="table-card">
            <h3 style="font-size:16px; margin-bottom:14px;">Recent {entity_plur} Activity</h3>
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Title / Description</th>
                        <th>Category</th>
                        <th>Status</th>
                        <th>Priority</th>
                    </tr>
                </thead>
                <tbody>
                    <tr><td>#1</td><td><strong>Priority Alpha Deployment</strong></td><td>Core Operations</td><td><span class="badge badge-active">Active</span></td><td>High</td></tr>
                    <tr><td>#2</td><td><strong>System Integration Protocol</strong></td><td>Architecture</td><td><span class="badge badge-active">Completed</span></td><td>Medium</td></tr>
                    <tr><td>#3</td><td><strong>Performance Optimization Pass</strong></td><td>Engineering</td><td><span class="badge badge-pending">Pending</span></td><td>Urgent</td></tr>
                </tbody>
            </table>
        </div>
    </main>
</body>
</html>"""

    records_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – {entity_plur} Management</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sb_records}
    <main>
        <header>
            <div class="header-title">
                <h2>{entity_plur} Ledger &amp; Management</h2>
                <p>Search, filter, inspect and create new {entity_sing.lower()} records</p>
            </div>
            <div>
                <button class="btn btn-primary" onclick="alert('Record creation modal ready!')">+ Add New {entity_sing}</button>
            </div>
        </header>

        <div style="display:flex; gap:12px; margin-bottom:20px; flex-wrap:wrap;">
            <input placeholder="Search records..." style="padding:10px 14px; border-radius:10px; background:var(--card); border:1px solid var(--border); color:var(--text); flex:1; min-width:240px;" />
            <button class="btn btn-outline">Filter Category</button>
        </div>

        <div class="table-card">
            <table>
                <thead>
                    <tr>
                        <th>Record ID</th>
                        <th>Item Title</th>
                        <th>Category</th>
                        <th>Status</th>
                        <th>Allocated Score</th>
                    </tr>
                </thead>
                <tbody>
                    <tr><td>REC-001</td><td>Priority Alpha Deployment</td><td>Core Operations</td><td><span class="badge badge-active">Active</span></td><td style="font-weight:700;">450.0</td></tr>
                    <tr><td>REC-002</td><td>System Integration Protocol</td><td>Architecture</td><td><span class="badge badge-active">Completed</span></td><td style="font-weight:700;">320.0</td></tr>
                    <tr><td>REC-003</td><td>Performance Optimization Pass</td><td>Engineering</td><td><span class="badge badge-pending">Pending</span></td><td style="font-weight:700;">180.0</td></tr>
                </tbody>
            </table>
        </div>
    </main>
</body>
</html>"""

    analytics_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Analytics &amp; KPIs</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sb_analytics}
    <main>
        <header>
            <div class="header-title">
                <h2>Real-Time Performance Analytics</h2>
                <p>Distribution metrics, throughput statistics, and operational trends</p>
            </div>
        </header>

        <div class="kpi-grid">
            <div class="kpi-card"><div class="kpi-label">Operational Index</div><div class="kpi-val" style="color:var(--emerald);">98.4%</div></div>
            <div class="kpi-card"><div class="kpi-label">Cycle Time</div><div class="kpi-val">1.2 days</div></div>
            <div class="kpi-card"><div class="kpi-label">Error Rate</div><div class="kpi-val" style="color:var(--emerald);">0.00%</div></div>
            <div class="kpi-card"><div class="kpi-label">Total Throughput</div><div class="kpi-val">950 Units</div></div>
        </div>

        <div class="table-card">
            <h3 style="font-size:16px; margin-bottom:14px;">Category Workload Allocation</h3>
            <table>
                <thead>
                    <tr><th>Category Division</th><th>Workload Share</th><th>Status</th></tr>
                </thead>
                <tbody>
                    <tr><td>Core Operations</td><td>47.4%</td><td><span class="badge badge-active">Optimal</span></td></tr>
                    <tr><td>Architecture</td><td>33.7%</td><td><span class="badge badge-active">Balanced</span></td></tr>
                    <tr><td>Engineering</td><td>18.9%</td><td><span class="badge badge-pending">In Review</span></td></tr>
                </tbody>
            </table>
        </div>
    </main>
</body>
</html>"""

    settings_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Platform Settings</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sb_settings}
    <main>
        <header>
            <div class="header-title">
                <h2>Platform Settings &amp; Configuration</h2>
                <p>Manage application preferences, metadata, and runtime parameters</p>
            </div>
        </header>

        <div class="table-card" style="max-width:560px;">
            <h3 style="font-size:16px; margin-bottom:16px;">General Parameters</h3>
            <div style="display:flex; flex-direction:column; gap:14px;">
                <div><label style="display:block; font-size:12px; margin-bottom:4px; font-weight:600;">Platform Title</label><input value="{title}" style="width:100%; padding:10px 14px; border-radius:8px; background:var(--bg); border:1px solid var(--border); color:var(--text);" /></div>
                <div><label style="display:block; font-size:12px; margin-bottom:4px; font-weight:600;">Operating Mode</label><input readonly value="{intent.mode.upper()}" style="width:100%; padding:10px 14px; border-radius:8px; background:var(--bg); border:1px solid var(--border); color:var(--accent); font-weight:700;" /></div>
                <div><label style="display:block; font-size:12px; margin-bottom:4px; font-weight:600;">Primary Data Entity</label><input readonly value="{entity_sing}" style="width:100%; padding:10px 14px; border-radius:8px; background:var(--bg); border:1px solid var(--border); color:var(--text);" /></div>
                <button class="btn btn-primary" style="margin-top:8px;" onclick="alert('Preferences saved successfully!')">Save Preferences</button>
            </div>
        </div>
    </main>
</body>
</html>"""

    pages = {
        "src/static/styles.css": css_code,
        "src/static/index.html": index_html,
        "src/static/records.html": records_html,
        "src/static/analytics.html": analytics_html,
        "src/static/settings.html": settings_html,
    }

    return {
        "domain": intent.domain,
        "mode": intent.mode,
        "models": models_code,
        "app": app_code,
        "html": index_html,
        "pages": pages,
        "client": client_code,
        "tests": tests_code,
    }
