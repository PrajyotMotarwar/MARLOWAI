"""Automated Pytest Suite for Student Portal."""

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
