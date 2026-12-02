"""FastAPI Backend for Student Management System Academic Management Platform."""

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
    title="Student Management System API",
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
    return {"status": "healthy", "service": "Student Management System", "version": "1.0.0"}


@app.get("/api/students", response_model=List[Student])
def list_students(department: Optional[str] = Query(None), search: Optional[str] = Query(None)):
    return db.list_students(department=department, search=search)


@app.get("/api/students/{student_id}", response_model=Student)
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
