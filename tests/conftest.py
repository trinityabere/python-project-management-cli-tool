"""Shared pytest fixtures for the Project Management CLI tests."""

import pytest
import sys
import json
from pathlib import Path

# Ensure project root is on path for all tests
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.user import User
from models.project import Project
from models.task import Task, TaskStatus


# Model fixtures 

@pytest.fixture
def sample_user():
    return User(name="Alice Smith", email="alice@example.com", user_id="user-001")


@pytest.fixture
def sample_user_2():
    return User(name="Bob Jones", email="bob@example.com", user_id="user-002")


@pytest.fixture
def sample_task():
    return Task(title="Write unit tests", description="Cover all models", task_id="task-001")


@pytest.fixture
def sample_task_done():
    t = Task(title="Deploy to staging", task_id="task-002")
    t.mark_complete()
    return t


@pytest.fixture
def sample_project(sample_user):
    p = Project(
        title="Website Redesign",
        description="Full redesign of marketing site",
        due_date="2099-12-31",
        owner_id=sample_user.user_id,
        project_id="proj-001",
    )
    return p


@pytest.fixture
def project_with_tasks(sample_project, sample_task, sample_task_done):
    sample_project.add_task(sample_task)
    sample_project.add_task(sample_task_done)
    return sample_project


# ── Storage fixtures ───────────────────────────────────────────────────────────

@pytest.fixture
def temp_storage(tmp_path, monkeypatch):
    """Redirect all storage reads/writes to a temporary directory."""
    import utils.storage as storage_module

    users_file = tmp_path / "users.json"
    projects_file = tmp_path / "projects.json"
    users_file.write_text("[]")
    projects_file.write_text("[]")

    monkeypatch.setattr(storage_module, "USERS_FILE", users_file)
    monkeypatch.setattr(storage_module, "PROJECTS_FILE", projects_file)
    monkeypatch.setattr(storage_module, "DATA_DIR", tmp_path)

    return {"users_file": users_file, "projects_file": projects_file, "dir": tmp_path}


@pytest.fixture
def storage_with_data(temp_storage, sample_user, sample_project):
    """Pre-populate temp storage with one user and one project."""
    import utils.storage as storage_module

    sample_user.add_project(sample_project.project_id)
    storage_module.save_users([sample_user.to_dict()])
    storage_module.save_projects([sample_project.to_dict()])

    return {
        "user": sample_user,
        "project": sample_project,
        **temp_storage,
    }
