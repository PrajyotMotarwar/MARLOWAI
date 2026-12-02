"""Test TaskGraph operations, state transitions, and DAG cycle detection."""

import pytest
from marlow.core.taskgraph import TaskGraph, TaskError
from marlow.server.protocol import TaskStatus, Department


def test_task_creation_and_dependencies():
    tg = TaskGraph()
    t1 = tg.create_task("Design Architecture", department=Department.RESEARCH_ARCH, priority=5)
    t2 = tg.create_task("Build Backend API", deps=[t1.id], department=Department.SOFTWARE_DEV, priority=10)

    assert t1.id == "t1"
    assert t2.id == "t2"
    assert t2.deps == [t1.id]
    assert t1.status == TaskStatus.TODO
    assert t2.status == TaskStatus.TODO


def test_cycle_detection():
    tg = TaskGraph()
    t1 = tg.create_task("Task 1")
    t2 = tg.create_task("Task 2", deps=[t1.id])
    t3 = tg.create_task("Task 3", deps=[t2.id])

    # Trying to make t1 depend on t3 creates a cycle: t1 -> t3 -> t2 -> t1
    with pytest.raises(TaskError, match="Circular dependency"):
        tg.update_task(t1.id, deps=[t3.id])

    # Cannot depend on self
    with pytest.raises(TaskError, match="cannot depend on itself"):
        tg.update_task(t1.id, deps=[t1.id])


def test_ready_tasks_resolution():
    tg = TaskGraph()
    t1 = tg.create_task("Task 1", priority=1)
    t2 = tg.create_task("Task 2", deps=[t1.id], priority=10)

    # Initially only t1 is ready because t2 depends on t1
    ready = tg.get_ready_tasks()
    assert [t.id for t in ready] == [t1.id]

    # Finish t1
    tg.transition(t1.id, TaskStatus.DOING)
    tg.transition(t1.id, TaskStatus.DONE)

    # Now t2 is ready
    ready = tg.get_ready_tasks()
    assert [t.id for t in ready] == [t2.id]


def test_invalid_transition_prevented():
    tg = TaskGraph()
    t1 = tg.create_task("Task 1")
    t2 = tg.create_task("Task 2", deps=[t1.id])

    # Cannot transition t2 to DOING while t1 is not DONE
    with pytest.raises(TaskError, match="not done"):
        tg.transition(t2.id, TaskStatus.DOING)
