# Requirements Specification: The Cherish & Co

## 1. Objective
# TECHNOLOGY STACK & IMPLEMENTATION REQUIREMENTS

Build The Cherish & Co using the following technology stack.

## Frontend
- React.js
- TypeScript
- Tailwind CSS
- shadcn/ui
- Lucide React
- React Router DOM
- Recharts
- Axios
- React Hook Form
- Zod

## Backend
- Python
- FastAPI
- Pydantic
- PyMongo Async
- REST APIs
- JWT authentication
- Argon2 password hashing

## Database
- MongoDB Atlas

Create collections:
- users
- expenses
- sales
- vendors
- expense_categories

Use proper document relationships through consistent ObjectIds and references.

## Frontend and Backend Connectivity

Connect the React frontend to FastAPI using Axios.

Create separate API endpoints:

Authentication:
- POST /api/auth/signup
- POST /api/auth/login
- POST /api/auth/logout
- POST /api/auth/forgot-password

Expenses:
- GET /api/expenses
- POST /api/expenses
- PUT /api/expenses/{id}
- DELETE /api/expenses/{id}

Sales:
- GET /api/sales
- POST /api/sales
- PUT /api/sales/{id}
- DELETE /api/sales/{id}

Vendors:
- GET /api/vendors
- POST /api/vendors
- PUT /api/vendors/{id}
- DELETE /api/vendors/{id}
- GET /api/vendors/{id}/transactions

Dashboard:
- GET /api/dashboard/summary
- GET /api/dashboard/monthly-analytics
- GET /api/dashboard/category-analytics

Reports:
- GET /api/reports/monthly
- GET /api/reports/expenses
- GET /api/reports/sales
- GET /api/reports/export/pdf
- GET /api/reports/export/excel

## Important Connectivity Rules

1. All pages must use the same MongoDB database.
2. Never use separate hardcoded financial data for individual pages.
3. Every create, update and delete operation must update all related financial calculations.
4. Use reusable API services and shared components.
5. Implement loading, error and empty states.
6. Protect private APIs using authentication.
7. Validate all input on both frontend and backend.
8. Store credentials and API secrets in environment variables.
9. Configure CORS securely.
10. Use database indexes for frequently queried fields.

## Deployment

- Frontend: Vercel.
- Backend: Render.
- Database: MongoDB Atlas.

Provide a .env.example file.

Do not expose MongoDB credentials or JWT secrets in frontend code.

First inspect the existing Marlow AI project and preserve its working components. Implement the actual functionality rather than generating placeholder pages.
Additional guidance: Build The Cherish & Co: # TECHNOLOGY STACK & IMPLEMENTATION REQUIREMENTS

Build The Cherish & Co using the following technology stack.

## Frontend
- React.js
- TypeScript
- Tailwind CSS
- shadcn/ui
- Lucide React
- React Router DOM
- Recharts
- Axios
- React Hook Form
- Zod

## Backend
- Python
- FastAPI
- Pydantic
- PyMongo Async
- REST APIs
- JWT authentication
- Argon2 password hashing

## Database
- MongoDB Atlas

Create collections:
- users
- expenses
- sales
- vendors
- expense_categories

Use proper document relationships through consistent ObjectIds and references.

## Frontend and Backend Connectivity

Connect the React frontend to FastAPI using Axios.

Create separate API endpoints:

Authentication:
- POST /api/auth/signup
- POST /api/auth/login
- POST /api/auth/logout
- POST /api/auth/forgot-password

Expenses:
- GET /api/expenses
- POST /api/expenses
- PUT /api/expenses/{id}
- DELETE /api/expenses/{id}

Sales:
- GET /api/sales
- POST /api/sales
- PUT /api/sales/{id}
- DELETE /api/sales/{id}

Vendors:
- GET /api/vendors
- POST /api/vendors
- PUT /api/vendors/{id}
- DELETE /api/vendors/{id}
- GET /api/vendors/{id}/transactions

Dashboard:
- GET /api/dashboard/summary
- GET /api/dashboard/monthly-analytics
- GET /api/dashboard/category-analytics

Reports:
- GET /api/reports/monthly
- GET /api/reports/expenses
- GET /api/reports/sales
- GET /api/reports/export/pdf
- GET /api/reports/export/excel

## Important Connectivity Rules

1. All pages must use the same MongoDB database.
2. Never use separate hardcoded financial data for individual pages.
3. Every create, update and delete operation must update all related financial calculations.
4. Use reusable API services and shared components.
5. Implement loading, error and empty states.
6. Protect private APIs using authentication.
7. Validate all input on both frontend and backend.
8. Store credentials and API secrets in environment variables.
9. Configure CORS securely.
10. Use database indexes for frequently queried fields.

## Deployment

- Frontend: Vercel.
- Backend: Render.
- Database: MongoDB Atlas.

Provide a .env.example file.

Do not expose MongoDB credentials or JWT secrets in frontend code.

First inspect the existing Marlow AI project and preserve its working components. Implement the actual functionality rather than generating placeholder pages.

## 2. Functional Requirements
- End-to-end interactive web UI tailored directly to The Cherish & Co.
- High-performance RESTful API endpoints & validation.
- Structured data persistence & automated test coverage.
- Docker deployment support.

## 3. Lead Researcher Signoff
- Researched by: Juniper (Lead Researcher)
- Status: Approved for System Architecture
