# Architecture Specification: The Cherish & Co

## Components
- **Frontend**: React, TypeScript, Tailwind, shadcn/ui, Recharts, React Hook Form, Zod, Axios.
- **Backend**: Python, FastAPI, Pydantic, PyMongo Async, JWT, Argon2.
- **Database**: MongoDB Atlas (`users`, `expenses`, `sales`, `vendors`, `expense_categories`).

## Routes
- `/login`, `/signup`, `/forgot-password` (Public)
- `/dashboard`, `/expenses`, `/sales`, `/vendors`, `/reports` (Protected)

## UI Screens
1. **Login/Signup Screens**: Auth forms with Zod validation.
2. **Dashboard**: Recharts analytics (monthly, category) and live financial summary cards.
3. **Expenses/Sales Management**: Data tables with create/edit/delete modals and React Hook Form.
4. **Vendors View**: Vendor directory, CRUD operations, and `/vendors/{id}/transactions` history.
5. **Reports View**: Export triggers (PDF/Excel) and filtered summaries.

## Test Plan
- **Unit Tests**: Test FastAPI Pydantic schemas and frontend Zod validators.
- **Integration Tests**: Verify Axios client endpoints against `/api/auth`, `/api/expenses`, `/api/sales`, `/api/vendors`, and `/api/dashboard`.
- **E2E & Connectivity Tests**: Validate full CRUD lifecycle updates live financial totals instantly across dashboard and reports without mock data. Ensure proper 401 handling for unauthenticated routes.