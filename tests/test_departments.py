"""Test 8 Department organizations, management, task queues, and memory."""

from marlow.ai.departments import org_registry
from marlow.server.protocol import Department


def test_all_eight_departments_registered():
    depts = org_registry.list_all()
    assert len(depts) == 8

    expected_managers = {
        Department.EXECUTIVE: "marlow",
        Department.RESEARCH_ARCH: "juniper",
        Department.SOFTWARE_DEV: "kit",
        Department.QA: "rowan",
        Department.SECURITY: "sable",
        Department.INFRA_OPS: "moss",
        Department.AI_ML: "bramble",
        Department.DOCUMENTATION: "piper",
    }

    for dept_type, expected_mgr in expected_managers.items():
        unit = org_registry.get(dept_type)
        assert unit is not None
        assert unit.manager_id == expected_mgr
        assert len(unit.workflow.steps) > 0


def test_agent_to_department_mapping():
    # Software Dev members
    assert org_registry.get_department_for_agent("kit").dept_type == Department.SOFTWARE_DEV
    assert org_registry.get_department_for_agent("wren").dept_type == Department.SOFTWARE_DEV
    assert org_registry.get_department_for_agent("birch").dept_type == Department.SOFTWARE_DEV
    assert org_registry.get_department_for_agent("fern").dept_type == Department.SOFTWARE_DEV
    assert org_registry.get_department_for_agent("reed").dept_type == Department.SOFTWARE_DEV

    # QA members
    assert org_registry.get_department_for_agent("finch").dept_type == Department.QA
    assert org_registry.get_department_for_agent("clover").dept_type == Department.QA
    assert org_registry.get_department_for_agent("ash").dept_type == Department.QA

    # Research & Architecture
    assert org_registry.get_department_for_agent("juniper").dept_type == Department.RESEARCH_ARCH
    assert org_registry.get_department_for_agent("alder").dept_type == Department.RESEARCH_ARCH


def test_department_task_queue_and_memory():
    dev_dept = org_registry.get(Department.SOFTWARE_DEV)

    # Task queuing
    dev_dept.assign_task("t101")
    assert "t101" in dev_dept.task_queue

    dev_dept.complete_task("t101")
    assert "t101" not in dev_dept.task_queue

    # Department memory
    dev_dept.memory.add_note("Using FastAPI and SQLAlchemy for backend")
    dev_dept.memory.set_artifact("db_schema.sql", "CREATE TABLE users (id INT);")

    assert len(dev_dept.memory.notes) > 0
    assert "db_schema.sql" in dev_dept.memory.artifacts
