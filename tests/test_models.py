"""Unit tests for the Project Management CLI Tool."""

import pytest
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.user import User
from models.project import Project
from models.task import Task, TaskStatus
from utils.validators import validate_email, validate_date, validate_task_status



# Model Tests


class TestUser:
    def test_create_user(self):
        u = User(name="Alice", email="alice@example.com")
        assert u.name == "Alice"
        assert u.email == "alice@example.com"
        assert u.user_id is not None
        assert u.project_ids == []

    def test_add_project(self):
        u = User(name="Bob", email="bob@example.com")
        u.add_project("proj-1")
        assert "proj-1" in u.project_ids

    def test_add_project_no_duplicates(self):
        u = User(name="Carol", email="carol@example.com")
        u.add_project("proj-1")
        u.add_project("proj-1")
        assert u.project_ids.count("proj-1") == 1

    def test_remove_project(self):
        u = User(name="Dave", email="dave@example.com")
        u.add_project("proj-1")
        u.remove_project("proj-1")
        assert "proj-1" not in u.project_ids

    def test_serialization_roundtrip(self):
        u = User(name="Eve", email="eve@example.com")
        u.add_project("p1")
        restored = User.from_dict(u.to_dict())
        assert restored.user_id == u.user_id
        assert restored.name == u.name
        assert restored.email == u.email
        assert restored.project_ids == u.project_ids


class TestTask:
    def test_create_task(self):
        t = Task(title="Write docs")
        assert t.title == "Write docs"
        assert t.status == TaskStatus.TODO
        assert not t.is_complete()

    def test_mark_complete(self):
        t = Task(title="Deploy app")
        t.mark_complete()
        assert t.status == TaskStatus.DONE
        assert t.is_complete()

    def test_mark_in_progress(self):
        t = Task(title="Review PR")
        t.mark_in_progress()
        assert t.status == TaskStatus.IN_PROGRESS

    def test_invalid_status_defaults_to_todo(self):
        t = Task(title="Bad status task", status="invalid_status")
        assert t.status == TaskStatus.TODO

    def test_serialization_roundtrip(self):
        t = Task(title="Test task", description="Desc", assigned_to="user-1")
        t.mark_in_progress()
        restored = Task.from_dict(t.to_dict())
        assert restored.task_id == t.task_id
        assert restored.title == t.title
        assert restored.status == t.status
        assert restored.assigned_to == t.assigned_to


class TestProject:
    def test_create_project(self):
        p = Project(title="My Project", owner_id="user-1")
        assert p.title == "My Project"
        assert p.owner_id == "user-1"
        assert p.tasks == []

    def test_add_and_get_task(self):
        p = Project(title="Sprint 1", owner_id="user-1")
        t = Task(title="Fix bug")
        p.add_task(t)
        assert len(p.tasks) == 1
        assert p.get_task(t.task_id) is t

    def test_add_task_no_duplicates(self):
        p = Project(title="Sprint 2", owner_id="user-1")
        t = Task(title="Write tests")
        p.add_task(t)
        p.add_task(t)
        assert len(p.tasks) == 1

    def test_remove_task(self):
        p = Project(title="Sprint 3", owner_id="user-1")
        t = Task(title="Deploy")
        p.add_task(t)
        removed = p.remove_task(t.task_id)
        assert removed
        assert len(p.tasks) == 0

    def test_remove_nonexistent_task(self):
        p = Project(title="Sprint 4", owner_id="user-1")
        removed = p.remove_task("nonexistent")
        assert not removed

    def test_completion_rate_empty(self):
        p = Project(title="Empty", owner_id="u1")
        assert p.completion_rate() == 0.0

    def test_completion_rate(self):
        p = Project(title="Partial", owner_id="u1")
        t1 = Task(title="T1")
        t2 = Task(title="T2")
        t1.mark_complete()
        p.add_task(t1)
        p.add_task(t2)
        assert p.completion_rate() == 0.5

    def test_completion_rate_all_done(self):
        p = Project(title="Done", owner_id="u1")
        for i in range(3):
            t = Task(title=f"T{i}")
            t.mark_complete()
            p.add_task(t)
        assert p.completion_rate() == 1.0

    def test_contributor_management(self):
        p = Project(title="Collab", owner_id="u1")
        p.add_contributor("u2")
        p.add_contributor("u3")
        p.add_contributor("u2")  # duplicate
        assert len(p.contributor_ids) == 2
        p.remove_contributor("u2")
        assert "u2" not in p.contributor_ids

    def test_serialization_roundtrip(self):
        p = Project(title="Roundtrip", description="Desc", owner_id="u1", due_date="2025-12-31")
        t = Task(title="Task A")
        p.add_task(t)
        p.add_contributor("u2")
        restored = Project.from_dict(p.to_dict())
        assert restored.project_id == p.project_id
        assert restored.title == p.title
        assert len(restored.tasks) == 1
        assert "u2" in restored.contributor_ids

    def test_is_overdue_no_date(self):
        p = Project(title="No date", owner_id="u1")
        assert not p.is_overdue()

    def test_is_overdue_past_date(self):
        p = Project(title="Past", owner_id="u1", due_date="2000-01-01")
        assert p.is_overdue()

    def test_is_not_overdue_future_date(self):
        p = Project(title="Future", owner_id="u1", due_date="2099-12-31")
        assert not p.is_overdue()



# Validator Tests


class TestValidators:
    def test_valid_emails(self):
        assert validate_email("user@example.com")
        assert validate_email("user.name+tag@domain.co.ke")

    def test_invalid_emails(self):
        assert not validate_email("not-an-email")
        assert not validate_email("missing@")
        assert not validate_email("@nodomain.com")

    def test_valid_dates(self):
        assert validate_date("2025-12-31")
        assert validate_date("2000-01-01")

    def test_invalid_dates(self):
        assert not validate_date("31-12-2025")
        assert not validate_date("not-a-date")
        assert not validate_date("2025-13-01")

    def test_valid_task_statuses(self):
        assert validate_task_status("todo")
        assert validate_task_status("in_progress")
        assert validate_task_status("done")

    def test_invalid_task_status(self):
        assert not validate_task_status("completed")
        assert not validate_task_status("")
        assert not validate_task_status("DONE")



# Storage Tests


class TestStorage:
    def test_save_and_load_users(self, tmp_path):
        from utils import storage
        original_users_file = storage.USERS_FILE
        storage.USERS_FILE = tmp_path / "users.json"
        try:
            u = User(name="Test User", email="test@example.com")
            storage.save_users([u.to_dict()])
            loaded = storage.load_users()
            assert len(loaded) == 1
            assert loaded[0]["name"] == "Test User"
        finally:
            storage.USERS_FILE = original_users_file

    def test_save_and_load_projects(self, tmp_path):
        from utils import storage
        original_projects_file = storage.PROJECTS_FILE
        storage.PROJECTS_FILE = tmp_path / "projects.json"
        try:
            p = Project(title="Test Project", owner_id="u1")
            storage.save_projects([p.to_dict()])
            loaded = storage.load_projects()
            assert len(loaded) == 1
            assert loaded[0]["title"] == "Test Project"
        finally:
            storage.PROJECTS_FILE = original_projects_file

    def test_load_missing_file_returns_empty(self, tmp_path):
        from utils import storage
        original = storage.USERS_FILE
        storage.USERS_FILE = tmp_path / "nonexistent.json"
        try:
            result = storage.load_users()
            assert result == []
        finally:
            storage.USERS_FILE = original
