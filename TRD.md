# TECHNICAL REQUIREMENTS DOCUMENT (TRD)
## MARLOW AI: Autonomous Multi-Agent Software Engineering Platform

| Document Attribute | Specification Details |
| :--- | :--- |
| **Document Version** | 1.0.0 (Production / Submission Grade) |
| **Product Name** | MARLOW AI |
| **Lead Developer** | Prajyot Motarwar ([GitHub: PrajyotMotarwar](https://github.com/PrajyotMotarwar)) |
| **System Category** | Autonomous Multi-Agent System (MAS) / Software Synthesis Platform |
| **Backend Stack** | Python 3.14, FastAPI, Uvicorn, SQLAlchemy 2.0, Qdrant Vector DB |
| **Frontend Stack** | React 18, TypeScript, Tailwind CSS, Vite, Lucide React, Three.js |
| **Simulation Engine** | Pygame, NumPy, OpenSimplex Noise Engine |
| **Status** | Fully Implemented, Verified (107/107 Pytest Passing) |

---

## 1. System Vision & Technical Scope

### 1.1 Purpose
The objective of **MARLOW AI** is to eliminate the severe architectural degradation, confirmation bias, and single-provider fragility inherent in monolithic AI code generation tools. It achieves this by modeling an entire software development company: organizing **18 specialized autonomous AI agents** across **8 departments**, orchestrating them via an asynchronous **Directed Acyclic Graph (DAG)** engine, routing inference through a **3-Tier resilient LLM hierarchy**, and ensuring verifiable synthesis with **GitSafety sandboxing** and **Zero-FOUC multi-page preview inlining**.

### 1.2 System Boundary & Deliverables
* **Central API & WebSocket Gateway**: An asynchronous ASGI gateway handling authentication, workspace management, DAG execution streaming, and live HTML preview.
* **Agentic Cognitive Core**: 18 distinct agent loop runtimes with domain-specific tool access and role contracts.
* **Dynamic Task Scheduling**: Topological dependency resolution (Kahn's algorithm) with an automated self-healing error convergence loop.
* **Three-Tier LLM Router**: Intelligent query classification with sliding-window health telemetry, latency tracking, and sub-50ms circuit breakers.
* **Domain Synthesis Engine**: Zero-FOUC generation of production-grade, multi-page applications (E-commerce, Student Management, Luxury Finance, Portfolios, Universal Custom).
* **Dual Observability Clients**:
  1. Web Control Center: React 18 reactive dashboard for project creation, telemetry, and live iframe execution.
  2. 2D Minecraft-Style HQ: Pygame voxel/tile simulation with 18 animated agent avatars and real-time spatial telemetry.

---

## 2. Architectural Specification

MARLOW AI operates on a decoupled, five-tier event-driven architecture:

```
+-----------------------------------------------------------------------------------+
|                        1. PRESENTATION & OBSERVABILITY                            |
|   • React 18 / Vite Web Dashboard          • 2D Pygame Minecraft-Style HQ         |
|     (Project Studio, AgentCraft, Preview)    (18 Pixel Avatars, Spatial Telemetry)|
+-----------------------------------------+-----------------------------------------+
                                          | Real-time WebSocket Stream (/ws)
+-----------------------------------------v-----------------------------------------+
|                  2. ASGI API GATEWAY & ASYNCHRONOUS EVENT BUS                     |
|   • FastAPI Core Gateway (Python 3.14)     • Pub/Sub Event Bus (marlow/core/bus.py)|
|   • PBKDF2/HMAC Session Security           • In-Memory & Supabase PostgreSQL Sync |
+-----------------------------------------+-----------------------------------------+
                                          | Task Event Notifications
+-----------------------------------------v-----------------------------------------+
|                3. DIRECTED ACYCLIC GRAPH (DAG) ORCHESTRATION                      |
|   • Topological Dependency Ordering (Kahn) • Finch-Clover-Kit Self-Healing Loop   |
|   • Atomic Subtask State Transitions       • Decision Ledger & Audit Trail        |
+-----------------------------------------+-----------------------------------------+
                                          | Assigns Specialized Roles
+-----------------------------------------v-----------------------------------------+
|                 4. 18 SPECIALIZED AGENTS ACROSS 8 DEPARTMENTS                     |
|   [Leadership]   Marlow (CEO) | Sterling (PM) | Harper (Agile)                    |
|   [Architecture] Vance (Architect) | Nolan (Tech Lead)                            |
|   [Development]  Clover (Frontend) | Kit (Backend) | Nadia (Fullstack)            |
|   [Data & DB]    Milo (DBA) | Jax (Data Engineer)                                 |
|   [Quality/QA]   Finch (QA Lead) | Rowan (Code Reviewer)                          |
|   [DevOps/SRE]   Tess (DevOps) | Silas (SRE) | Jude (Technical Docs)              |
|   [Security]     Sable (AppSec) | Ellis (Compliance) | Paige (Developer Tooling)  |
+-----------------------------------------+-----------------------------------------+
                                          | Inference Queries
+-----------------------------------------v-----------------------------------------+
|               5. THREE-TIER HIERARCHICAL MULTI-PROVIDER LLM ROUTER                |
|   • Tier 1 (Primary): DeepSeek-V3.2 / Qwen-3.5 (High Efficiency Code Synthesis)   |
|   • Tier 2 (Global):  Gemma-3 / Devstral (Global Reliability via OpenRouter)     |
|   • Tier 3 (Sovereign): Sarvam AI / Regional LLM (Data Residency Fallback)        |
|   • Health Checks, Sliding-Window Latency Tracking, Automated Circuit Breakers   |
+-----------------------------------------------------------------------------------+
```

---

## 3. Functional Requirements (FR)

### FR-1: Project Intake & Configuration Matrix
* **FR-1.1**: The platform must accept project specifications through the Web Control Center containing:
  * `Project Name` (String, required).
  * `Project Category` (Dropdown: `Web Application`, `API Service`, `Full-Stack System`).
  * `Programming Language` (Dropdown: `Python`, `TypeScript`, `JavaScript`).
  * `Technology Stack` (Dropdown / Text: `FastAPI, React, PostgreSQL`).
  * `GitHub Repository / Profile Link` (URL, e.g. `https://github.com/PrajyotMotarwar`).
  * `Development Preferences` (Optional text for architectural boundaries and test criteria).
* **FR-1.2**: Quick-Start Recommendation Chips (`Try: E-commerce Website`, `Try: Student Management System`) must pre-populate domain-specific parameters and initialize immediate synthesis.

### FR-2: 18 Specialized Agents across 8 Departments
The system must instantiate and enforce strict role boundaries across 18 specialized agents:
* **Leadership**:
  * `Marlow (CEO)`: Project scope alignment, high-level strategy, final sign-off.
  * `Sterling (PM)`: Functional requirement generation, user story decomposition.
  * `Harper (Agile PM)`: Sprint task graph construction, story point estimation.
* **Architecture**:
  * `Vance (Principal Architect)`: System topology, microservice contracts, tech stack governance.
  * `Nolan (Tech Lead)`: Interface definitions, data transfer schemas, API signatures.
* **Development**:
  * `Kit (Backend Architect)`: FastAPI implementation, asynchronous endpoints, business logic.
  * `Clover (Frontend Lead)`: React 18 components, responsive layouts, Tailwind styling.
  * `Nadia (Full-Stack Integrator)`: State management, API binding, cross-tier error handling.
* **Database**:
  * `Milo (Database Administrator)`: SQLAlchemy schemas, index optimization, migrations.
  * `Jax (Data Platform Engineer)`: Vector embeddings in Qdrant, data pipelines.
* **Quality Assurance**:
  * `Finch (QA Lead)`: Pytest automation, integration validation, failure traceback reporting.
  * `Rowan (Staff Code Reviewer)`: Static code review, anti-pattern detection, Git approval.
* **DevOps & Cloud**:
  * `Tess (Cloud Platform Engineer)`: Docker configurations, CI/CD pipeline definitions.
  * `Silas (SRE)`: Runtime latency monitoring, SLA enforcement, chaos resilience.
  * `Jude (Lead Technical Writer)`: API documentation, architecture RFCs, README synthesis.
* **Security & Compliance**:
  * `Sable (AppSec Engineer)`: OWASP Top 10 security scanning, SAST, secret leak prevention.
  * `Ellis (Compliance Auditor)`: License auditing, privacy checks, data retention validation.
* **Tooling**:
  * `Paige (Tooling Engineer)`: Workspace initialization, CLI toolchains, automated bootstrapping.

### FR-3: Directed Acyclic Graph (DAG) Task Engine
* **FR-3.1**: The task engine (`marlow/core/taskgraph.py`) must model all deliverables as atomic nodes with directed dependencies.
* **FR-3.2**: Topological sorting via Kahn's algorithm must dynamically identify unblocked tasks and dispatch them concurrently to the Async Event Bus (`marlow/core/bus.py`).
* **FR-3.3**: Task state machine must strictly support transitions: `PENDING` $\rightarrow$ `RUNNING` $\rightarrow$ `REVIEW` $\rightarrow$ `COMPLETED` (or `FAILED` $\rightarrow$ `REPAIRING`).

### FR-4: Self-Healing Repair Loop
* **FR-4.1**: If `Finch` flags test failure or `Rowan` rejects a pull request, the DAG engine must intercept the failure without halting the pipeline.
* **FR-4.2**: The engine must package the runtime traceback, error line numbers, and failing assertion into a dynamic repair ticket dispatched to `Kit` or `Clover`.
* **FR-4.3**: The loop must re-execute automated tests iteratively until test convergence is achieved (maximum 3 retry cycles).

### FR-5: Three-Tier Hierarchical LLM Routing
* **FR-5.1**: Every model request must pass through `marlow/llm/model_router.py`.
* **FR-5.2**: Routing tiers:
  * **Tier 1 (Primary - Chinese High-Efficiency Models)**: DeepSeek-V3.2, Qwen-3.5 for heavy code synthesis, AST analysis, and logic generation.
  * **Tier 2 (Global Secondary)**: Gemma-3, Devstral via OpenRouter for fallback and general review.
  * **Tier 3 (Sovereign Regional)**: Sarvam AI (Sarvam-2B) for data residency and offline resilience.
* **FR-5.3**: The router must maintain sliding-window error rates and trigger automated circuit breakers when error rate exceeds 15% or timeout exceeds configured SLAs (Tier 1: 5000ms, Tier 2: 8000ms, Tier 3: 10000ms).

### FR-6: Zero-FOUC Multi-Domain Synthesizers
* **FR-6.1**: All generated multi-page web applications must be self-contained and render with 100% complete CSS styling and JavaScript interactivity inside sandboxed iframes.
* **FR-6.2**: Design system styles must be inlined into `<style id="marlow-theme">` and reactive data state into `<script id="marlow-store">`.
* **FR-6.3**: Supported archetypes:
  * `E-Commerce Store`: 5 pages (Catalog, Product View, Cart, Checkout, Inventory Admin).
  * `Student Management System`: 5 pages (Directory, Enrollment, Attendance, Gradebook, Analytics).
  * `The Cherish & Co Luxury Finance`: 8 pages with Indian Rupee (₹) formatting and luxury blush-pink & gold styling.
  * `Portfolio Showcase`: 5 pages (Hero, Projects, Case Studies, About, Contact).
  * `Universal Custom Synthesizer`: Dynamic entity and route synthesis for arbitrary prompts.

### FR-7: Real-Time WebSocket Telemetry Gateway
* **FR-7.1**: The FastAPI backend must expose an ASGI WebSocket endpoint at `/ws`.
* **FR-7.2**: The gateway must broadcast JSON payloads for:
  * `agent_message`: Inter-agent deliberations, thoughts, and artifacts.
  * `task_update`: Task graph state transitions, progress percentages, and current blockers.
  * `office_telemetry`: Spatial agent positions, active desk statuses, and avatar animations.

### FR-8: 2D Minecraft-Style Pixel-Art Simulation
* **FR-8.1**: The Pygame simulation client (`marlow/game/main.py`) must procedurally render an interactive office environment using custom pixel textures.
* **FR-8.2**: The world must feature 8 distinct departmental rooms (Executive, Arch, Dev, QA, SRE, Security, Breakroom, Server Room).
* **FR-8.3**: All 18 agents must be rendered as distinct pixel-art avatars with directional walk cycles, desk-typing animations, and live thought bubbles synchronized with the `/ws` stream.

### FR-9: GitSafety and Sandboxed Execution
* **FR-9.1**: Workspaces must be physically isolated under `data/projects/{project_id}/`.
* **FR-9.2**: Git hooks must strictly block direct commits and force-pushes to `main`, `master`, or `release` branches.
* **FR-9.3**: Every modification must occur in an ephemeral Git worktree branch, requiring explicit approval from `Rowan` and `Sable` before merge authorization.

---

## 4. Non-Functional Requirements (NFR)

### NFR-1: Performance & Latency
* **API Response Time**: Non-LLM REST endpoints (authentication, project status, previews) must respond within $\le 50\text{ ms}$ under median load.
* **Circuit Breaker Failover**: When Tier 1 times out, the failover transition to Tier 2 must complete in $\le 45\text{ ms}$.
* **WebSocket Heartbeat**: The ASGI WebSocket gateway must maintain heartbeat pings every $15\text{ s}$ with $\le 5\text{ ms}$ latency jitter.

### NFR-2: Reliability & Availability
* **Self-Healing Convergence**: The system must achieve $\ge 90\%$ autonomous bug recovery without human intervention.
* **Model Uptime Guarantee**: The 3-tier routing hierarchy must provide $\ge 99.95\%$ LLM inference availability.

### NFR-3: Security & Data Integrity
* **Password Hashing**: User credentials must be hashed using PBKDF2-HMAC-SHA256 with a unique cryptographic salt and $\ge 100,000$ iterations.
* **Session Security**: Session tokens must use cryptographically signed stateless HMAC tokens.
* **AST & SAST Scanning**: Generated Python code must pass Abstract Syntax Tree (AST) compilation checks before disk persistence to prevent syntax injection.

### NFR-4: Observability & Auditability
* **Decision Ledger**: Every agent vote, design rejection, and merge approval must be permanently recorded in `marlow/core/decisions.py`.
* **Traceable Git History**: Every synthesized feature must be committed with structured conventional commit messages referencing the specific Agent and Task ID.

---

## 5. Data Architecture & Relational Schema

Implemented in `marlow/core/database.py` using SQLAlchemy 2.0 with asynchronous drivers (`sqlite+aiosqlite` for local dev; `postgresql+asyncpg` for Supabase production):

```
+--------------------+        +---------------------+        +--------------------+
|       users        |        |      projects       |        |       tasks        |
+--------------------+        +---------------------+        +--------------------+
| id (PK, String)    |<---1:N-| id (PK, String)     |<---1:N-| id (PK, String)    |
| username (Unique)  |        | user_id (FK)        |        | project_id (FK)    |
| password_hash      |        | name (String)       |        | title (String)     |
| salt (String)      |        | category (String)   |        | assigned_agent     |
| created_at         |        | tech_stack (String) |        | department (String)|
+--------------------+        | repo_url (String)   |        | status (Enum)      |
                              | current_status      |        | dependencies (JSON)|
                              | created_at          |        | output_artifacts   |
                              +---------------------+        +--------------------+
                                         │                              │
                                        1:N                            1:N
                                         ▼                              ▼
                              +---------------------+        +--------------------+
                              |      decisions      |        | agent_checkpoints  |
                              +---------------------+        +--------------------+
                              | id (PK, String)     |        | id (PK, String)    |
                              | project_id (FK)     |        | task_id (FK)       |
                              | agent_name (String) |        | agent_name (String)|
                              | rationale (Text)    |        | state_digest (JSON)|
                              | vote (Approved/Rej) |        | memory_vectors_ref |
                              | timestamp           |        | created_at         |
                              +---------------------+        +--------------------+
```

### Vector Database Architecture (Qdrant)
* Managed by `marlow/ai/memory.py`.
* **Collection Name**: `marlow_agent_memory`.
* **Vector Dimension**: 1536 / 768 (depending on embedding provider).
* **Distance Metric**: Cosine Similarity.
* **Payload Fields**: `agent_name`, `task_type`, `domain`, `code_snippet`, `error_signature`, `timestamp`.

---

## 6. Interface & API Specifications

### 6.1 Authentication Endpoints
* `POST /api/auth/register`: Accepts `{"username": "...", "password": "..."}`. Returns `{"status": "ok", "user_id": "..."}`.
* `POST /api/auth/login`: Accepts `{"username": "...", "password": "..."}`. Sets HTTP-only HMAC session cookie.
* `GET /api/auth/me`: Validates session cookie and returns active user profile.

### 6.2 Project Lifecycle Endpoints
* `GET /api/projects`: Lists all projects belonging to authenticated user.
* `POST /api/projects`: Accepts `{"name": "...", "category": "...", "tech_stack": "...", "repo_url": "...", "preferences": "..."}`. Creates project record and workspace directory.
* `POST /api/projects/{id}/synthesize`: Triggers asynchronous DAG task decomposition and starts multi-agent execution pipeline.
* `GET /api/projects/{id}/tasks`: Returns real-time task graph with status and active agent assignments.
* `GET /api/projects/{id}/preview`: Serves live multi-page HTML iframe preview suite with inlined CSS/JS.

### 6.3 Real-Time WebSocket Protocol (`/ws`)
* **Endpoint**: `ws://localhost:8000/ws`
* **Inbound Actions**: `{"action": "subscribe", "project_id": "..."}`
* **Outbound Broadcast Events**:
  ```json
  {
    "type": "agent_message",
    "project_id": "proj_123",
    "agent": "Vance",
    "department": "Architecture",
    "content": "Designing normalized 5-table relational schema for E-Commerce portal.",
    "timestamp": "2026-11-21T15:45:00Z"
  }
  ```
  ```json
  {
    "type": "office_telemetry",
    "agent": "Kit",
    "status": "typing",
    "room": "backend_dev_bay",
    "position": {"x": 12, "y": 8}
  }
  ```

---

## 7. Technology Stack & Software Constraints

| Layer | Component | Version / Specification | Rationale |
| :--- | :--- | :--- | :--- |
| **Runtime** | Python | 3.14+ | Modern async concurrency, typing enhancements, performance. |
| **Backend Framework** | FastAPI | 0.115+ | High-throughput ASGI, OpenAPI generation, native async WebSockets. |
| **ASGI Server** | Uvicorn | 0.32+ | High-performance production ASGI web server. |
| **ORM & DB** | SQLAlchemy | 2.0+ (asyncio) | Asynchronous query execution, cross-database support (SQLite/Supabase). |
| **Vector DB** | Qdrant Client | 1.12+ | Production-grade high-speed semantic similarity search. |
| **Frontend Framework** | React | 18.3+ | Virtual DOM, reactive state hooks, component modularity. |
| **Bundler & Tooling** | Vite | 6.0+ | Instant HMR, lightning-fast ESM build pipeline. |
| **Styling** | Tailwind CSS | 3.4+ | Utility-first, highly responsive, zero-runtime CSS. |
| **Icons & UI** | Lucide React | 0.46+ | Clean, modern vector icon set. |
| **Simulation** | Pygame | 2.6+ | 2D hardware-accelerated sprite rendering, audio, and game loop. |
| **Procedural Math** | NumPy / OpenSimplex | Latest | Voxel noise generation for procedural office terrain and maps. |
| **Test Framework** | Pytest / AnyIO | 8.3+ | Async fixture support, parametrized testing, coverage analysis. |

---

## 8. Verification & Acceptance Criteria
* **AC-1**: All 107 test cases across all modules must execute via `pytest` and pass with 100% success rate.
* **AC-2**: End-to-end synthesis of the E-Commerce Website and Student Management System must complete in $\le 60\text{ seconds}$ without throwing unhandled exceptions.
* **AC-3**: All synthesized pages must render cleanly inside sandboxed iframes with zero FOUC.
* **AC-4**: In the event of primary LLM timeouts, the circuit breaker must switch to Tier 2 backup without dropping tasks.
* **AC-5**: Protected branch safety hooks must intercept and reject any unauthorized write to `main`.
