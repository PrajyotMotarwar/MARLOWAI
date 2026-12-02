# APPLICATION USER FLOW & INTERACTION MAP (APP_FLOW)
## MARLOW AI: Autonomous Multi-Agent Software Engineering Platform

| Document Attribute | Specification Details |
| :--- | :--- |
| **Document Version** | 1.0.0 |
| **Target Audience** | Product Managers, UX Designers, Software Engineers, Academic Evaluators |
| **Product** | MARLOW AI Autonomous Engineering Studio |
| **Lead Developer** | Prajyot Motarwar ([GitHub Profile](https://github.com/PrajyotMotarwar)) |
| **Core Clients** | Web Control Center (React 18), 2D Minecraft Simulation (Pygame) |

---

## 1. User Personas

```
+----------------------------------------------------------------------------------------------------+
|                                         PRIMARY USER PERSONAS                                      |
+------------------------------------+----------------------------------+----------------------------+
| 1. The Solo Founder / Builder     | 2. The Lead Engineer / Architect | 3. The Academic Evaluator  |
| • Goal: Convert natural language   | • Goal: Inspect code hygiene,    | • Goal: Assess autonomous  |
|   prompts into fully working,      |   relational schemas, and unit   |   collaboration, DAG task  |
|   multi-page production apps.      |   test coverage automatically.   |   graphs, and multi-tier   |
| • Need: Zero-FOUC, instant preview | • Need: GitSafety, strict tests, |   routing latency metrics. |
|   with complete styling and data.  |   and security compliance.       | • Need: Full observability.|
+------------------------------------+----------------------------------+----------------------------+
```

---

## 2. High-Level End-to-End User Journey

The macro journey transitions through six primary phases:

```
[Phase 1: Entry & Auth] ──► [Phase 2: Project Intake Studio] ──► [Phase 3: Real-Time AgentCraft]
        │                                   │                                    │
        ▼                                   ▼                                    ▼
 • User Login / Register             • Fill Project Matrix               • Watch 18 Agents Deliberate
 • Session Digest Created            • Or Click Quick-Start Chips        • Live WebSocket Streaming
 • Load Previous Projects            • Submit Specification Matrix       • Dynamic DAG Visualizer
                                                                                 │
                                                                                 ▼
[Phase 6: Deployment & Export] ◄── [Phase 5: 2D Spatial HQ] ◄─── [Phase 4: Multi-Page Preview]
        │                                   │                                    │
        ▼                                   ▼                                    ▼
 • Download Git Workspace            • Launch Pygame Simulation          • Click Multi-Page Tabs
 • View Pytest Coverage Report       • Watch Avatars Work at Desks       • Test Interactive State
 • Export Word Report (.docx)        • Walk Between Department Rooms     • Zero-FOUC Iframe Viewing
```

---

## 3. Screen-by-Screen User Flow & State Machine

### 3.1 Screen 1: Authentication & Workspace Selection
```
                   +----------------------------------+
                   |       Welcome to MARLOW AI       |
                   |   [Login]    |    [Register]     |
                   +-----------------+----------------+
                                     │
                             Auth Successful?
                             ┌───────┴───────┐
                            YES              NO
                             │                ▼
                             ▼          Show Error Tooltip
                   +-------------------------+ ("Invalid credentials")
                   |     Project Dashboard   |
                   | • Recent Projects List  |
                   | • [ + New Project ]     |
                   +-------------------------+
```
* **User Actions**:
  1. User enters username and password.
  2. System validates credentials against PBKDF2-HMAC-SHA256 salted hashes.
  3. Client receives stateless HMAC session cookie and redirects to Project Dashboard.

---

### 3.2 Screen 2: Project Creation Studio & Quick-Start Chips
The user configures the project requirements through a clean, developer-first form:

```
+-----------------------------------------------------------------------------------+
|                           MARLOW AI PROJECT STUDIO                                |
+-----------------------------------------------------------------------------------+
|  [Try: E-commerce Website]                [Try: Student Management System]        |
|  (Quick-Start Chip 1)                     (Quick-Start Chip 2)                    |
+-----------------------------------------------------------------------------------+
|  Project Name:                                                                    |
|  [ Modern Retail Store                                                          ] |
|                                                                                   |
|  Project Category:                        Programming Language:                   |
|  [ Web Application                  v ]   [ Python                            v ] |
|                                                                                   |
|  Technology Stack:                        GitHub Repository / Profile Link *:     |
|  [ FastAPI, React, PostgreSQL         ]   [ https://github.com/PrajyotMotarwar  ] |
|                                                                                   |
|  Development Preferences (Optional):                                              |
|  [ Require strict Pytest suites, zero external CDN dependencies, modern UI      ] |
|                                                                                   |
|                          [ GENERATE WITH MARLOW AI -> ]                           |
+-----------------------------------------------------------------------------------+
```

#### User Interaction Paths:
* **Path A (One-Click Quick Start)**:
  1. User clicks `[Try: E-commerce Website]` or `[Try: Student Management System]`.
  2. The form instantly auto-populates optimal defaults (FastAPI backend, React frontend, PostgreSQL schemas, and domain-specific requirements).
  3. The system highlights the pre-filled fields with an ambient cyan glow.
* **Path B (Custom Synthesis)**:
  1. User customizes the Category, Tech Stack, and enters custom feature specifications.
  2. User inputs their personal repository link (`https://github.com/PrajyotMotarwar`).
* **Trigger**:
  * User clicks `[ GENERATE WITH MARLOW AI -> ]`.
  * The frontend dispatches `POST /api/projects/{id}/synthesize`.
  * The UI immediately transitions to the **AgentCraft Real-Time Workspace**.

---

### 3.3 Screen 3: AgentCraft Real-Time Collaboration Workspace

This screen is the primary operational command center. It connects to `ws://localhost:8000/ws` and renders live agent activities across three parallel panels:

```
+-----------------------------------------------------------------------------------+
|                              AGENTCRAFT WORKSPACE                                 |
+--------------------------+--------------------------------+-----------------------+
|  1. DAG TASK TREE        |  2. LIVE AGENT DELIBERATION    |  3. ARTIFACT & REVIEW |
|                          |                                |                       |
|  [x] Sterling: PRD       | [Marlow (CEO)]: Project scope  | Vance RFC #1:         |
|  [x] Vance: Architecture | aligned. Proceed to Arch.      | • 5-Table Relational  |
|  [x] Milo: DB Schema     |                                |   PostgreSQL Schema   |
|  [>] Kit: FastAPI APIs   | [Vance (Arch)]: Designed       |                       |
|      (Active - 78%)      | normalized 5-table schema.     | Git Diff Inspector:   |
|  [ ] Clover: Frontend UI |                                | + @app.post('/cart')  |
|  [ ] Finch: Pytest Suite | [Kit (Backend)]: Implementing  | + async def add():    |
|  [ ] Rowan: Code Review  | 9 asynchronous REST endpoints. |                       |
|  [ ] Sable: AppSec Audit |                                | Review Status:        |
|                          | [Finch (QA)]: Running tests... | Rowan: PENDING        |
+--------------------------+--------------------------------+-----------------------+
|  Model Router Status: TIER 1 (DeepSeek-V3.2) | Latency: 1.24s | Health: 100% OK  |
+-----------------------------------------------------------------------------------+
```

#### The Self-Healing Visual Feedback Loop
When Finch runs automated verification tests:
```
      [Finch discovers test failure in endpoint assertion]
                              │
                              ▼
        [Task Tree flashes AMBER: "REPAIRING"]
                              │
                              ▼
  [Finch posts failure traceback directly in chat stream]
                              │
                              ▼
    [Kit analyzes traceback, generates patch, and commits]
                              │
                              ▼
    [Finch re-executes tests -> Green Checkmark: "PASSED"]
```

---

### 3.4 Screen 4: Live Multi-Page Application Preview (Zero-FOUC)

Once code synthesis and verification pass, the user clicks the **Preview Tab**. This view loads a sandboxed `<iframe>` pointing to `/api/projects/{id}/preview`:

```
+-----------------------------------------------------------------------------------+
|                        LIVE MULTI-PAGE APPLICATION PREVIEW                        |
+-----------------------------------------------------------------------------------+
|  [ Storefront ]   [ Product Details ]   [ Cart (3) ]   [ Checkout ]   [ Admin ]   |
+-----------------------------------------------------------------------------------+
|  +-----------------------------------------------------------------------------+  |
|  |  MODERN E-COMMERCE STOREFRONT                                 [Cart: ₹4,999]|  |
|  |                                                                             |  |
|  |  +--------------------+  +--------------------+  +--------------------+     |  |
|  |  | Noise-Cancel Audio |  | Mechanical Pro Key |  | 4K Studio Webcam   |     |  |
|  |  | ₹2,499             |  | ₹1,899             |  | ₹3,200             |     |  |
|  |  | [ Add to Cart ]    |  | [ Add to Cart ]    |  | [ Add to Cart ]    |     |  |
|  |  +--------------------+  +--------------------+  +--------------------+     |  |
|  +-----------------------------------------------------------------------------+  |
+-----------------------------------------------------------------------------------+
|  [ Download Project ZIP ]       [ View Git Diffs ]       [ Inspect Pytest Logs ]  |
+-----------------------------------------------------------------------------------+
```

#### User Interactivity:
* Users can click between tabs instantly.
* The state (e.g. items added to cart, grades updated in student ledger) persists across tabs through client-side state stores (`marlow-store`).
* Because styles are completely inlined (`marlow-theme`), there is **zero FOUC** (Flash of Unstyled Content) and zero broken third-party CDN requests.

---

### 3.5 Screen 5: 2D Minecraft Simulation Headquarters Flow

Users desiring full spatial telemetry can launch the hardware-accelerated 2D Minecraft simulation client:

```
[User runs: python -m marlow.game.main]
                  │
                  ▼
[Pygame Client connects to ws://localhost:8000/ws]
                  │
                  ▼
+--------------------------------------------------------------------+
|                MARLOW AI SIMULATION HEADQUARTERS                   |
|                                                                    |
|  +-----------------+  +-----------------+  +--------------------+  |
|  |  EXECUTIVE WING |  |  ARCH & DEV BAY |  |  QA & SRE LAB      |  |
|  |  [Marlow] [Ster]|  |  [Vance] [Kit]  |  |  [Finch] [Silas]   |  |
|  |  (Desk Sitting) |  |  (Typing Code)  |  |  (Running Tests)   |  |
|  +-----------------+  +-----------------+  +--------------------+  |
|                                                                    |
|  +-----------------+  +-----------------+  +--------------------+  |
|  |  SECURITY VAULT |  |  CENTRAL LOUNGE |  |  SERVER ROOM       |  |
|  |  [Sable] [Ellis]|  |  [Harper]       |  |  [Tess]            |  |
|  +-----------------+  +-----------------+  +--------------------+  |
+--------------------------------------------------------------------+
```

#### Simulation Interactions:
* **WASD / Arrow Keys**: Move the human observer camera through the virtual company campus.
* **Proximity Inspection**: Approaching an agent displays their current task, active model tier, and thoughts.
* **Autonomous Roaming**: When an agent finishes a task, they stand up, walk to the central lounge for a virtual coffee, or walk to another department to deliver an architectural artifact.

---

## 4. Error Handling & Edge-Case Flows

| Edge Case Scenario | System Reaction | User Experience |
| :--- | :--- | :--- |
| **Primary LLM Outage (Tier 1 timeout)** | Router detects timeout ($>5000\text{ ms}$) or HTTP 429; trips circuit breaker and re-routes query to Tier 2 (Gemma-3 / Devstral). | User sees a subtle amber badge: *"Tier 1 Busy - Switched to Global Backup"*. Zero task failure. |
| **Failing Unit Test in Code** | Finch captures failure traceback; DAG scheduler injects dynamic repair node to Kit/Clover. | User sees real-time message: *"Finch reported assertion error on /api/cart; Kit applying hot-patch"*. |
| **Direct Push to Protected Branch** | GitSafety pre-commit hook intercepts write to `main`. | Agent is notified to create ephemeral worktree branch; Rowan and Sable review before merge. |
| **WebSocket Connection Loss** | Client enters exponential backoff reconnection loop ($1\text{ s}, 2\text{ s}, 4\text{ s}, \dots$). | Yellow banner displayed: *"Reconnecting to live telemetry..."*; state recovers automatically upon reconnect. |

---

## 5. User Journey Summary Table

```
+------+-----------------------+-----------------------------+------------------------------------+
| Step | Action                | User Input                  | System Output                      |
+------+-----------------------+-----------------------------+------------------------------------+
| 1    | Authentication        | Username & Password         | Session established, dashboard open|
| 2    | Project Creation      | Quick-Start chip or Form    | Workspace created, DAG compiled    |
| 3    | Synthesis Execution   | Click "Generate"            | Live agent chat & task progress    |
| 4    | Verification & Review | Observe Finch & Rowan       | 100% test pass confirmation        |
| 5    | Interactive Preview   | Navigate multi-page tabs    | Fully rendered, interactive UI     |
| 6    | Spatial Observability | Launch Pygame Minecraft HQ  | 2D animated agents working in sync |
| 7    | Project Export        | Download ZIP / View Docs    | Complete source code & report      |
+------+-----------------------+-----------------------------+------------------------------------+
```
