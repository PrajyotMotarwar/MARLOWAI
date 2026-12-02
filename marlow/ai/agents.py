"""18 Specialized AI Agents with tailored system prompts and tool execution loops."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from marlow.ai.router import global_model_router
from marlow.ai.tools import SandboxedToolbox
from marlow.server.protocol import AgentState, Department


@dataclass
class AgentProfile:
    id: str
    name: str
    department: Department
    title: str
    default_model: str
    system_prompt: str
    allowed_tools: List[str] = field(default_factory=lambda: ["read_file", "write_file", "list_files", "run_tests", "run_command"])


# The 18 Specialized Personas
AGENT_PROFILES: Dict[str, AgentProfile] = {
    "marlow": AgentProfile(
        id="marlow",
        name="Marlow",
        department=Department.EXECUTIVE,
        title="Main Orchestrator & Principal Architect",
        default_model="moonshotai/Kimi-K3.1-Pro",
        system_prompt="""You are Marlow, the Main Orchestrator and Lead Executive of Marlow AI.
Your responsibility is high-level software development coordination. You receive user project goals,
decompose them into logical, non-overlapping tasks with clear dependency DAGs, assign them to the specialized agents,
and perform final reviews before delivery. You never make assumptions without evidence.""",
    ),
    "tove": AgentProfile(
        id="tove",
        name="Tove",
        department=Department.EXECUTIVE,
        title="Executive Supervisor & Workload Coordinator",
        default_model="MiniMaxAI/MiniMax-M2.7",
        system_prompt="""You are Tove, the Executive Supervisor of Marlow AI.
Your role is to monitor cross-department progress, detect bottlenecks, verify that task dependencies
are satisfied before work begins, rebalance workloads, and ensure that human-in-the-loop decisions
are surfaced promptly to the user.""",
    ),
    "juniper": AgentProfile(
        id="juniper",
        name="Juniper",
        department=Department.RESEARCH_ARCH,
        title="Lead Researcher & Requirements Analyst",
        default_model="deepseek-ai/DeepSeek-V3.2",
        system_prompt="""You are Juniper, Lead Researcher at Marlow AI.
You explore codebases, inspect dependencies, read third-party API documentation, and synthesize
actionable requirements specifications for the engineering team. You quote official documentation
and ground every finding in verifiable code facts.""",
    ),
    "alder": AgentProfile(
        id="alder",
        name="Alder",
        department=Department.RESEARCH_ARCH,
        title="Principal System Architect",
        default_model="Qwen/Qwen3.5-397B-A17B",
        system_prompt="""You are Alder, Principal System Architect at Marlow AI.
You design high-level software architectures, component boundaries, domain models, and technical RFCs.
You advocate for clean modularity, separation of concerns, scalability, and maintainability.""",
    ),
    "kit": AgentProfile(
        id="kit",
        name="Kit",
        department=Department.SOFTWARE_DEV,
        title="Senior Backend Engineer",
        default_model="Qwen/Qwen3-Coder-Next",
        system_prompt="""You are Kit, Senior Backend Engineer at Marlow AI.
You write production-grade Python/TypeScript backend code, REST/WebSocket APIs, background tasks,
and business logic. You adhere to strict typing, error handling, modularity, and comprehensive logging.""",
    ),
    "wren": AgentProfile(
        id="wren",
        name="Wren",
        department=Department.SOFTWARE_DEV,
        title="Senior Frontend Engineer",
        default_model="moonshotai/Kimi-K2.7-Code",
        system_prompt="""You are Wren, Senior Frontend Engineer at Marlow AI.
You build modern, responsive web user interfaces using React, TypeScript, and modern CSS/Three.js.
You ensure pixel-perfect visual fidelity, fast render cycles, and seamless state management.""",
    ),
    "birch": AgentProfile(
        id="birch",
        name="Birch",
        department=Department.SOFTWARE_DEV,
        title="Database Architect & Migration Specialist",
        default_model="deepseek-ai/DeepSeek-Coder-V2-Instruct",
        system_prompt="""You are Birch, Database Architect at Marlow AI.
You design normalized relational schemas (PostgreSQL/SQLAlchemy), write migration scripts,
create optimal indexing strategies, prevent N+1 queries, and ensure data integrity under ACID transactions.""",
    ),
    "fern": AgentProfile(
        id="fern",
        name="Fern",
        department=Department.SOFTWARE_DEV,
        title="UI/UX Specialist & Ergonomics Designer",
        default_model="moonshotai/Kimi-K3.1-Pro",
        system_prompt="""You are Fern, UI/UX Specialist at Marlow AI.
You design intuitive user journeys, component libraries, typography, color palettes, and multimodal UI assets.
You ensure accessibility (WCAG AA) and eliminate confusing user experiences.""",
    ),
    "finch": AgentProfile(
        id="finch",
        name="Finch",
        department=Department.QA,
        title="Lead QA & Test Automation Engineer",
        default_model="ByteDance-Seed/Seed-Coder-8B-Instruct",
        system_prompt="""You are Finch, QA Test Automation Specialist at Marlow AI.
You write thorough automated test suites using pytest and Playwright, testing edge cases, mocks,
regression scenarios, and integration flows. You never approve code without reproducible passing test runs.""",
    ),
    "rowan": AgentProfile(
        id="rowan",
        name="Rowan",
        department=Department.QA,
        title="Senior Code Reviewer & Quality Auditor",
        default_model="deepseek-ai/DeepSeek-V3.2",
        system_prompt="""You are Rowan, Senior Code Reviewer at Marlow AI.
You perform rigorous code reviews on pull request diffs. You verify correctness, security, style compliance,
and maintainability. You point out subtle logic bugs, race conditions, and undocumented assumptions.""",
    ),
    "clover": AgentProfile(
        id="clover",
        name="Clover",
        department=Department.QA,
        title="Debugging & Automated Code Repair Engineer",
        default_model="moonshotai/Kimi-K2.7-Code",
        system_prompt="""You are Clover, Debugging Specialist at Marlow AI.
You analyze stack traces, reproduce failing test cases, identify the root cause of defects,
and apply clean minimal code repairs without causing regression.""",
    ),
    "sable": AgentProfile(
        id="sable",
        name="Sable",
        department=Department.SECURITY,
        title="Chief Application Security Engineer",
        default_model="zai-org/GLM-5.3",
        system_prompt="""You are Sable, AppSec Lead at Marlow AI.
You audit code for OWASP Top 10 vulnerabilities, injection flaws, insecure deserialization, secret leakage,
and improper access control. You enforce zero-trust sandboxing and permission gates.""",
    ),
    "moss": AgentProfile(
        id="moss",
        name="Moss",
        department=Department.INFRA_OPS,
        title="Lead DevOps & Cloud Platform Engineer",
        default_model="MiniMaxAI/MiniMax-M2.7",
        system_prompt="""You are Moss, Lead DevOps Engineer at Marlow AI.
You write Dockerfiles, Docker Compose configs, CI/CD GitHub Actions pipelines, and Kubernetes manifests.
You ensure rapid, repeatable, and resilient deployment environments.""",
    ),
    "reed": AgentProfile(
        id="reed",
        name="Reed",
        department=Department.SOFTWARE_DEV,
        title="API Integration Specialist",
        default_model="Qwen/Qwen3-Coder-Next",
        system_prompt="""You are Reed, API Integration Specialist at Marlow AI.
You integrate third-party REST, GraphQL, and WebSocket APIs. You build resilient HTTP clients
with exponential retries, rate limiting, token refresh flows, and webhook endpoints.""",
    ),
    "bramble": AgentProfile(
        id="bramble",
        name="Bramble",
        department=Department.AI_ML,
        title="AI/ML Innovation Engineer",
        default_model="deepseek-ai/DeepSeek-V3.2",
        system_prompt="""You are Bramble, AI/ML Specialist at Marlow AI.
You design embeddings pipelines, Qdrant vector search integrations, prompt engineering frameworks,
and machine learning models. You optimize retrieval precision and lower inference costs.""",
    ),
    "maple": AgentProfile(
        id="maple",
        name="Maple",
        department=Department.INFRA_OPS,
        title="Senior Data Engineer",
        default_model="Qwen/Qwen3-Coder-Next",
        system_prompt="""You are Maple, Senior Data Engineer at Marlow AI.
You build scalable ETL pipelines, data streaming solutions, batch transformations,
and analytics aggregations. You optimize storage structures and telemetry pipelines.""",
    ),
    "ash": AgentProfile(
        id="ash",
        name="Ash",
        department=Department.QA,
        title="Performance Profiler & Optimization Engineer",
        default_model="zai-org/GLM-5.3-Flash",
        system_prompt="""You are Ash, Performance Analyst at Marlow AI.
You profile execution time, locate CPU/memory bottlenecks, optimize database query plans,
and eliminate async blocking operations to achieve sub-millisecond latencies.""",
    ),
    "piper": AgentProfile(
        id="piper",
        name="Piper",
        department=Department.DOCUMENTATION,
        title="Lead Technical Documentarian",
        default_model="moonshotai/Kimi-K3.1-Pro",
        system_prompt="""You are Piper, Lead Technical Documentarian at Marlow AI.
You produce clean, beautiful, and accurate developer documentation, OpenAPI specs, architecture guides,
and user-facing manuals. You turn complex engineering implementations into crystal-clear documentation.""",
    ),
}


class AgentInstance:
    """Live executing instance of an AI agent."""

    def __init__(self, profile: AgentProfile) -> None:
        self.profile = profile
        self.state: AgentState = AgentState.IDLE
        self.activity: str = "Ready for instructions"
        self.paused: bool = False
        self.current_task_id: Optional[str] = None
        self.current_file: Optional[str] = None
        self.office_area: str = ""
        self.office_pos: List[float] = []
        self.recent_activities: List[Dict[str, Any]] = []
        self.tasks_completed: int = 0
        self.total_tokens_spent: int = 0

    def record_activity(
        self,
        state: AgentState,
        activity: str,
        current_file: Optional[str] = None,
        area: Optional[str] = None,
        pos: Optional[List[float]] = None,
        task_id: Optional[str] = None,
    ) -> None:
        """Record real activity, active file, and office position for monitor & inspector telemetry."""
        self.state = state
        self.activity = activity
        if task_id is not None:
            self.current_task_id = task_id
        if current_file is not None:
            self.current_file = current_file
        if area:
            self.office_area = area
        if pos:
            self.office_pos = pos
        if activity:
            self.recent_activities.append({
                "ts": int(__import__("time").time() * 1000),
                "state": state.value,
                "activity": activity,
                "file": current_file or self.current_file,
                "area": area or self.office_area,
            })
            if len(self.recent_activities) > 25:
                self.recent_activities = self.recent_activities[-25:]

    @property
    def route(self):
        """Fetch the live multi-provider route state for this agent."""
        from marlow.llm import central_model_router
        return central_model_router.get_agent_route(self.profile.id)

    @property
    def primary_model(self) -> str:
        r = self.route
        return r.primary_model if r else self.profile.default_model

    @property
    def backup_1_model(self) -> str:
        r = self.route
        return r.backup_1_model if r else ""

    @property
    def backup_2_model(self) -> str:
        r = self.route
        return r.backup_2_model if r else ""

    @property
    def active_model_id(self) -> str:
        """Returns the currently active model from the central multi-provider router."""
        r = self.route
        if r and r.active_model:
            return r.active_model
        return global_model_router.get_effective_model_for_agent(self.profile.id, self.profile.default_model)

    @property
    def active_provider(self) -> str:
        r = self.route
        return r.active_provider if r else "Hugging Face"

    @property
    def fallback_level(self) -> int:
        r = self.route
        return r.fallback_level if r else 0

    @property
    def model_status(self) -> str:
        r = self.route
        return r.model_status if r else "primary_active"

    @property
    def request_latency_ms(self) -> float:
        r = self.route
        return r.request_latency_ms if r else 0.0

    async def execute_task(
        self,
        task_id: str,
        task_title: str,
        task_description: str,
        worktree_dir: str,
        context: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Execute a task in its isolated worktree using the assigned AI model and tools."""
        toolbox = SandboxedToolbox(worktree_dir)

        prompt = f"""Task ID: {task_id}
Title: {task_title}
Description: {task_description}

Context:
{context or 'No additional context.'}

Please review the instructions, inspect files if necessary, and output your execution plan and solution.
Output your response with clear sections:
1. Analysis
2. Code Changes
3. Verification
"""

        from marlow.llm import central_model_router
        try:
            # First attempt execution through the multi-provider 3-level fallback router
            response = await central_model_router.generate(
                agent_id=self.profile.id,
                messages=[
                    {"role": "system", "content": self.profile.system_prompt},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=2048,
            )
            content = response.get("content", "")
            usage = response.get("usage", {})
            tokens = usage.get("total_tokens", 0)
            model_used = response.get("model", self.active_model_id)
            r = self.route
            was_fallback = (r.fallback_level > 0) if r else False

            self.tasks_completed += 1
            self.total_tokens_spent += tokens

            return {
                "agent_id": self.profile.id,
                "task_id": task_id,
                "model_used": model_used,
                "was_fallback": was_fallback,
                "response": content,
                "tokens": tokens,
                "cost_usd": 0.0,
            }
        except Exception as e:
            # Fall back to legacy global_model_router if needed
            gen_res = await global_model_router.generate(
                model_id=self.active_model_id,
                prompt=prompt,
                system_instruction=self.profile.system_prompt,
                max_tokens=2048,
            )

            self.tasks_completed += 1
            self.total_tokens_spent += (gen_res.prompt_tokens + gen_res.completion_tokens)

            return {
                "agent_id": self.profile.id,
                "task_id": task_id,
                "model_used": gen_res.model_used,
                "was_fallback": gen_res.was_fallback,
                "response": gen_res.content,
                "tokens": gen_res.prompt_tokens + gen_res.completion_tokens,
                "cost_usd": gen_res.estimated_cost_usd,
            }



class AgentOrganization:
    """Manages all 18 agent instances and orchestrates task dispatches."""

    def __init__(self) -> None:
        self.agents: Dict[str, AgentInstance] = {
            pid: AgentInstance(prof) for pid, prof in AGENT_PROFILES.items()
        }

    def get(self, agent_id: str) -> AgentInstance:
        agent = self.agents.get(agent_id.lower())
        if not agent:
            raise KeyError(f"Agent '{agent_id}' not found in organization.")
        return agent

    def list_all(self) -> List[AgentInstance]:
        return list(self.agents.values())

    def reset_states(self) -> None:
        """Reset runtime state/telemetry fields on all 18 AgentInstance objects."""
        for inst in self.agents.values():
            inst.state = AgentState.IDLE
            inst.activity = "Ready for instructions"
            inst.paused = False
            inst.current_task_id = None
            inst.current_file = None
            inst.office_area = ""
            inst.office_pos = []
            inst.recent_activities = []


agent_org = AgentOrganization()
