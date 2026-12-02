// Client-Side Student Directory & Portal Store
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
