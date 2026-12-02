# Architecture RFC-001: Student Management System

## 1. System Topology
- Interactive web frontend served via FastAPI (`src/static/index.html`).
- Core backend framework: FastAPI (`src/app.py`) with async-ready REST handlers.
- Data layer: Validated Pydantic repository store (`src/models.py`).

## 2. Directory Layout
- `src/static/index.html`: Exact interactive application UI for Student Management System.
- `src/models.py`: Data entities and Pydantic schemas.
- `src/app.py`: FastAPI server routes and static frontend host.
- `src/api_client.py`: Client SDK.
- `tests/test_service.py`: Automated pytest verification suite.

## 3. Architect Signoff
- Lead Architect: Alder
- Handing off to Wren (Designer) & Kit (Developer).
