# Architecture RFC-001: Student Management System

## 1. System Topology & Architecture Mode
- Architecture Mode: **Dynamic Full-Stack Web Application**
- Domain Archetype: `student_portal`
- Frontend Topology: Responsive Multi-Page Suite (`src/static/`)
- Backend Runtime: FastAPI async server (`src/app.py`) with static host & API routes
- Data & State: Validated Pydantic models & persistence store (`src/models.py`)

## 2. Directory Layout & Multi-Page Deliverables
- `src/static/styles.css`: Dedicated application view.
- `src/static/portal.js`: Dedicated application view.
- `src/static/index.html`: Dedicated application view.
- `src/static/students.html`: Dedicated application view.
- `src/static/courses.html`: Dedicated application view.
- `src/static/attendance.html`: Dedicated application view.
- `src/static/grades.html`: Dedicated application view.
- `src/models.py`: Data entities, Pydantic schemas and in-memory store.
- `src/app.py`: FastAPI server routes, REST endpoints, and static preview host.
- `src/api_client.py`: Client SDK.
- `tests/test_service.py`: Automated pytest verification suite.

## 3. Engineering Team Hand-Off
- Lead Architect: Alder
- Engineering Execution: Birch (Data), Kit (Backend), Fern & Wren (Frontend/UI), Finch (QA).
