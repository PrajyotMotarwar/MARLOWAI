"""Directed Acyclic Graph (DAG) Task Engine for Marlow AI."""

import time
from typing import Dict, List, Optional, Set
from marlow.core.bus import global_bus
from marlow.server.protocol import CiStatus, Department, Task, TaskStatus


class TaskError(Exception):
    """Raised when an invalid task operation is attempted."""
    pass


class TaskGraph:
    """Manages tasks, dependency graphs, cycle validation, and state transitions."""

    def __init__(self) -> None:
        self._tasks: Dict[str, Task] = {}
        self._counter: int = 1

    def list_tasks(self) -> List[Task]:
        """Return all tasks."""
        return list(self._tasks.values())

    def get_task(self, task_id: str) -> Optional[Task]:
        """Fetch task by ID."""
        return self._tasks.get(task_id)

    def require_task(self, task_id: str) -> Task:
        """Fetch task by ID or raise TaskError."""
        task = self.get_task(task_id)
        if not task:
            raise TaskError(f"Task '{task_id}' not found.")
        return task

    def create_task(
        self,
        title: str,
        description: Optional[str] = None,
        deps: Optional[List[str]] = None,
        assignee: Optional[str] = None,
        department: Optional[Department] = None,
        repo_id: Optional[str] = None,
        goal_id: Optional[str] = None,
        priority: int = 0,
        start_branch: Optional[str] = None,
        created_by: str = "user",
    ) -> Task:
        """Create and register a new task in the graph."""
        title = title.strip()
        if not title:
            raise TaskError("Task title cannot be empty.")

        resolved_deps: List[str] = list(set(deps or []))
        for dep_id in resolved_deps:
            if dep_id not in self._tasks:
                raise TaskError(f"Dependency task '{dep_id}' does not exist.")

        task_id = f"t{self._counter}"
        self._counter += 1

        now = int(time.time() * 1000)
        task = Task(
            id=task_id,
            title=title,
            description=description,
            status=TaskStatus.TODO,
            assignee=assignee,
            department=department,
            deps=resolved_deps,
            repo_id=repo_id,
            goal_id=goal_id,
            priority=priority,
            start_branch=start_branch,
            ci=CiStatus.UNKNOWN,
            created_by=created_by,
            created_at=now,
            updated_at=now,
        )

        self._tasks[task_id] = task
        # Emit event asynchronously in background
        self._emit_update("task.created", task)
        return task

    def update_task(
        self,
        task_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        deps: Optional[List[str]] = None,
        assignee: Optional[str] = None,
        department: Optional[Department] = None,
        priority: Optional[int] = None,
        branch: Optional[str] = None,
        worktree: Optional[str] = None,
        ci: Optional[CiStatus] = None,
        blocked_reason: Optional[str] = None,
        summary: Optional[str] = None,
    ) -> Task:
        """Update metadata on an existing task."""
        task = self.require_task(task_id)

        if deps is not None:
            clean_deps = list(set(deps))
            if task_id in clean_deps:
                raise TaskError(f"Task '{task_id}' cannot depend on itself.")
            for dep_id in clean_deps:
                if dep_id not in self._tasks:
                    raise TaskError(f"Dependency '{dep_id}' does not exist.")
            if self._would_cycle(task_id, clean_deps):
                raise TaskError(f"Circular dependency detected involving task '{task_id}'.")
            task.deps = clean_deps

        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
        if assignee is not None:
            task.assignee = assignee
        if department is not None:
            task.department = department
        if priority is not None:
            task.priority = priority
        if branch is not None:
            task.branch = branch
        if worktree is not None:
            task.worktree = worktree
        if ci is not None:
            task.ci = ci
        if blocked_reason is not None:
            task.blocked_reason = blocked_reason
        if summary is not None:
            task.summary = summary

        task.updated_at = int(time.time() * 1000)
        self._emit_update("task.updated", task)
        return task

    def transition(self, task_id: str, new_status: TaskStatus) -> Task:
        """Execute validated state machine transition."""
        task = self.require_task(task_id)
        current = task.status

        valid_transitions = {
            TaskStatus.TODO: {TaskStatus.DOING, TaskStatus.BLOCKED, TaskStatus.CANCELLED, TaskStatus.DONE},
            TaskStatus.DOING: {TaskStatus.REVIEW, TaskStatus.BLOCKED, TaskStatus.TODO, TaskStatus.DONE, TaskStatus.CANCELLED},
            TaskStatus.REVIEW: {TaskStatus.DONE, TaskStatus.DOING, TaskStatus.BLOCKED, TaskStatus.TODO, TaskStatus.CANCELLED},
            TaskStatus.BLOCKED: {TaskStatus.TODO, TaskStatus.DOING, TaskStatus.CANCELLED, TaskStatus.REVIEW},
            TaskStatus.DONE: {TaskStatus.TODO},
            TaskStatus.CANCELLED: {TaskStatus.TODO},
        }

        if new_status not in valid_transitions.get(current, set()):
            raise TaskError(f"Invalid transition from {current} to {new_status} for task '{task_id}'.")

        # Invariant: a task cannot start (move to DOING) unless all deps are DONE
        if new_status == TaskStatus.DOING:
            for dep_id in task.deps:
                dep_task = self.require_task(dep_id)
                if dep_task.status != TaskStatus.DONE:
                    raise TaskError(
                        f"Cannot start task '{task_id}': dependency '{dep_id}' is {dep_task.status}, not done."
                    )

        task.status = new_status
        task.updated_at = int(time.time() * 1000)
        self._emit_update("task.transitioned", task)
        return task

    def get_ready_tasks(self, department: Optional[Department] = None) -> List[Task]:
        """Retrieve all TODO tasks whose dependencies are fully satisfied, sorted by priority."""
        ready: List[Task] = []
        for task in self._tasks.values():
            if task.status != TaskStatus.TODO:
                continue
            if department and task.department != department:
                continue
            deps_satisfied = True
            for dep_id in task.deps:
                dep_task = self._tasks.get(dep_id)
                if not dep_task or dep_task.status != TaskStatus.DONE:
                    deps_satisfied = False
                    break
            if deps_satisfied:
                ready.append(task)

        # Higher priority first
        ready.sort(key=lambda t: t.priority, reverse=True)
        return ready

    def _would_cycle(self, target_id: str, proposed_deps: List[str]) -> bool:
        """DFS traversal to detect if proposed_deps reach target_id."""
        visited: Set[str] = set()

        def dfs(node_id: str) -> bool:
            if node_id == target_id:
                return True
            if node_id in visited:
                return False
            visited.add(node_id)
            node = self._tasks.get(node_id)
            if not node:
                return False
            for parent in node.deps:
                if dfs(parent):
                    return True
            return False

        for dep in proposed_deps:
            if dfs(dep):
                return True
        return False

    def _emit_update(self, event_name: str, task: Task) -> None:
        try:
            import asyncio
            loop = asyncio.get_event_loop()
            if loop.is_running():
                payload = {"task": task.model_dump()}
                asyncio.create_task(global_bus.emit(event_name, payload))
                asyncio.create_task(global_bus.emit("task.upsert", payload))
                if event_name == "task.created":
                    asyncio.create_task(global_bus.emit("task_created", payload))
                elif task.status == TaskStatus.DONE:
                    asyncio.create_task(global_bus.emit("task_completed", payload))
                else:
                    asyncio.create_task(global_bus.emit("task_updated", payload))
        except RuntimeError:
            pass


global_task_graph = TaskGraph()
