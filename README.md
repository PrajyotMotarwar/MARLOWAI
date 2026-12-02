# MARLOW AI

> **An AI-Powered Software Development Organization with a 2D Minecraft Headquarters**
> 
> *18 Specialized Autonomous Agents • 2D Minecraft HQ Game (Tkinter & HTML5 Canvas) • Real-time React 19 Dashboard • Centralized Multi-Provider Model Router • Git Worktree Isolation • Qdrant Vector Memory*

---

## 🏛️ System Architecture

Marlow AI coordinates an entire software engineering organization inside an interactive 2D Minecraft-style headquarters while concurrently running a production FastAPI backend, a real-time React 19 control center, and a multi-provider AI model router.

```mermaid
flowchart TD
    User([User / Lead Architect]) <--> WebUI[React 19 Control Center\nhttp://localhost:8000]
    User <--> MinecraftHQ[2D Minecraft Headquarters\nPython Tkinter / HTML5 Canvas]

    subgraph ServerLayer ["Server & Communication Layer"]
        FastAPI[FastAPI Backend Server]
        WSHub[WebSocket Connection Manager]
        EventBus[Async In-Memory EventBus]
        FastAPI <--> EventBus
        WSHub <--> EventBus
    end

    WebUI <-->|REST & WebSocket| FastAPI
    VoxelHQ <-->|WebSocket Client| WSHub

    subgraph OrchestrationLayer ["Multi-Agent Orchestration & Core"]
        MarlowLead[Marlow Lead Orchestrator]
        TaskDAG[TaskGraph Engine with DFS Cycle Detection]
        DecisionGate[Human-in-the-Loop Decision Manager]
        WorkflowRunner[12-Stage Autonomous Workflow Runner]
        GitEngine[Git Worktree Manager\nIsolated .git/marlow_worktrees/]
    end

    EventBus <--> MarlowLead
    MarlowLead --> TaskDAG
    MarlowLead --> DecisionGate
    MarlowLead --> WorkflowRunner
    WorkflowRunner --> GitEngine

    subgraph ModelLayer ["Centralized Model Router"]
        Router[ModelRouter with Transparent Fallback]
        Google[Google GenAI\nGemini 4 Argon / 3.8 Flash]
        HuggingFace[Hugging Face Inference\nQwen3-Coder / DeepSeek / Llama 3.3]
        Local[Local Transformers\nGemma 4]
        Router --> Google
        Router --> HuggingFace
        Router --> Local
    end

    subgraph OrgLayer ["18 Specialized Agents across 8 Departments"]
        D1[Executive Management: Marlow, Tove]
        D2[Research & Architecture: Juniper, Alder]
        D3[Software Development: Kit, Fern, Birch, Wren, Reed]
        D4[Quality Assurance: Finch, Rowan, Ash, Clover]
        D5[Security: Sable]
        D6[Infrastructure & Ops: Moss, Maple]
        D7[AI & ML: Bramble]
        D8[Documentation: Piper]
    end

    WorkflowRunner --> OrgLayer
    OrgLayer --> Router

    subgraph StorageLayer ["Persistence & Vector Memory"]
        SQL[(SQLAlchemy Async ORM\nSQLite/PostgreSQL)]
        Qdrant[(Qdrant Vector Memory\n384-dim Dense Embeddings)]
    end

    FastAPI --> SQL
    FastAPI --> Qdrant
    WorkflowRunner --> Qdrant
```

---

## 👥 The 18 Specialized Agents

Marlow AI features 18 distinct agent personas, each equipped with tailored system instructions, dedicated workstation coordinates in the 2D Minecraft HQ, and domain-scoped tool access:

| Agent | Department | Role & Title | Assigned Model | Focus Area |
| :--- | :--- | :--- | :--- | :--- |
| **Marlow** | Executive Management | Principal Architect & Lead Orchestrator | `gemini-4-argon` | Goal decomposition, DAG task graph planning, human merge review |
| **Tove** | Executive Management | Executive Supervisor & Workload Coordinator | `gemini-4-argon` | Cross-department workload balancing, bottleneck detection |
| **Juniper** | Research & Architecture | Lead Researcher & Requirements Analyst | `gemini-3.8-flash` | Technical specification, domain analysis, dependency RFCs |
| **Alder** | Research & Architecture | Principal Systems & Software Architect | `gemini-4-argon` | Module boundaries, schema design, microservice topology |
| **Kit** | Software Development | Senior Backend Engineer | `qwen3-coder-next` | High-throughput APIs, business logic, asynchronous pipelines |
| **Fern** | Software Development | Senior Frontend UI/UX Architect | `gemini-3.8-flash` | Design systems, responsive layouts, client accessibility |
| **Birch** | Software Development | Database & Persistence Architect | `qwen3-coder-30b` | Schema migrations, relational modeling, query optimization |
| **Wren** | Software Development | Frontend Component & State Engineer | `qwen3-coder-30b` | Client routing, UI components, state machines |
| **Reed** | Software Development | API Integration & Webhook Specialist | `qwen3-coder-30b` | External REST/gRPC clients, third-party integrations |
| **Finch** | Quality Assurance | QA Lead & Automated Test Specialist | `deepseek-v3.2` | Pytest generation, unit/integration verification |
| **Rowan** | Quality Assurance | Code Reviewer & Static Analysis Auditor | `llama-3.3-70b` | Syntax compliance, security antipatterns, refactoring |
| **Ash** | Quality Assurance | Performance Benchmarking Engineer | `llama-3.3-8b` | Latency profiling, memory benchmarks, stress testing |
| **Clover** | Quality Assurance | Automated Bug Triage & Self-Healing Dev | `qwen3-coder-next` | Test failure diagnosis, automatic syntax & test repairs |
| **Sable** | Security | Application Security (AppSec) Engineer | `llama-3.3-70b` | Secret scanning, dependency CVE audits, permission boundaries |
| **Moss** | Infrastructure & Ops | DevOps & Container Platform Engineer | `gemini-3.8-flash` | Dockerization, multi-stage builds, deployment manifests |
| **Maple** | Infrastructure & Ops | Data Pipelines & Telemetry Specialist | `gemini-3.8-flash` | Metrics aggregation, distributed tracing, log collectors |
| **Bramble** | AI & Machine Learning | ML Engineer & Vector Memory Specialist | `deepseek-v3.2` | Vector embeddings, semantic search, prompt tuning |
| **Piper** | Documentation | Lead Technical Writer & Knowledge Steward | `gemini-3.8-flash` | API references, architecture guides, onboarding manuals |

---

## 🧠 Centralized Multi-Provider Model Router

The model router (`marlow/ai/router.py`) abstracts multiple LLM providers behind a unified asynchronous streaming interface:

1. **Google GenAI**:
   - `gemini-4-argon`: Used for executive planning, system architecture, and human merge decisions.
   - `gemini-3.8-flash`: High-speed analysis for research, DevOps, and documentation.
2. **Hugging Face Hosted Inference** (Featherless AI / Together / HF Hub):
   - `qwen3-coder-next` & `qwen3-coder-30b`: Specialized coding and bug repair models.
   - `deepseek-v3.2`: Algorithmic reasoning and unit test synthesis.
   - `llama-3.3-70b` & `llama-3.3-8b`: Code review and performance analysis.
3. **Local Transformers**:
   - `gemma-4-e4b`: On-premise local inference fallback.
4. **Resilience & Governance**:
   - **Transparent Fallback**: Automatically cascades to `gemini-3.8-flash` when external providers encounter rate limits or connection errors.
   - **Dynamic Admin Reassignment**: Change any agent's active model on the fly through the Web Dashboard or REST API without restarting the application.
   - **Cost & Token Telemetry**: Tracks prompt tokens, completion tokens, call counts, latency, and estimated USD spend per model.

---

## 🎮 2D Minecraft Headquarters

Built with **Python Tkinter Canvas** and **HTML5 Canvas** without requiring Java, Minecraft Fabric, or 3D engine dependencies.

- **Minecraft HQ Map Engine**: Room-and-corridor layout, checkerboard wood/terracotta/quartz tiles, and JSON persistence (`data/worlds/default_hq.json`).
- **20 Architectural Rooms**: Executive suites, software bullpens, war rooms, QA labs, security vaults, and server facilities.
- **18 Animated 2D Pixel Agents**: Live character movement across rooms, floating speech bubbles, status nameplates, and animations (`walk`, `type`, `sit`, `think`, `talk`, `celebrate`, `idle`).
- **15 Interactive Terminals**:
  1. `console_terminal`: Global CLI & Organization goal dispatcher.
  2. `decision_podium`: Human decision gate review station.
  3. `task_board`: Real-time Kanban task board.
  4. `workstation_monitor`: Individual agent status & active code inspector.
  5. `memory_archive`: Vector memory knowledge browser.
  6. `merge_station`: Git worktree merge station.
  7. `ai_research_terminal`: Research & architecture query console.
  8. `dev_computer`: Direct code compilation and testing monitor.
  9. `qa_testing_lab`: Test runner and failure reproduction terminal.
  10. `security_vault`: AppSec audit reports and secret scan station.
  11. `devops_console`: Docker packaging and container deployment.
  12. `analytics_screen`: Live model router token and cost analytics.
  13. `comm_hub`: Cross-department broadcast communicator.
  14. `code_review_station`: Syntax and diff review terminal.
  15. `doc_archive`: Technical documentation viewer.

### 🕹️ In-Game Controls

| Key | Action |
| :--- | :--- |
| <kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd> | Move avatar |
| <kbd>Space</kbd> | Jump |
| <kbd>Shift</kbd> | Sprint |
| <kbd>Right Click</kbd> | Interact with terminal / place selected block |
| <kbd>Left Click</kbd> | Break voxel block |
| <kbd>1</kbd> - <kbd>9</kbd> | Select block from hotbar |
| <kbd>F5</kbd> | Toggle 1st Person / 3rd Person camera perspective |
| <kbd>E</kbd> / <kbd>Esc</kbd> | Open / Close in-game interactive terminal modal |

---

## 💻 Web Control Center Dashboard

Built with **React 19, TypeScript, Tailwind CSS, and Vite**, mounted directly into the FastAPI server:

- **Executive Overview**: System health, active agents, total tasks, and decision gates.
- **Agent Management View**: Live agent status with **Dynamic Model Switcher** dropdown.
- **Interactive Task Board**: Kanban swimlanes (`TODO`, `IN_PROGRESS`, `REVIEW`, `DONE`) and dependency DAG visualizer.
- **Code Reviewer**: Syntax diff viewer with explicit human merge approval gate.
- **Communication Hub**: Live agent message feed and cross-organization broadcast console.
- **System Monitoring**: Model router telemetry table with token usage and cost accounting.
- **2D Minecraft HQ Viewer**: Live interactive 2D HTML5 Canvas rendering of all 20 rooms and 18 walking agents.

---

## 🚀 Quickstart & Usage

### 1. Prerequisites

- **Python**: 3.10+ (Tested on Python 3.14 64-bit)
- **Node.js**: v18+ (Required only if rebuilding the React frontend)
- **Git**: Installed and available on your PATH

### 2. Environment Setup

Copy `.env.example` to `.env` and insert your API keys:

```bash
cp .env.example .env
```

```ini
# Google Gemini API Key
GEMINI_API_KEY=your_gemini_api_key_here

# Hugging Face API Token (Inference Providers & Hub)
HF_TOKEN=your_huggingface_token_here

# Server Settings
MARLOW_HOST=127.0.0.1
MARLOW_PORT=8000
MARLOW_WS_PORT=7878

# Database & Storage
DATABASE_URL=sqlite+aiosqlite:///./data/marlow.db
QDRANT_LOCAL_PATH=./data/qdrant_storage
```

### 3. Launch Modes

Use the unified master launcher `run_marlow.py`:

```bash
# Launch Full Organization (FastAPI Server + React Dashboard + 2D Minecraft HQ)
python run_marlow.py --all

# Launch Web Dashboard and FastAPI Server only (http://127.0.0.1:8000)
python run_marlow.py --server

# Launch Standalone 2D Minecraft Headquarters only
python run_marlow.py --game

# Run Headless Multi-Agent Orchestration Demo (Goal decomposition -> DAG tasks)
python run_marlow.py --headless

# Run Voxel Occlusion Profiler and Model Router Telemetry Check
python run_marlow.py --profile
```

---

## 🛡️ Security, Guardrails & Testing

Marlow AI enforces defense-in-depth across all agent activities:

1. **Path Traversal Protection**: All agent filesystem operations are strictly confined to isolated worktrees inside `.git/marlow_worktrees/`. Attempts to traverse (`../`, `C:\`, `/etc/passwd`) raise `ToolSecurityError`.
2. **Command Blacklist**: Dangerous host commands (`rm -rf`, `format`, `shutdown`, `stop-computer`, fork bombs, unauthorized piped scripts) are blocked before shell execution.
3. **AppSec Scanner**: Automated pattern recognition detects hardcoded credentials (AWS, Google AI, GitHub tokens, Stripe keys, RSA private keys) and hazardous dynamic calls (`eval`, `exec`).
4. **Human Merge Gate**: Agents cannot commit or merge dirty checkouts into the main branch without explicit human decision gate approval.
5. **Zero Credential Leaks**: All agent system prompts and `.env.example` templates are verified clean of credentials.

### Running the Test Suite

Marlow AI includes 77 automated unit and integration tests across 16 test suites:

```bash
python -m pytest -v
```

```
============================= 77 passed in 21.45s =============================
```

---

## 📜 License

MARLOW AI is released under the **Apache-2.0 License**.
