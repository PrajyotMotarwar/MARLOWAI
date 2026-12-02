"""Python Client SDK for Student Management Portal."""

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
