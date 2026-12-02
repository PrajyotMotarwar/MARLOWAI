"""Multi-Agent Orchestration, Parallel Pipeline Dispatch, and Collaboration Engine."""

import asyncio
import logging
from typing import Any, Dict, List, Optional
from marlow.ai.agents import agent_org
from marlow.ai.communication import comm_hub, MessageType
from marlow.core.bus import global_bus
from marlow.core.gitsafety import GitWorktreeManager
from marlow.core.taskgraph import TaskGraph, global_task_graph
from marlow.server.protocol import AgentState, Department, Goal, GoalStatus, Task, TaskStatus

logger = logging.getLogger("marlow.ai.orchestrator")


class MultiAgentOrchestrator:
    """Coordinates all 18 agents, task decomposition, parallel pipeline dispatch, and structured handoffs."""

    def __init__(self, task_graph: TaskGraph, worktree_manager: Optional[GitWorktreeManager] = None) -> None:
        self.task_graph = task_graph
        self.worktree_manager = worktree_manager
        self.active_goals: Dict[str, Goal] = {}
        self._goal_counter: int = 1

    def create_goal(self, title: str, description: Optional[str] = None) -> Goal:
        """Create and track a top-level software engineering goal."""
        goal_id = f"g{self._goal_counter}"
        self._goal_counter += 1

        goal = Goal(
            id=goal_id,
            title=title,
            description=description,
            status=GoalStatus.PLANNING,
        )
        self.active_goals[goal_id] = goal
        return goal

    async def plan_and_decompose_goal(self, goal_id: str, requirement_prompt: str) -> List[Task]:
        """Marlow leads requirements decomposition into structured DAG tasks with dependency handoffs."""
        goal = self.active_goals.get(goal_id)
        if not goal:
            goal = self.create_goal(title="Software Project Goal", description=requirement_prompt)

        # Notify organization that Marlow is planning
        await global_bus.emit("agent.state", {
            "agent_id": "marlow",
            "state": AgentState.THINKING.value,
            "activity": "Decomposing goal into engineering pipeline",
        })

        # Structured standard 18-step engineering pipeline representing cross-department collaboration
        planned_tasks = [
            # 1. Research (Juniper)
            {
                "title": f"Requirements Research: {goal.title}",
                "assignee": "juniper",
                "department": Department.RESEARCH_ARCH,
                "deps": [],
                "priority": 100,
            },
            # 2. System Architecture RFC (Alder)
            {
                "title": "System Architecture RFC & Module Boundaries",
                "assignee": "alder",
                "department": Department.RESEARCH_ARCH,
                "deps": [0],  # depends on Research
                "priority": 95,
            },
            # 3. Database Schema (Birch)
            {
                "title": "Database Schema & Migration Models",
                "assignee": "birch",
                "department": Department.SOFTWARE_DEV,
                "deps": [1],  # depends on Architecture
                "priority": 90,
            },
            # 4. Backend Core API (Kit)
            {
                "title": "Backend Core APIs & Business Logic",
                "assignee": "kit",
                "department": Department.SOFTWARE_DEV,
                "deps": [2],  # depends on DB Schema
                "priority": 85,
            },
            # 5. UI/UX Design System (Fern)
            {
                "title": "UI/UX Design System & Component Guidelines",
                "assignee": "fern",
                "department": Department.SOFTWARE_DEV,
                "deps": [1],  # depends on Architecture (runs in parallel with DB/Backend!)
                "priority": 85,
            },
            # 6. Frontend Interface (Wren)
            {
                "title": "Frontend Interface & Web Components",
                "assignee": "wren",
                "department": Department.SOFTWARE_DEV,
                "deps": [4],  # depends on UI/UX Design
                "priority": 80,
            },
            # 7. API Client & Webhooks (Reed)
            {
                "title": "API Client Integration & Webhooks",
                "assignee": "reed",
                "department": Department.SOFTWARE_DEV,
                "deps": [3],  # depends on Backend
                "priority": 80,
            },
            # 8. AI/ML Functionality (Bramble)
            {
                "title": "Vector Embeddings & AI Search Pipeline",
                "assignee": "bramble",
                "department": Department.AI_ML,
                "deps": [3],  # depends on Backend
                "priority": 75,
            },
            # 9. Data Pipeline & Telemetry (Maple)
            {
                "title": "Data Pipeline ETL & Telemetry Aggregator",
                "assignee": "maple",
                "department": Department.INFRA_OPS,
                "deps": [3],  # depends on Backend
                "priority": 75,
            },
            # 10. Automated Testing (Finch)
            {
                "title": "Automated Pytest & Integration Test Suite",
                "assignee": "finch",
                "department": Department.QA,
                "deps": [3, 5, 6],  # depends on Backend, Frontend, and API Client
                "priority": 70,
            },
            # 11. Code Review (Rowan)
            {
                "title": "Code Quality Review & Style Compliance",
                "assignee": "rowan",
                "department": Department.QA,
                "deps": [9],  # depends on Testing
                "priority": 65,
            },
            # 12. Security Audit (Sable)
            {
                "title": "AppSec Vulnerability & Permission Boundary Audit",
                "assignee": "sable",
                "department": Department.SECURITY,
                "deps": [10],  # depends on Code Review
                "priority": 60,
            },
            # 13. Performance Analysis (Ash)
            {
                "title": "Performance Profiling & Latency Optimization",
                "assignee": "ash",
                "department": Department.QA,
                "deps": [10],  # depends on Code Review
                "priority": 60,
            },
            # 14. Deployment & Infrastructure (Moss)
            {
                "title": "Docker Packaging & Production Deployment Config",
                "assignee": "moss",
                "department": Department.INFRA_OPS,
                "deps": [11, 12],  # depends on Security & Performance
                "priority": 55,
            },
            # 15. Documentation (Piper)
            {
                "title": "Developer Manual, API Spec & Documentation",
                "assignee": "piper",
                "department": Department.DOCUMENTATION,
                "deps": [13],  # depends on Deployment
                "priority": 50,
            },
            # 16. Final Acceptance Signoff (Marlow)
            {
                "title": "Final Architectural & Deliverable Signoff",
                "assignee": "marlow",
                "department": Department.EXECUTIVE,
                "deps": [14],  # depends on Docs
                "priority": 40,
            },
        ]

        created_tasks: List[Task] = []
        task_id_map: Dict[int, str] = {}

        for idx, item in enumerate(planned_tasks):
            resolved_deps = [task_id_map[d_idx] for d_idx in item["deps"] if d_idx in task_id_map]
            task = self.task_graph.create_task(
                title=item["title"],
                description=f"Automated pipeline task for {item['assignee']}",
                deps=resolved_deps,
                assignee=item["assignee"],
                department=item["department"],
                goal_id=goal_id,
                priority=item["priority"],
                created_by="marlow",
            )
            task_id_map[idx] = task.id
            created_tasks.append(task)
            goal.tasks.append(task.id)

        goal.status = GoalStatus.ACTIVE

        # Tove broadcasts goal launch
        comm_hub.send_message(
            sender_id="tove",
            recipient_id="all",
            content=f"Goal '{goal.title}' is active. {len(created_tasks)} tasks registered across all departments.",
            message_type=MessageType.STATUS_UPDATE,
        )

        return created_tasks

    async def execute_ready_tasks(self, base_workdir: str) -> List[Dict[str, Any]]:
        """Identify all unblocked tasks and dispatch them concurrently in parallel."""
        ready_tasks = self.task_graph.get_ready_tasks()
        if not ready_tasks:
            return []

        logger.info(f"Dispatching {len(ready_tasks)} parallel ready tasks...")

        # Run unblocked tasks concurrently
        dispatch_coros = [self._execute_single_task(t, base_workdir) for t in ready_tasks]
        results = await asyncio.gather(*dispatch_coros, return_exceptions=True)

        valid_results = []
        for r in results:
            if isinstance(r, Exception):
                logger.error(f"Task dispatch error: {r}")
            else:
                valid_results.append(r)

        return valid_results

    async def _execute_single_task(self, task: Task, base_workdir: str) -> Dict[str, Any]:
        """Execute a single task with worktree isolation, live agent state sync, and structured handoff."""
        agent_id = task.assignee or "marlow"
        agent = agent_org.get(agent_id)

        # 1. Transition task to DOING & update agent state
        self.task_graph.transition(task.id, TaskStatus.DOING)
        await global_bus.emit("agent.state", {
            "agent_id": agent_id,
            "state": AgentState.EDITING.value,
            "activity": f"Working on {task.title[:35]}",
            "task_id": task.id,
        })

        # 2. Setup isolated worktree if git manager is available
        worktree_path = base_workdir
        if self.worktree_manager:
            try:
                wt = self.worktree_manager.create_worktree(agent_id, task.id)
                worktree_path = wt.path
                self.task_graph.update_task(task.id, worktree=wt.id, branch=wt.branch)
            except Exception as e:
                logger.warning(f"Worktree creation note ({e}), using working dir: {base_workdir}")

        # 3. Collect upstream dependency handoff notes for shared context
        handoff_notes = []
        for dep_id in task.deps:
            notes = comm_hub.get_task_handoffs(dep_id)
            for n in notes:
                handoff_notes.append(f"[{dep_id} by {n.sender_id}]: {n.content}")

        context_str = "\n".join(handoff_notes) if handoff_notes else "First pipeline phase."

        # 4. Agent executes task with assigned model
        exec_result = await agent.execute_task(
            task_id=task.id,
            task_title=task.title,
            task_description=task.description or "",
            worktree_dir=worktree_path,
            context=context_str,
        )

        # 5. Commit changes to worktree
        commit_sha = "local_exec"
        if self.worktree_manager and task.worktree:
            try:
                commit_sha = self.worktree_manager.commit_worktree(
                    task.worktree,
                    f"Agent {agent_id.capitalize()}: {task.title}"
                )
            except Exception as e:
                logger.warning(f"Worktree commit note: {e}")

        # 6. Structured Handoff Message
        comm_hub.send_message(
            sender_id=agent_id,
            recipient_id="all",
            task_id=task.id,
            content=f"Completed {task.title}. Commit: {commit_sha}",
            message_type=MessageType.HANDOVER,
        )

        # 7. Move task to REVIEW or DONE
        self.task_graph.transition(task.id, TaskStatus.REVIEW)
        self.task_graph.transition(task.id, TaskStatus.DONE)
        self.task_graph.update_task(task.id, summary=f"Executed by {agent_id} via {exec_result['model_used']}.")

        # 8. Reset agent state to IDLE or CELEBRATING
        await global_bus.emit("agent.state", {
            "agent_id": agent_id,
            "state": AgentState.CELEBRATING.value,
            "activity": f"Finished {task.title[:35]}",
            "task_id": None,
        })

        return {
            "task_id": task.id,
            "agent_id": agent_id,
            "status": "done",
            "commit": commit_sha,
            "model_used": exec_result["model_used"],
        }


multi_agent_orchestrator = MultiAgentOrchestrator(task_graph=global_task_graph)
orchestrator = multi_agent_orchestrator
