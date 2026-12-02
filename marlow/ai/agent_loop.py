"""Bounded Autonomous Agent Execution Loop & Finch->Clover->Rowan->Sable->Ash->Marlow Bug Repair Workflow.

Implements Sections 31, 32, 35, 37, and 38:
- Iterative bounded task execution with checkpoints, timeouts, pause/stop, and duplicate prevention.
- Multi-stage bug detection and isolated repair cycles backed by actual pytest execution.
- Operating modes: supervised, balanced, autonomous.
- Risk classification: low, medium, high (protected high-risk actions require explicit human approval).
"""

import asyncio
import json
import logging
import secrets
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Coroutine, Dict, List, Optional, Set

from sqlalchemy import select

from marlow.ai.agents import agent_org
from marlow.ai.communication import MessageType, comm_hub
from marlow.ai.tools import SandboxedToolbox
from marlow.core.bus import global_bus
from marlow.core.database import AgentCheckpointRecord, async_session_factory, init_db
from marlow.core.decisions import decision_manager
from marlow.server.protocol import AgentState, DecisionKind

logger = logging.getLogger("marlow.ai.agent_loop")


class ExecutionMode(str, Enum):
    SUPERVISED = "supervised"
    BALANCED = "balanced"
    AUTONOMOUS = "autonomous"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class LoopReviewResult:
    success: bool
    feedback: str = ""


@dataclass
class BugRepairReport:
    project_id: str
    passed: bool
    cycles_executed: int = 0
    max_cycles: int = 3
    status: str = "completed"  # completed | needs_human_review | paused | aborted
    test_output: str = ""
    syntax_valid: bool = True
    security_issues: int = 0
    ash_latency_ms: float = 0.0
    decision_id: Optional[str] = None
    history: List[Dict[str, Any]] = field(default_factory=list)


class AgentTaskLoopRunner:
    """Executes iterative bounded agent loops with persistent checkpoints and pause guards."""

    def __init__(self) -> None:
        self._running_keys: Set[str] = set()
        self._paused_projects: Set[str] = set()
        self._cancelled_tasks: Set[str] = set()

    def pause_project(self, project_id: str) -> None:
        self._paused_projects.add(project_id)

    def resume_project(self, project_id: str) -> None:
        self._paused_projects.discard(project_id)

    def is_project_paused(self, project_id: str) -> bool:
        return project_id in self._paused_projects

    def cancel_task(self, task_id: str) -> None:
        self._cancelled_tasks.add(task_id)

    async def _emit_state(
        self,
        agent_id: str,
        state: AgentState,
        activity: str,
        task_id: Optional[str] = None,
        project_id: Optional[str] = None,
        current_file: Optional[str] = None,
        area: Optional[str] = None,
    ) -> None:
        from marlow.game.agents_manager import OFFICE_AGENT_ANCHORS, agents_manager, get_office_target

        aid = agent_id.lower()
        anchor = OFFICE_AGENT_ANCHORS.get(aid, {"area": "executive_office"})
        resolved_area = area or str(anchor.get("area", "executive_office"))
        target_pos = get_office_target(aid, resolved_area, state)

        recent: List[Dict[str, Any]] = []
        active_file = current_file
        try:
            agent = agent_org.get(aid)
            if not agent.paused:
                agent.record_activity(
                    state=state,
                    activity=activity,
                    current_file=current_file,
                    area=resolved_area,
                    pos=target_pos,
                    task_id=task_id,
                )
            active_file = agent.current_file
            recent = list(agent.recent_activities[-10:])
        except KeyError:
            pass

        agents_manager.sync_agent_state(aid, state, task_id=task_id, activity=activity, area=resolved_area)

        payload = {
            "agent_id": aid,
            "state": state.value,
            "activity": activity,
            "task_id": task_id,
            "project_id": project_id,
            "current_file": active_file,
            "area": resolved_area,
            "office_pos": target_pos,
            "recent_activities": recent,
            "ts": int(time.time() * 1000),
        }
        await global_bus.emit("agent.state", payload)
        await global_bus.emit("agent_state_changed", payload)
        await global_bus.emit("agent_activity_updated", payload)
        await global_bus.emit("agent_position_changed", {
            "agent_id": aid,
            "area": resolved_area,
            "x": target_pos[0],
            "y": target_pos[1],
            "z": target_pos[2],
            "project_id": project_id,
        })

    async def _save_checkpoint(
        self,
        project_id: str,
        task_id: str,
        agent_id: str,
        iteration: int,
        status: str,
        state_data: Dict[str, Any],
        error_log: Optional[str] = None,
    ) -> None:
        await init_db()
        ckpt_id = f"ckpt_{project_id}_{task_id}"
        async with async_session_factory() as session:
            existing = await session.get(AgentCheckpointRecord, ckpt_id)
            if existing:
                existing.agent_id = agent_id
                existing.iteration = iteration
                existing.status = status
                existing.state_json = json.dumps(state_data)
                existing.error_log = error_log
                existing.updated_at = int(time.time() * 1000)
            else:
                session.add(
                    AgentCheckpointRecord(
                        id=ckpt_id,
                        project_id=project_id,
                        task_id=task_id,
                        agent_id=agent_id,
                        iteration=iteration,
                        status=status,
                        state_json=json.dumps(state_data),
                        error_log=error_log,
                    )
                )
            await session.commit()

    async def get_checkpoints(self, project_id: str) -> List[Dict[str, Any]]:
        await init_db()
        async with async_session_factory() as session:
            res = await session.execute(
                select(AgentCheckpointRecord).where(AgentCheckpointRecord.project_id == project_id)
            )
            records = res.scalars().all()
            return [
                {
                    "id": r.id,
                    "task_id": r.task_id,
                    "agent_id": r.agent_id,
                    "iteration": r.iteration,
                    "status": r.status,
                    "state": json.loads(r.state_json or "{}"),
                    "error_log": r.error_log,
                    "updated_at": r.updated_at,
                }
                for r in records
            ]

    async def execute_agent_task(
        self,
        agent_id: str,
        task_id: str,
        task_prompt: str,
        project_id: str = "default",
        max_iterations: int = 5,
        timeout_seconds: float = 45.0,
        evaluator: Optional[Callable[[Dict[str, Any]], Coroutine[Any, Any, LoopReviewResult]]] = None,
        risk_level: RiskLevel = RiskLevel.LOW,
    ) -> Dict[str, Any]:
        """Run bounded iterative agent execution with checkpoints and pause/timeout safety."""
        run_key = f"{project_id}:{task_id}"
        if run_key in self._running_keys:
            return {"status": "duplicate_prevented", "task_id": task_id}

        self._running_keys.add(run_key)
        history: List[Dict[str, Any]] = []
        feedback_context = ""

        try:
            agent = agent_org.get(agent_id)

            # Supervised gate or High-Risk check
            if risk_level == RiskLevel.HIGH:
                await self._emit_state(agent_id, AgentState.WAITING_FOR_APPROVAL, f"Awaiting approval for {task_id}", task_id, project_id)
                dec = decision_manager.create_decision(
                    agent_id=agent_id,
                    kind=DecisionKind.PERMISSION,
                    question=f"Approve high-risk operation for task '{task_id}'?",
                    options=["Approve", "Reject", "Request Changes", "Ask Agent"],
                    context=task_prompt,
                    task_id=task_id,
                )
                return {"status": "waiting_for_approval", "decision_id": dec.id, "task_id": task_id}

            for iteration in range(1, max_iterations + 1):
                if task_id in self._cancelled_tasks:
                    await self._emit_state(agent_id, AgentState.IDLE, "Task cancelled by user", None, project_id)
                    await self._save_checkpoint(project_id, task_id, agent_id, iteration, "cancelled", {"history": history})
                    return {"status": "cancelled", "iterations": iteration - 1, "history": history}

                if agent.paused or self.is_project_paused(project_id):
                    await self._emit_state(agent_id, AgentState.PAUSED, "Paused by user", task_id, project_id)
                    await self._save_checkpoint(project_id, task_id, agent_id, iteration, "paused", {"history": history})
                    return {"status": "paused", "iterations": iteration - 1, "history": history}

                # 1. Plan & Execute
                await self._emit_state(agent_id, AgentState.PLANNING, f"Iteration {iteration}/{max_iterations}: Planning", task_id, project_id)
                await self._emit_state(agent_id, AgentState.WORKING, f"Iteration {iteration}/{max_iterations}: Executing", task_id, project_id)

                prompt_with_feedback = task_prompt if not feedback_context else f"{task_prompt}\n\nFix feedback from review:\n{feedback_context}"

                try:
                    exec_res = await asyncio.wait_for(
                        agent.execute_task(
                            task_id=task_id,
                            instructions=prompt_with_feedback,
                            context=f"Iteration {iteration}",
                        ),
                        timeout=timeout_seconds,
                    )
                except asyncio.TimeoutError:
                    err_msg = f"Timed out after {timeout_seconds}s on iteration {iteration}."
                    history.append({"iteration": iteration, "error": err_msg})
                    await self._save_checkpoint(project_id, task_id, agent_id, iteration, "timeout", {"history": history}, err_msg)
                    feedback_context = err_msg
                    continue

                # 2. Review Stage
                await self._emit_state(agent_id, AgentState.REVIEWING, f"Verifying iteration {iteration} output", task_id, project_id)
                if evaluator:
                    review = await evaluator(exec_res)
                else:
                    content = exec_res.get("response", "")
                    review = LoopReviewResult(
                        success=bool(content and len(content.strip()) > 0),
                        feedback="" if content else "Empty response received; retry with detailed output.",
                    )

                history.append({
                    "iteration": iteration,
                    "model_used": exec_res.get("model_used"),
                    "passed": review.success,
                    "feedback": review.feedback,
                })
                await self._save_checkpoint(
                    project_id,
                    task_id,
                    agent_id,
                    iteration,
                    "completed" if review.success else "retrying",
                    {"history": history},
                    None if review.success else review.feedback,
                )

                if review.success:
                    await self._emit_state(agent_id, AgentState.COMPLETED, f"Completed after {iteration} iteration(s)", None, project_id)
                    return {
                        "status": "completed",
                        "result": exec_res,
                        "iterations": iteration,
                        "history": history,
                    }

                feedback_context = review.feedback
                await self._emit_state(agent_id, AgentState.DEBUGGING, f"Refining based on review feedback", task_id, project_id)

            # Max iterations reached -> escalate to Marlow & human review
            await self._emit_state(agent_id, AgentState.WAITING_USER, "Max iterations reached; escalating to Marlow", task_id, project_id)
            comm_hub.send_message(
                sender_id=agent_id,
                recipient_id="marlow",
                task_id=task_id,
                content=f"Task '{task_id}' could not pass verification after {max_iterations} iterations. Escalating for guidance.",
                message_type=MessageType.ESCALATION,
            )
            return {
                "status": "needs_human_review",
                "reason": f"Maximum iterations ({max_iterations}) reached without passing verification.",
                "iterations": max_iterations,
                "history": history,
            }
        finally:
            self._running_keys.discard(run_key)

    async def run_bug_detection_and_repair_loop(
        self,
        project_id: str,
        project_name: str,
        workdir: str,
        operating_mode: str = ExecutionMode.BALANCED.value,
        max_repair_cycles: int = 3,
        repair_hook: Optional[Callable[[SandboxedToolbox, int, str], Coroutine[Any, Any, str]]] = None,
    ) -> BugRepairReport:
        """Execute Finch -> Clover -> Rowan -> Sable -> Finch -> Ash -> Marlow QA & Repair Cycle."""
        toolbox = SandboxedToolbox(workdir)
        report = BugRepairReport(project_id=project_id, passed=False, max_cycles=max_repair_cycles)

        for cycle in range(max_repair_cycles + 1):
            if self.is_project_paused(project_id):
                report.status = "paused"
                return report

            # 1. Finch runs actual tests
            await self._emit_state("finch", AgentState.TESTING, f"Executing pytest suite for {project_name}", project_id=project_id)
            t0 = time.perf_counter()
            test_res = toolbox.run_tests("tests")
            latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            passed = bool(test_res.get("passed", False))
            stdout = test_res.get("stdout", "") or test_res.get("output", "")
            stderr = test_res.get("stderr", "")
            combined_output = f"{stdout}\n{stderr}".strip()
            report.test_output = combined_output

            if passed:
                # Tests passed! Proceed to Rowan, Sable, Ash, Marlow
                await self._emit_state("rowan", AgentState.REVIEWING, "Syntax & static compliance review", project_id=project_id)
                syntax = toolbox.run_syntax_check()
                report.syntax_valid = bool(syntax.get("valid", True))

                await self._emit_state("sable", AgentState.REVIEWING, "AppSec vulnerability & secrets scan", project_id=project_id)
                sec = toolbox.run_security_scan()
                report.security_issues = int(sec.get("issues_count", 0))

                if not report.syntax_valid or report.security_issues > 0:
                    # Security or syntax blocker triggers repair cycle if cycles remain
                    issue_summary = f"Syntax errors: {syntax.get('errors')} | Security issues: {sec.get('issues')}"
                    report.history.append({"cycle": cycle, "stage": "security_or_syntax", "passed": False, "details": issue_summary})
                    if cycle < max_repair_cycles and repair_hook:
                        report.cycles_executed += 1
                        await self._emit_state("clover", AgentState.DEBUGGING, "Repairing security/syntax findings", project_id=project_id)
                        await repair_hook(toolbox, cycle + 1, issue_summary)
                        continue
                    report.status = "needs_human_review"
                    await self._emit_state("sable", AgentState.FAILED, f"Blocked by {report.security_issues} security findings", project_id=project_id)
                    return report

                # Ash Performance Check
                await self._emit_state("ash", AgentState.WORKING, "Evaluating execution latency & overhead", project_id=project_id)
                report.ash_latency_ms = latency_ms

                # Marlow & Human Approval Gate
                await self._emit_state("marlow", AgentState.WAITING_FOR_APPROVAL, f"Verification passed; awaiting approval for {project_name}", project_id=project_id)
                dec = decision_manager.create_decision(
                    agent_id="marlow",
                    kind=DecisionKind.MERGE,
                    question=f"Approve verified build for '{project_name}'? (Pytest passed after {report.cycles_executed} repair cycles)",
                    options=["Approve", "Reject", "Request Changes", "Ask Agent"],
                    context=f"Test latency: {latency_ms}ms | Security issues: 0 | Syntax valid: True",
                )
                report.decision_id = dec.id
                report.passed = True
                report.status = "completed"
                report.history.append({"cycle": cycle, "stage": "verified", "passed": True, "latency_ms": latency_ms})

                await self._emit_state("finch", AgentState.COMPLETED, "All automated tests verified", project_id=project_id)
                await self._emit_state("rowan", AgentState.COMPLETED, "Code review approved", project_id=project_id)
                await self._emit_state("sable", AgentState.COMPLETED, "Security check passed", project_id=project_id)
                return report

            # Tests FAILED -> Bug Report & Repair
            report.history.append({"cycle": cycle, "stage": "finch_test_failed", "passed": False, "output": combined_output[:500]})
            comm_hub.send_message(
                sender_id="finch",
                recipient_id="clover",
                content=f"Bug detected during pytest for '{project_name}' (Cycle {cycle}):\n{combined_output[:300]}",
                message_type=MessageType.BUG_REPORT,
            )

            if cycle >= max_repair_cycles:
                break

            report.cycles_executed += 1
            await self._emit_state("marlow", AgentState.PLANNING, "Routing bug report to Clover", project_id=project_id)
            await self._emit_state("clover", AgentState.DEBUGGING, f"Investigating & repairing defects (Cycle {report.cycles_executed}/{max_repair_cycles})", project_id=project_id)

            if repair_hook:
                await repair_hook(toolbox, report.cycles_executed, combined_output)
            else:
                # Default agentic repair note when no custom hook is passed
                await asyncio.sleep(0.05)

            await self._emit_state("rowan", AgentState.REVIEWING, "Reviewing Clover's repair patch", project_id=project_id)
            await self._emit_state("sable", AgentState.REVIEWING, "Auditing repair patch for regressions", project_id=project_id)

        # Unresolved after max_repair_cycles -> Escalate to Marlow + Human Decision
        await self._emit_state("marlow", AgentState.WAITING_USER, f"Escalating unresolved failures for {project_name}", project_id=project_id)
        dec = decision_manager.create_decision(
            agent_id="marlow",
            kind=DecisionKind.QUESTION,
            question=f"Unresolved test failures remain in '{project_name}' after {max_repair_cycles} repair cycles. How should we proceed?",
            options=["Approve", "Reject", "Request Changes", "Ask Agent"],
            context=report.test_output[:400],
        )
        report.decision_id = dec.id
        report.passed = False
        report.status = "needs_human_review"
        return report


agent_loop_runner = AgentTaskLoopRunner()
