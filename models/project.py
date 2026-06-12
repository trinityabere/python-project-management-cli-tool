"""Project model for the Project Management CLI Tool."""

import uuid
from datetime import datetime
from models.task import Task


class Project:
    """Represents a project owned by a user, containing multiple tasks."""

    def __init__(
        self,
        title: str,
        description: str = "",
        due_date: str = None,
        owner_id: str = None,
        project_id: str = None,
        created_at: str = None,
        contributor_ids: list = None,
    ):
        self.project_id = project_id or str(uuid.uuid4())[:8]
        self.title = title
        self.description = description
        self.due_date = due_date
        self.owner_id = owner_id
        self.contributor_ids: list[str] = contributor_ids or []
        self.tasks: list[Task] = []
        self.created_at = created_at or datetime.now().isoformat()

    # ── Task management 

    def add_task(self, task: Task):
        """Add a task to this project."""
        if not any(t.task_id == task.task_id for t in self.tasks):
            self.tasks.append(task)

    def get_task(self, task_id: str) -> Task | None:
        """Return a task by ID, or None."""
        return next((t for t in self.tasks if t.task_id == task_id), None)

    def remove_task(self, task_id: str) -> bool:
        """Remove a task; return True if found and removed."""
        original = len(self.tasks)
        self.tasks = [t for t in self.tasks if t.task_id != task_id]
        return len(self.tasks) < original

    # ── Contributor management 

    def add_contributor(self, user_id: str):
        """Add a contributor user_id (many-to-many relationship)."""
        if user_id not in self.contributor_ids:
            self.contributor_ids.append(user_id)

    def remove_contributor(self, user_id: str):
        if user_id in self.contributor_ids:
            self.contributor_ids.remove(user_id)

    # ── Stats 

    def completion_rate(self) -> float:
        """Return fraction of tasks completed (0.0–1.0)."""
        if not self.tasks:
            return 0.0
        done = sum(1 for t in self.tasks if t.is_complete())
        return done / len(self.tasks)

    def is_overdue(self) -> bool:
        """Return True if project is past its due date."""
        if not self.due_date:
            return False
        try:
            due = datetime.fromisoformat(self.due_date)
            return datetime.now() > due
        except ValueError:
            return False

    # ── Serialization 

    def to_dict(self) -> dict:
        return {
            "project_id": self.project_id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "owner_id": self.owner_id,
            "contributor_ids": self.contributor_ids,
            "tasks": [t.to_dict() for t in self.tasks],
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        project = cls(
            title=data["title"],
            description=data.get("description", ""),
            due_date=data.get("due_date"),
            owner_id=data.get("owner_id"),
            project_id=data["project_id"],
            created_at=data.get("created_at"),
            contributor_ids=data.get("contributor_ids", []),
        )
        project.tasks = [Task.from_dict(t) for t in data.get("tasks", [])]
        return project

    def __repr__(self):
        return f"Project(id={self.project_id}, title={self.title}, owner={self.owner_id})"