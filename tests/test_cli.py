"""CLI integration tests — exercises argparse commands end-to-end."""

import pytest
import sys
import json
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))

from main import build_parser
from models.user import User
from models.project import Project
from models.task import Task


def run(args_list: list, storage):
    """Helper: parse and execute a CLI command string against temp storage."""
    parser = build_parser()
    args = parser.parse_args(args_list)
    args.func(args)



# User CLI Tests


class TestUserCLI:
    def test_create_user(self, temp_storage):
        import utils.storage as s
        run(["user", "create", "--name", "Alice", "--email", "alice@example.com"], temp_storage)
        users = s.load_users()
        assert len(users) == 1
        assert users[0]["name"] == "Alice"
        assert users[0]["email"] == "alice@example.com"

    def test_create_user_invalid_email(self, temp_storage, capsys):
        import utils.storage as s
        run(["user", "create", "--name", "Bob", "--email", "not-an-email"], temp_storage)
        users = s.load_users()
        assert len(users) == 0  # nothing saved

    def test_create_duplicate_email_rejected(self, temp_storage):
        import utils.storage as s
        run(["user", "create", "--name", "Alice", "--email", "alice@example.com"], temp_storage)
        run(["user", "create", "--name", "Alice2", "--email", "alice@example.com"], temp_storage)
        users = s.load_users()
        assert len(users) == 1  # only one saved

    def test_list_users_empty(self, temp_storage, capsys):
        run(["user", "list"], temp_storage)
        # Should not crash

    def test_list_users(self, storage_with_data, capsys):
        run(["user", "list"], storage_with_data)
        # Should not crash with data present

    def test_delete_user(self, temp_storage):
        import utils.storage as s
        run(["user", "create", "--name", "Alice", "--email", "alice@example.com"], temp_storage)
        user_id = s.load_users()[0]["user_id"]
        run(["user", "delete", "--id", user_id], temp_storage)
        assert s.load_users() == []

    def test_delete_nonexistent_user(self, temp_storage):
        # Should not crash
        run(["user", "delete", "--id", "nonexistent"], temp_storage)

    def test_search_user(self, temp_storage):
        import utils.storage as s
        run(["user", "create", "--name", "Alice Wonder", "--email", "alice@example.com"], temp_storage)
        run(["user", "create", "--name", "Bob Smith", "--email", "bob@example.com"], temp_storage)
        # Should not crash; filtering is tested in model tests
        run(["user", "search", "Alice"], temp_storage)

    def test_show_user(self, storage_with_data):
        data = storage_with_data
        run(["user", "show", "--id", data["user"].user_id], storage_with_data)

    def test_show_nonexistent_user(self, temp_storage):
        run(["user", "show", "--id", "fake-id"], temp_storage)



# Project CLI Tests


class TestProjectCLI:
    def test_create_project(self, temp_storage):
        import utils.storage as s
        run(["user", "create", "--name", "Alice", "--email", "alice@example.com"], temp_storage)
        user_id = s.load_users()[0]["user_id"]
        run(["project", "create", "--title", "Sprint 1", "--owner", user_id], temp_storage)
        projects = s.load_projects()
        assert len(projects) == 1
        assert projects[0]["title"] == "Sprint 1"
        assert projects[0]["owner_id"] == user_id

    def test_create_project_adds_to_user(self, temp_storage):
        import utils.storage as s
        run(["user", "create", "--name", "Alice", "--email", "alice@example.com"], temp_storage)
        user_id = s.load_users()[0]["user_id"]
        run(["project", "create", "--title", "Sprint 1", "--owner", user_id], temp_storage)
        users = s.load_users()
        assert len(users[0]["project_ids"]) == 1

    def test_create_project_invalid_due_date(self, temp_storage):
        import utils.storage as s
        run(["user", "create", "--name", "Alice", "--email", "alice@example.com"], temp_storage)
        user_id = s.load_users()[0]["user_id"]
        run(["project", "create", "--title", "Bad Date", "--owner", user_id, "--due-date", "31/12/2025"], temp_storage)
        assert s.load_projects() == []

    def test_create_project_unknown_owner(self, temp_storage):
        import utils.storage as s
        run(["project", "create", "--title", "Orphan", "--owner", "nobody"], temp_storage)
        assert s.load_projects() == []

    def test_edit_project(self, storage_with_data):
        import utils.storage as s
        proj_id = storage_with_data["project"].project_id
        run(["project", "edit", "--id", proj_id, "--title", "New Title"], storage_with_data)
        projects = s.load_projects()
        assert projects[0]["title"] == "New Title"

    def test_delete_project(self, storage_with_data):
        import utils.storage as s
        proj_id = storage_with_data["project"].project_id
        run(["project", "delete", "--id", proj_id], storage_with_data)
        assert s.load_projects() == []
        # Also removed from user
        users = s.load_users()
        assert proj_id not in users[0]["project_ids"]

    def test_show_project(self, storage_with_data):
        proj_id = storage_with_data["project"].project_id
        run(["project", "show", "--id", proj_id], storage_with_data)

    def test_list_projects(self, storage_with_data):
        run(["project", "list"], storage_with_data)

    def test_list_projects_filter_by_owner(self, storage_with_data):
        user_id = storage_with_data["user"].user_id
        run(["project", "list", "--owner", user_id], storage_with_data)

    def test_add_contributor(self, storage_with_data):
        import utils.storage as s
        run(["user", "create", "--name", "Bob", "--email", "bob@example.com"], storage_with_data)
        contributor_id = s.load_users()[-1]["user_id"]
        proj_id = storage_with_data["project"].project_id
        run(["project", "add-contributor", "--project-id", proj_id, "--user-id", contributor_id], storage_with_data)
        projects = s.load_projects()
        assert contributor_id in projects[0]["contributor_ids"]

    def test_search_project(self, storage_with_data):
        run(["project", "search", "Website"], storage_with_data)



# Task CLI Tests


class TestTaskCLI:
    def _setup_project(self, temp_storage):
        """Helper: create a user + project, return (user_id, project_id)."""
        import utils.storage as s
        run(["user", "create", "--name", "Alice", "--email", "alice@example.com"], temp_storage)
        user_id = s.load_users()[0]["user_id"]
        run(["project", "create", "--title", "Sprint 1", "--owner", user_id], temp_storage)
        proj_id = s.load_projects()[0]["project_id"]
        return user_id, proj_id

    def test_add_task(self, temp_storage):
        import utils.storage as s
        user_id, proj_id = self._setup_project(temp_storage)
        run(["task", "add", "--project-id", proj_id, "--title", "Fix login bug"], temp_storage)
        projects = s.load_projects()
        assert len(projects[0]["tasks"]) == 1
        assert projects[0]["tasks"][0]["title"] == "Fix login bug"

    def test_add_task_unknown_project(self, temp_storage):
        run(["task", "add", "--project-id", "fake", "--title", "Task"], temp_storage)

    def test_add_task_with_assignee(self, temp_storage):
        import utils.storage as s
        user_id, proj_id = self._setup_project(temp_storage)
        run(["task", "add", "--project-id", proj_id, "--title", "Review PR", "--assigned-to", user_id], temp_storage)
        task = s.load_projects()[0]["tasks"][0]
        assert task["assigned_to"] == user_id

    def test_list_tasks(self, temp_storage):
        user_id, proj_id = self._setup_project(temp_storage)
        run(["task", "add", "--project-id", proj_id, "--title", "Task 1"], temp_storage)
        run(["task", "list", "--project-id", proj_id], temp_storage)

    def test_list_tasks_filter_status(self, temp_storage):
        user_id, proj_id = self._setup_project(temp_storage)
        run(["task", "add", "--project-id", proj_id, "--title", "Task 1"], temp_storage)
        run(["task", "list", "--project-id", proj_id, "--status", "todo"], temp_storage)

    def test_complete_task(self, temp_storage):
        import utils.storage as s
        user_id, proj_id = self._setup_project(temp_storage)
        run(["task", "add", "--project-id", proj_id, "--title", "Deploy"], temp_storage)
        task_id = s.load_projects()[0]["tasks"][0]["task_id"]
        run(["task", "complete", "--project-id", proj_id, "--task-id", task_id], temp_storage)
        task = s.load_projects()[0]["tasks"][0]
        assert task["status"] == "done"

    def test_update_task_status(self, temp_storage):
        import utils.storage as s
        user_id, proj_id = self._setup_project(temp_storage)
        run(["task", "add", "--project-id", proj_id, "--title", "Review"], temp_storage)
        task_id = s.load_projects()[0]["tasks"][0]["task_id"]
        run(["task", "update", "--project-id", proj_id, "--task-id", task_id, "--status", "in_progress"], temp_storage)
        task = s.load_projects()[0]["tasks"][0]
        assert task["status"] == "in_progress"

    def test_update_task_invalid_status(self, temp_storage):
        import utils.storage as s
        user_id, proj_id = self._setup_project(temp_storage)
        run(["task", "add", "--project-id", proj_id, "--title", "Review"], temp_storage)
        task_id = s.load_projects()[0]["tasks"][0]["task_id"]
        run(["task", "update", "--project-id", proj_id, "--task-id", task_id, "--status", "invalid"], temp_storage)
        task = s.load_projects()[0]["tasks"][0]
        assert task["status"] == "todo"  # unchanged

    def test_delete_task(self, temp_storage):
        import utils.storage as s
        user_id, proj_id = self._setup_project(temp_storage)
        run(["task", "add", "--project-id", proj_id, "--title", "Remove me"], temp_storage)
        task_id = s.load_projects()[0]["tasks"][0]["task_id"]
        run(["task", "delete", "--project-id", proj_id, "--task-id", task_id], temp_storage)
        assert s.load_projects()[0]["tasks"] == []

    def test_complete_nonexistent_task(self, temp_storage):
        user_id, proj_id = self._setup_project(temp_storage)
        run(["task", "complete", "--project-id", proj_id, "--task-id", "fake"], temp_storage)
