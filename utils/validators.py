"""Input validation utilities."""

import re
from datetime import datetime


def validate_email(email: str) -> bool:
    """Return True if the email looks valid."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, email))


def validate_date(date_str: str) -> bool:
    """Return True if date_str is a valid ISO date (YYYY-MM-DD)."""
    try:
        datetime.fromisoformat(date_str)
        return True
    except ValueError:
        return False


def validate_task_status(status: str) -> bool:
    from models.task import TaskStatus
    return status in TaskStatus.ALL