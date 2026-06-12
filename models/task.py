"""Task model for the Project Management CLI Tool."""

import uuid
from datetime import datetime


class TaskStatus:
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"

    ALL = [TODO, IN_PROGRESS, DONE]


class Task:
    """Represents a unit of work within a project."""

    def __init__(
        self,
        title: str,
        assigned_to: str = None,
        status: str = TaskStatus.TODO,
        task_id: str = None,
        created_at: str = None,
        description: str = "",
    ):
        self.task_id = task_id or str(uuid.uuid4())[:8]
        self.title = title
        self.description = description
        self.status = status if status in TaskStatus.ALL else TaskStatus.TODO
        self.assigned_to = assigned_to  # user_id
        self.created_at = created_at or datetime.now().isoformat()

    def mark_complete(self):
        """Mark the task as done."""
        self.status = TaskStatus.DONE

    def mark_in_progress(self):
        """Mark the task as in progress."""
        self.status = TaskStatus.IN_PROGRESS

    def mark_todo(self):
        """Reset task status to todo."""
        self.status = TaskStatus.TODO

    def is_complete(self) -> bool:
        return self.status == TaskStatus.DONE

    def to_dict(self) -> dict:
        """Serialize task to dictionary for JSON persistence."""
        return {
            "task_id": self.task_id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "assigned_to": self.assigned_to,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Deserialize task from dictionary."""
        return cls(
            title=data["title"],
            description=data.get("description", ""),
            status=data.get("status", TaskStatus.TODO),
            assigned_to=data.get("assigned_to"),
            task_id=data["task_id"],
            created_at=data.get("created_at"),
        )

    def __repr__(self):
        return f"Task(id={self.task_id}, title={self.title}, status={self.status})"