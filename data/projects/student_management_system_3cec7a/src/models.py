"""Pydantic entities and repository for Student Management Portal."""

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
