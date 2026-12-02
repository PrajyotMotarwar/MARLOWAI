"""Student & University Academic Portal Multi-Page Suite Generator for Marlow AI."""

from typing import Dict, Any


def get_student_models() -> str:
    return '''"""Pydantic entities and repository for Student Management Portal."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import time


class StudentCreate(BaseModel):
    name: str = Field(..., min_length=2)
    email: str
    department: str = "Computer Science"
    semester: int = Field(default=4, ge=1, le=8)
    roll_number: str
    gpa: float = Field(default=3.75, ge=0.0, le=4.0)
    attendance_rate: float = Field(default=92.5, ge=0.0, le=100.0)


class Student(StudentCreate):
    id: int
    created_at: int = Field(default_factory=lambda: int(time.time()))


class Course(BaseModel):
    id: str
    name: str
    instructor: str
    credits: int
    schedule: str
    enrolled_count: int = 34


INITIAL_STUDENTS = [
    {"id": 1, "name": "Aarav Sharma", "email": "aarav.s@univ.edu", "department": "Computer Science", "semester": 6, "roll_number": "CS-2022-042", "gpa": 3.88, "attendance_rate": 96.0},
    {"id": 2, "name": "Priya Nair", "email": "priya.n@univ.edu", "department": "Data Science", "semester": 4, "roll_number": "DS-2023-018", "gpa": 3.92, "attendance_rate": 94.5},
    {"id": 3, "name": "Rohan Deshmukh", "email": "rohan.d@univ.edu", "department": "Computer Science", "semester": 6, "roll_number": "CS-2022-089", "gpa": 3.45, "attendance_rate": 88.0},
    {"id": 4, "name": "Ananya Roy", "email": "ananya.r@univ.edu", "department": "Artificial Intelligence", "semester": 2, "roll_number": "AI-2024-005", "gpa": 3.79, "attendance_rate": 97.2},
    {"id": 5, "name": "Devansh Patel", "email": "devansh.p@univ.edu", "department": "Information Tech", "semester": 4, "roll_number": "IT-2023-031", "gpa": 3.62, "attendance_rate": 91.0},
]

INITIAL_COURSES = [
    {"id": "CS-301", "name": "Distributed Systems & Cloud Architecture", "instructor": "Dr. Sarah Lin", "credits": 4, "schedule": "Mon / Wed 10:00 AM", "enrolled_count": 48},
    {"id": "AI-204", "name": "Deep Learning & Neural Networks", "instructor": "Prof. K. Subramanian", "credits": 4, "schedule": "Tue / Thu 02:00 PM", "enrolled_count": 52},
    {"id": "DS-202", "name": "Data Structures & Algorithms in Rust", "instructor": "Dr. Elena Rostova", "credits": 4, "schedule": "Mon / Fri 11:30 AM", "enrolled_count": 65},
    {"id": "DB-105", "name": "PostgreSQL & Database Internals", "instructor": "Prof. Marcus Vance", "credits": 3, "schedule": "Wed / Fri 03:00 PM", "enrolled_count": 41},
]


class StudentDatabase:
    def __init__(self):
        self.students: List[Student] = [Student(**s) for s in INITIAL_STUDENTS]
        self.courses: List[Course] = [Course(**c) for c in INITIAL_COURSES]

    def list_students(self, department: Optional[str] = None, search: Optional[str] = None) -> List[Student]:
        res = self.students
        if department and department.lower() != "all":
            res = [s for s in res if s.department.lower() == department.lower()]
        if search:
            q = search.lower().strip()
            res = [s for s in res if q in s.name.lower() or q in s.roll_number.lower()]
        return res

    def get_student(self, student_id: int) -> Optional[Student]:
        for s in self.students:
            if s.id == student_id:
                return s
        return None

    def add_student(self, payload: StudentCreate) -> Student:
        next_id = max([s.id for s in self.students], default=0) + 1
        new_stu = Student(id=next_id, **payload.model_dump())
        self.students.append(new_stu)
        return new_stu

    def list_courses(self) -> List[Course]:
        return self.courses

    def get_stats(self) -> Dict[str, Any]:
        total_students = len(self.students)
        avg_gpa = sum(s.gpa for s in self.students) / total_students if total_students else 0.0
        avg_att = sum(s.attendance_rate for s in self.students) / total_students if total_students else 0.0
        return {
            "total_students": total_students,
            "total_courses": len(self.courses),
            "average_gpa": round(avg_gpa, 2),
            "average_attendance": round(avg_att, 1),
            "departments": sorted(list({s.department for s in self.students})),
        }


db = StudentDatabase()
'''


def get_student_app(project_name: str) -> str:
    return f'''"""FastAPI Backend for {project_name} Academic Management Platform."""

from pathlib import Path
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.models import (
    db,
    Student,
    StudentCreate,
    Course,
)

app = FastAPI(
    title="{project_name} API",
    description="Academic management service for students, courses, attendance, and transcripts",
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
    return {{"status": "healthy", "service": "{project_name}", "version": "1.0.0"}}


@app.get("/api/students", response_model=List[Student])
def list_students(department: Optional[str] = Query(None), search: Optional[str] = Query(None)):
    return db.list_students(department=department, search=search)


@app.get("/api/students/{{student_id}}", response_model=Student)
def get_student(student_id: int):
    stu = db.get_student(student_id)
    if not stu:
        raise HTTPException(status_code=404, detail="Student not found")
    return stu


@app.post("/api/students", response_model=Student, status_code=201)
def add_student(payload: StudentCreate):
    return db.add_student(payload)


@app.get("/api/courses", response_model=List[Course])
def list_courses():
    return db.list_courses()


@app.get("/api/stats")
def get_stats():
    return db.get_stats()


static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.app:app", host="0.0.0.0", port=8000, reload=True)
'''


def get_student_client() -> str:
    return '''"""Python Client SDK for Student Management Portal."""

from typing import List, Dict, Any, Optional
import requests


class StudentPortalClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")

    def get_students(self, department: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
        params = {}
        if department:
            params["department"] = department
        if search:
            params["search"] = search
        res = requests.get(f"{self.base_url}/api/students", params=params, timeout=5)
        res.raise_for_status()
        return res.json()

    def get_student(self, student_id: int) -> Dict[str, Any]:
        res = requests.get(f"{self.base_url}/api/students/{student_id}", timeout=5)
        res.raise_for_status()
        return res.json()

    def add_student(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        res = requests.post(f"{self.base_url}/api/students", json=payload, timeout=5)
        res.raise_for_status()
        return res.json()

    def get_courses(self) -> List[Dict[str, Any]]:
        res = requests.get(f"{self.base_url}/api/courses", timeout=5)
        res.raise_for_status()
        return res.json()

    def get_stats(self) -> Dict[str, Any]:
        res = requests.get(f"{self.base_url}/api/stats", timeout=5)
        res.raise_for_status()
        return res.json()
'''


def get_student_tests() -> str:
    return '''"""Automated Pytest Suite for Student Portal."""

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


def test_students_listing_and_filtering(client):
    res = client.get("/api/students")
    assert res.status_code == 200
    students = res.json()
    assert len(students) >= 5

    # Filter by department
    cs_res = client.get("/api/students?department=Computer%20Science")
    assert cs_res.status_code == 200
    assert all(s["department"] == "Computer Science" for s in cs_res.json())


def test_add_student(client):
    payload = {
        "name": "Tanvi Joshi",
        "email": "tanvi.j@univ.edu",
        "department": "Artificial Intelligence",
        "semester": 3,
        "roll_number": "AI-2023-019",
        "gpa": 3.95,
        "attendance_rate": 98.0
    }
    res = client.post("/api/students", json=payload)
    assert res.status_code == 201
    created = res.json()
    assert created["id"] > 0
    assert created["name"] == payload["name"]


def test_courses_and_stats(client):
    courses_res = client.get("/api/courses")
    assert courses_res.status_code == 200
    courses = courses_res.json()
    assert len(courses) >= 4

    stats_res = client.get("/api/stats")
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert stats["total_students"] >= 5
    assert stats["average_gpa"] > 0.0
'''


def _render_sidebar(project_name: str, active_page: str) -> str:
    pages = [
        ("index.html", "🎓", "Dashboard", "Academic Overview"),
        ("students.html", "👥", "Students", "Student Directory & Enrollment"),
        ("courses.html", "📚", "Courses", "Course Catalog & Faculty"),
        ("attendance.html", "📅", "Attendance", "Daily Attendance Tracker"),
        ("grades.html", "📝", "Grades", "Transcripts & GPA Analytics"),
    ]
    links = []
    for href, icon, label, full_title in pages:
        cls = "nav-link active" if href == active_page else "nav-link"
        links.append(f'<a href="{href}" class="{cls}" title="{full_title}"><span>{icon}</span> <span>{label}</span></a>')
    links_html = "\n            ".join(links)

    return f"""
    <aside>
        <div class="brand">
            <div class="brand-logo">E</div>
            <div class="brand-text">
                <h1>{project_name}</h1>
                <p>University Portal</p>
            </div>
        </div>
        <nav>
            {links_html}
        </nav>
        <div class="nav-divider"></div>
        <div class="page-indicator">
            🌐 Academic Suite<br/>
            <span style="font-size:10px; opacity:0.8;">Page: {active_page}</span>
        </div>
    </aside>
"""


def get_student_css() -> str:
    return """/* Academic Management Portal Design System */
:root {
    --primary: #0284C7;
    --primary-hover: #0369A1;
    --primary-light: rgba(2, 132, 199, 0.1);
    --accent: #10B981;
    --bg: #F8FAFC;
    --card: #FFFFFF;
    --border: #E2E8F0;
    --text: #0F172A;
    --text-muted: #64748B;
    --emerald: #10B981;
    --rose: #EF4444;
    --amber: #F59E0B;
    --shadow: 0 4px 14px rgba(0, 0, 0, 0.05);
}

* { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
body { background: var(--bg); color: var(--text); display: flex; min-height: 100vh; }

aside {
    width: 250px;
    background: #0F172A;
    border-right: 1px solid #1E293B;
    padding: 24px 18px;
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
}

.brand { display: flex; align-items: center; gap: 12px; margin-bottom: 28px; }
.brand-logo {
    width: 40px; height: 40px; border-radius: 12px; background: linear-gradient(135deg, var(--primary), var(--accent));
    display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 20px; color: #fff;
}
.brand-text h1 { font-size: 15px; font-weight: 800; color: #fff; }
.brand-text p { font-size: 10px; color: var(--accent); text-transform: uppercase; font-weight: 700; }

nav { display: flex; flex-direction: column; gap: 6px; }
.nav-link {
    display: flex; align-items: center; gap: 12px; padding: 10px 14px; border-radius: 10px;
    color: #94A3B8; text-decoration: none; font-size: 13px; font-weight: 600; transition: all 0.2s;
}
.nav-link:hover { background: rgba(2, 132, 199, 0.15); color: #fff; }
.nav-link.active { background: var(--primary); color: #fff; box-shadow: 0 4px 12px rgba(2, 132, 199, 0.35); }

.nav-divider { height: 1px; background: #1E293B; margin: 16px 0; }
.page-indicator {
    margin-top: auto; padding: 10px 12px; border-radius: 8px; background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.25); color: var(--accent); font-size: 11px; text-align: center; font-weight: 600;
}

main { flex: 1; padding: 32px 40px; overflow-y: auto; max-width: 1400px; }
header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 28px; flex-wrap: wrap; gap: 16px; }
.header-title h2 { font-size: 24px; font-weight: 800; color: var(--text); }
.header-title p { font-size: 13px; color: var(--text-muted); margin-top: 4px; }

.btn {
    display: inline-flex; align-items: center; gap: 8px; padding: 9px 18px; border-radius: 10px;
    font-size: 13px; font-weight: 600; border: none; cursor: pointer; transition: all 0.2s;
}
.btn-primary { background: var(--primary); color: #fff; }
.btn-primary:hover { background: var(--primary-hover); transform: translateY(-1px); }
.btn-outline { background: #fff; border: 1px solid var(--border); color: var(--text); }
.btn-outline:hover { background: var(--primary-light); border-color: var(--primary); }

.kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 28px; }
.kpi-card { background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 18px 20px; box-shadow: var(--shadow); }
.kpi-label { font-size: 11px; text-transform: uppercase; font-weight: 700; color: var(--text-muted); margin-bottom: 6px; }
.kpi-val { font-size: 24px; font-weight: 800; color: var(--text); }

.table-card { background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 24px; box-shadow: var(--shadow); margin-top: 20px; }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th { text-align: left; padding: 12px; font-size: 11px; color: var(--text-muted); text-transform: uppercase; border-bottom: 2px solid var(--border); }
td { padding: 14px 12px; border-bottom: 1px solid var(--border); }

.badge { display: inline-block; padding: 3px 8px; border-radius: 6px; font-size: 11px; font-weight: 700; }
.badge-cs { background: #E0F2FE; color: #0284C7; }
.badge-ai { background: #EDE9FE; color: #7C3AED; }
.badge-ds { background: #ECFDF5; color: #059669; }

.modal-overlay {
    position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(15, 23, 42, 0.6);
    backdrop-filter: blur(4px); display: none; align-items: center; justify-content: center; z-index: 999;
}
.modal-overlay.active { display: flex; }
.modal { background: #fff; border: 1px solid var(--border); border-radius: 16px; padding: 28px; width: 480px; max-width: 90vw; box-shadow: 0 10px 25px rgba(0,0,0,0.15); }
"""


def get_student_js() -> str:
    return """// Client-Side Student Directory & Portal Store
const STORAGE_KEY = "marlow_student_portal_db";

const DEFAULT_STUDENTS = [
    { id: 1, name: "Aarav Sharma", email: "aarav.s@univ.edu", dept: "Computer Science", sem: 6, roll: "CS-2022-042", gpa: 3.88, att: 96.0 },
    { id: 2, name: "Priya Nair", email: "priya.n@univ.edu", dept: "Data Science", sem: 4, roll: "DS-2023-018", gpa: 3.92, att: 94.5 },
    { id: 3, name: "Rohan Deshmukh", email: "rohan.d@univ.edu", dept: "Computer Science", sem: 6, roll: "CS-2022-089", gpa: 3.45, att: 88.0 },
    { id: 4, name: "Ananya Roy", email: "ananya.r@univ.edu", dept: "Artificial Intelligence", sem: 2, roll: "AI-2024-005", gpa: 3.79, att: 97.2 },
    { id: 5, name: "Devansh Patel", email: "devansh.p@univ.edu", dept: "Information Tech", sem: 4, roll: "IT-2023-031", gpa: 3.62, att: 91.0 }
];

class PortalController {
    constructor() {
        this.students = JSON.parse(localStorage.getItem(STORAGE_KEY) || JSON.stringify(DEFAULT_STUDENTS));
    }

    save() {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(this.students));
    }

    addStudent(stu) {
        const nextId = Math.max(...this.students.map(s => s.id), 0) + 1;
        this.students.push({ id: nextId, ...stu });
        this.save();
    }
}

window.portal = new PortalController();
"""


def get_student_pages(project_name: str, requirements_prompt: str) -> Dict[str, str]:
    """Generate all 5 student academic portal pages + CSS + JS."""
    title = project_name or "EduPulse Academic Portal"
    sidebar_index = _render_sidebar(title, "index.html")
    sidebar_students = _render_sidebar(title, "students.html")
    sidebar_courses = _render_sidebar(title, "courses.html")
    sidebar_attendance = _render_sidebar(title, "attendance.html")
    sidebar_grades = _render_sidebar(title, "grades.html")

    index_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Academic Dashboard</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_index}
    <main>
        <header>
            <div class="header-title">
                <h2>Dean's Academic Overview &amp; Analytics</h2>
                <p>Real-time telemetry across enrollment, student performance, and lecture attendance</p>
            </div>
            <div>
                <a href="students.html" class="btn btn-primary">+ Register Student</a>
            </div>
        </header>

        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">Active Students</div>
                <div class="kpi-val" id="kpiTotalStudents">5</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Average Cumulative GPA</div>
                <div class="kpi-val" style="color:var(--primary);">3.73 / 4.0</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Lecture Attendance</div>
                <div class="kpi-val" style="color:var(--emerald);">93.3%</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Accredited Departments</div>
                <div class="kpi-val">4</div>
            </div>
        </div>

        <div class="table-card">
            <h3 style="font-size:16px; margin-bottom:14px;">Recent Academic Honors &amp; Top Scorers</h3>
            <table>
                <thead>
                    <tr>
                        <th>Roll Number</th>
                        <th>Student Name</th>
                        <th>Department</th>
                        <th>Semester</th>
                        <th>GPA</th>
                        <th>Attendance</th>
                    </tr>
                </thead>
                <tbody id="topStudentsBody"></tbody>
            </table>
        </div>
    </main>
    <script src="portal.js"></script>
    <script>
        function renderDashboard() {{
            const tbody = document.getElementById('topStudentsBody');
            tbody.innerHTML = window.portal.students.map(s => `
                <tr>
                    <td style="font-family:monospace; font-weight:700;">${{s.roll}}</td>
                    <td><strong>${{s.name}}</strong></td>
                    <td><span class="badge badge-cs">${{s.dept}}</span></td>
                    <td>Sem ${{s.sem}}</td>
                    <td style="font-weight:700; color:var(--primary);">${{s.gpa.toFixed(2)}}</td>
                    <td style="color:var(--emerald); font-weight:600;">${{s.att}}%</td>
                </tr>
            `).join('');
            document.getElementById('kpiTotalStudents').innerText = window.portal.students.length;
        }}
        renderDashboard();
    </script>
</body>
</html>"""

    students_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Student Directory</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_students}
    <main>
        <header>
            <div class="header-title">
                <h2>Student Information Directory</h2>
                <p>Search, filter, and register undergraduate and postgraduate scholars</p>
            </div>
            <div>
                <button class="btn btn-primary" onclick="openStudentModal()">+ Register New Student</button>
            </div>
        </header>

        <div style="display:flex; gap:12px; margin-bottom:20px; flex-wrap:wrap;">
            <input id="stuSearch" placeholder="Search by name or roll number..." style="padding:10px 14px; border-radius:10px; background:#fff; border:1px solid var(--border); flex:1; min-width:240px;" oninput="applyFilters()" />
            <select id="deptSelect" style="padding:10px 14px; border-radius:10px; background:#fff; border:1px solid var(--border);" onchange="applyFilters()">
                <option value="All">All Departments</option>
                <option value="Computer Science">Computer Science</option>
                <option value="Artificial Intelligence">Artificial Intelligence</option>
                <option value="Data Science">Data Science</option>
                <option value="Information Tech">Information Tech</option>
            </select>
        </div>

        <div class="table-card">
            <table>
                <thead>
                    <tr>
                        <th>Roll No</th>
                        <th>Student Name</th>
                        <th>Email</th>
                        <th>Department</th>
                        <th>Semester</th>
                        <th>GPA</th>
                    </tr>
                </thead>
                <tbody id="studentDirectoryBody"></tbody>
            </table>
        </div>

        <div id="studentModal" class="modal-overlay">
            <div class="modal">
                <h3 style="margin-bottom:16px;">Enroll New Student</h3>
                <div style="display:flex; flex-direction:column; gap:12px;">
                    <div><label style="display:block; font-size:12px; margin-bottom:4px;">Full Name</label><input id="newStuName" value="Kavya Sharma" style="width:100%; padding:8px 12px; border-radius:8px; border:1px solid var(--border);" /></div>
                    <div><label style="display:block; font-size:12px; margin-bottom:4px;">Email</label><input id="newStuEmail" value="kavya.s@univ.edu" style="width:100%; padding:8px 12px; border-radius:8px; border:1px solid var(--border);" /></div>
                    <div><label style="display:block; font-size:12px; margin-bottom:4px;">Roll Number</label><input id="newStuRoll" value="CS-2024-102" style="width:100%; padding:8px 12px; border-radius:8px; border:1px solid var(--border);" /></div>
                    <div><label style="display:block; font-size:12px; margin-bottom:4px;">Department</label><select id="newStuDept" style="width:100%; padding:8px 12px; border-radius:8px; border:1px solid var(--border);"><option>Computer Science</option><option>Artificial Intelligence</option><option>Data Science</option></select></div>
                    <div style="display:flex; gap:10px; margin-top:10px;">
                        <button class="btn btn-outline" style="flex:1;" onclick="document.getElementById('studentModal').classList.remove('active')">Cancel</button>
                        <button class="btn btn-primary" style="flex:1;" onclick="submitNewStudent()">Enroll Student</button>
                    </div>
                </div>
            </div>
        </div>
    </main>
    <script src="portal.js"></script>
    <script>
        function openStudentModal() {{
            document.getElementById('studentModal').classList.add('active');
        }}
        function submitNewStudent() {{
            const name = document.getElementById('newStuName').value;
            const email = document.getElementById('newStuEmail').value;
            const roll = document.getElementById('newStuRoll').value;
            const dept = document.getElementById('newStuDept').value;
            window.portal.addStudent({{ name, email, roll, dept, sem: 1, gpa: 3.80, att: 98.0 }});
            document.getElementById('studentModal').classList.remove('active');
            applyFilters();
            alert(`Student ${{name}} enrolled successfully!`);
        }}
        function applyFilters() {{
            const search = document.getElementById('stuSearch').value.toLowerCase();
            const dept = document.getElementById('deptSelect').value;
            const tbody = document.getElementById('studentDirectoryBody');
            const filtered = window.portal.students.filter(s => {{
                const matchesDept = (dept === 'All' || s.dept === dept);
                const matchesSearch = (s.name.toLowerCase().includes(search) || s.roll.toLowerCase().includes(search));
                return matchesDept && matchesSearch;
            }});
            tbody.innerHTML = filtered.map(s => `
                <tr>
                    <td style="font-family:monospace; font-weight:700;">${{s.roll}}</td>
                    <td><strong>${{s.name}}</strong></td>
                    <td style="color:var(--text-muted);">${{s.email}}</td>
                    <td><span class="badge badge-cs">${{s.dept}}</span></td>
                    <td>Semester ${{s.sem}}</td>
                    <td style="font-weight:700; color:var(--primary);">${{s.gpa.toFixed(2)}}</td>
                </tr>
            `).join('');
        }}
        applyFilters();
    </script>
</body>
</html>"""

    courses_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Course Catalog</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_courses}
    <main>
        <header>
            <div class="header-title">
                <h2>Curriculum &amp; Course Catalog</h2>
                <p>Explore accredited modules, faculty leads, schedules, and credits</p>
            </div>
            <div>
                <button class="btn btn-primary" onclick="alert('Course syllabus downloaded!')">Download Syllabus PDF</button>
            </div>
        </header>

        <div class="kpi-grid">
            <div class="kpi-card"><div class="kpi-label">Active Modules</div><div class="kpi-val">4</div></div>
            <div class="kpi-card"><div class="kpi-label">Total Credit Hours</div><div class="kpi-val">15</div></div>
            <div class="kpi-card"><div class="kpi-label">Faculty Ratio</div><div class="kpi-val">1:18</div></div>
            <div class="kpi-card"><div class="kpi-label">Lecture Attendance</div><div class="kpi-val" style="color:var(--emerald);">94.8%</div></div>
        </div>

        <div class="table-card">
            <table>
                <thead>
                    <tr>
                        <th>Code</th>
                        <th>Course Title</th>
                        <th>Faculty Instructor</th>
                        <th>Credits</th>
                        <th>Weekly Schedule</th>
                        <th>Enrolled</th>
                    </tr>
                </thead>
                <tbody>
                    <tr><td><strong>CS-301</strong></td><td>Distributed Systems &amp; Cloud Architecture</td><td>Dr. Sarah Lin</td><td>4.0</td><td>Mon / Wed 10:00 AM</td><td><span class="badge badge-cs">48 Students</span></td></tr>
                    <tr><td><strong>AI-204</strong></td><td>Deep Learning &amp; Neural Networks</td><td>Prof. K. Subramanian</td><td>4.0</td><td>Tue / Thu 02:00 PM</td><td><span class="badge badge-ai">52 Students</span></td></tr>
                    <tr><td><strong>DS-202</strong></td><td>Data Structures &amp; Algorithms in Rust</td><td>Dr. Elena Rostova</td><td>4.0</td><td>Mon / Fri 11:30 AM</td><td><span class="badge badge-ds">65 Students</span></td></tr>
                    <tr><td><strong>DB-105</strong></td><td>PostgreSQL &amp; Database Internals</td><td>Prof. Marcus Vance</td><td>3.0</td><td>Wed / Fri 03:00 PM</td><td><span class="badge badge-cs">41 Students</span></td></tr>
                </tbody>
            </table>
        </div>
    </main>
    <script src="portal.js"></script>
</body>
</html>"""

    attendance_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Attendance Ledger</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_attendance}
    <main>
        <header>
            <div class="header-title">
                <h2>Daily Lecture Attendance Tracker</h2>
                <p>Record biometric and classroom attendances across sessions</p>
            </div>
            <div>
                <button class="btn btn-primary" onclick="alert('Attendance ledger saved!')">Submit Roll Call</button>
            </div>
        </header>

        <div class="table-card">
            <table>
                <thead>
                    <tr>
                        <th>Roll No</th>
                        <th>Student Name</th>
                        <th>Department</th>
                        <th>Status</th>
                        <th>Action Toggle</th>
                    </tr>
                </thead>
                <tbody>
                    <tr><td>CS-2022-042</td><td><strong>Aarav Sharma</strong></td><td>Computer Science</td><td><span class="badge badge-ds">Present (96%)</span></td><td><button class="btn btn-outline" style="padding:4px 8px;" onclick="this.innerText = this.innerText === 'Mark Absent' ? 'Mark Present' : 'Mark Absent'">Mark Absent</button></td></tr>
                    <tr><td>DS-2023-018</td><td><strong>Priya Nair</strong></td><td>Data Science</td><td><span class="badge badge-ds">Present (94.5%)</span></td><td><button class="btn btn-outline" style="padding:4px 8px;" onclick="this.innerText = this.innerText === 'Mark Absent' ? 'Mark Present' : 'Mark Absent'">Mark Absent</button></td></tr>
                    <tr><td>CS-2022-089</td><td><strong>Rohan Deshmukh</strong></td><td>Computer Science</td><td><span class="badge badge-ds">Present (88.0%)</span></td><td><button class="btn btn-outline" style="padding:4px 8px;" onclick="this.innerText = this.innerText === 'Mark Absent' ? 'Mark Present' : 'Mark Absent'">Mark Absent</button></td></tr>
                    <tr><td>AI-2024-005</td><td><strong>Ananya Roy</strong></td><td>Artificial Intelligence</td><td><span class="badge badge-ds">Present (97.2%)</span></td><td><button class="btn btn-outline" style="padding:4px 8px;" onclick="this.innerText = this.innerText === 'Mark Absent' ? 'Mark Present' : 'Mark Absent'">Mark Absent</button></td></tr>
                </tbody>
            </table>
        </div>
    </main>
    <script src="portal.js"></script>
</body>
</html>"""

    grades_html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} – Grades &amp; Transcripts</title>
    <link rel="stylesheet" href="styles.css" />
</head>
<body>
    {sidebar_grades}
    <main>
        <header>
            <div class="header-title">
                <h2>Academic Transcripts &amp; Examination Grades</h2>
                <p>Term assessment scores, grade distributions, and GPA verification</p>
            </div>
            <div>
                <button class="btn btn-primary" onclick="alert('Transcripts exported to CSV!')">Export Transcripts CSV</button>
            </div>
        </header>

        <div class="table-card">
            <table>
                <thead>
                    <tr>
                        <th>Roll No</th>
                        <th>Student Name</th>
                        <th>CS-301</th>
                        <th>AI-204</th>
                        <th>DS-202</th>
                        <th>Cumulative GPA</th>
                        <th>Standing</th>
                    </tr>
                </thead>
                <tbody>
                    <tr><td>CS-2022-042</td><td><strong>Aarav Sharma</strong></td><td>A</td><td>A-</td><td>A</td><td style="font-weight:700; color:var(--primary);">3.88</td><td><span class="badge badge-ds">First Class Honors</span></td></tr>
                    <tr><td>DS-2023-018</td><td><strong>Priya Nair</strong></td><td>A+</td><td>A</td><td>A</td><td style="font-weight:700; color:var(--primary);">3.92</td><td><span class="badge badge-ds">Dean's List</span></td></tr>
                    <tr><td>CS-2022-089</td><td><strong>Rohan Deshmukh</strong></td><td>B+</td><td>B</td><td>A-</td><td style="font-weight:700; color:var(--primary);">3.45</td><td><span class="badge badge-cs">Good Standing</span></td></tr>
                    <tr><td>AI-2024-005</td><td><strong>Ananya Roy</strong></td><td>A</td><td>A</td><td>A-</td><td style="font-weight:700; color:var(--primary);">3.79</td><td><span class="badge badge-ds">First Class Honors</span></td></tr>
                </tbody>
            </table>
        </div>
    </main>
    <script src="portal.js"></script>
</body>
</html>"""

    return {
        "src/static/styles.css": get_student_css(),
        "src/static/portal.js": get_student_js(),
        "src/static/index.html": index_html,
        "src/static/students.html": students_html,
        "src/static/courses.html": courses_html,
        "src/static/attendance.html": attendance_html,
        "src/static/grades.html": grades_html,
    }
