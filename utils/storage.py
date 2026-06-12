"""File I/O utilities for loading and saving JSON data."""

import json
import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).parent.parent / "data"
USERS_FILE = DATA_DIR / "users.json"
PROJECTS_FILE = DATA_DIR / "projects.json"


def ensure_data_dir():
    """Create data directory and empty files if they don't exist."""
    DATA_DIR.mkdir(exist_ok=True)
    for filepath in [USERS_FILE, PROJECTS_FILE]:
        if not filepath.exists():
            filepath.write_text("[]")
            logger.debug("Created %s", filepath)


def load_json(filepath: Path) -> list:
    """Load a JSON array from a file, returning [] on failure."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, list):
                logger.warning("%s did not contain a list; resetting.", filepath)
                return []
            return data
    except FileNotFoundError:
        logger.warning("File not found: %s", filepath)
        return []
    except json.JSONDecodeError as exc:
        logger.error("JSON decode error in %s: %s", filepath, exc)
        return []


def save_json(filepath: Path, data: list):
    """Persist a list to a JSON file atomically."""
    ensure_data_dir()
    tmp = filepath.with_suffix(".tmp")
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, filepath)
    except OSError as exc:
        logger.error("Failed to save %s: %s", filepath, exc)
        raise


#helpers 

def load_users() -> list[dict]:
    ensure_data_dir()
    return load_json(USERS_FILE)


def save_users(users: list[dict]):
    save_json(USERS_FILE, users)


def load_projects() -> list[dict]:
    ensure_data_dir()
    return load_json(PROJECTS_FILE)


def save_projects(projects: list[dict]):
    save_json(PROJECTS_FILE, projects)