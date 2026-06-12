"""User model for the Project Management CLI Tool."""

import uuid
from datetime import datetime


class User:
    """Represents a system user who can own projects."""

    def __init__(self, name: str, email: str, user_id: str = None, created_at: str = None):
        self.user_id = user_id or str(uuid.uuid4())[:8]
        self.name = name
        self.email = email
        self.project_ids: list[str] = []
        self.created_at = created_at or datetime.now().isoformat()

    def add_project(self, project_id: str):
        """Associate a project with this user."""
        if project_id not in self.project_ids:
            self.project_ids.append(project_id)

    def remove_project(self, project_id: str):
        """Remove a project association from this user."""
        if project_id in self.project_ids:
            self.project_ids.remove(project_id)

    def to_dict(self) -> dict:
        """Serialize user to dictionary for JSON persistence."""
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "project_ids": self.project_ids,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Deserialize user from dictionary."""
        user = cls(
            name=data["name"],
            email=data["email"],
            user_id=data["user_id"],
            created_at=data.get("created_at"),
        )
        user.project_ids = data.get("project_ids", [])
        return user

    def __repr__(self):
        return f"User(id={self.user_id}, name={self.name}, email={self.email})"