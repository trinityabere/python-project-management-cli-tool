# 🗂 Project Management CLI Tool

A Python command-line application for managing users, projects, and tasks — with persistent JSON storage, pretty terminal output, and a fully modular structure.

---

## Features

- Create and manage **users**, **projects**, and **tasks** from the terminal
- One-to-many relationships: Users → Projects → Tasks
- Many-to-many: Projects ↔ Contributors
- Full **JSON persistence** with atomic file writes
- Rich table/panel output via the `rich` library
- Input validation (email format, date format, task status)
- Comprehensive unit + CLI integration tests via `pytest`

---

## Project Structure

```
project_manager/
├── main.py               # CLI entry point
├── cli/
│   ├── user_commands.py      # user commands
│   ├── project_commands.py   # project commands
│   └── task_commands.py      # task commands
├── models/
│   ├── user.py           # User class
│   ├── project.py        # Project class
│   └── task.py           # Task + TaskStatus classes
├── utils/
│   ├── storage.py        # JSON load/save helpers
│   ├── display.py        # rich table renderers
│   └── validators.py     # email, date, status validators
├── data/
│   ├── users.json        # persisted user data
│   └── projects.json     # persisted project + task data
├── tests/
│   ├── conftest.py       # shared pytest fixtures
│   ├── test_models.py    # unit tests for models + validators
│   └── test_cli.py       # CLI integration tests
├── Pipfile
├── requirements.txt
└── .gitignore
```

---

## Setup

### Option A — Pipenv (recommended)

```bash
pip install pipenv
pipenv install
pipenv shell
```

### Option B — pip

```bash
pip install -r requirements.txt
```

**Requires Python 3.10+**

---

## Usage

All commands follow this pattern:

```bash
python main.py <resource> <subcommand> [options]
```

### Users

```bash
# Create a user
python main.py user create --name "Alice Smith" --email "alice@example.com"

# List all users
python main.py user list

# Show a user and their projects
python main.py user show --id <user_id>

# Search users by name or email
python main.py user search alice

# Delete a user
python main.py user delete --id <user_id>
```

### Projects

```bash
# Create a project (assigned to a user)
python main.py project create --title "Website Redesign" --owner <user_id> --due-date 2025-12-31

# List all projects
python main.py project list

# Filter projects by owner
python main.py project list --owner <user_id>

# Show project details + tasks
python main.py project show --id <project_id>

# Edit a project
python main.py project edit --id <project_id> --title "New Title" --due-date 2026-06-12

# Add a contributor (many-to-many)
python main.py project add-contributor --project-id <project_id> --user-id <user_id>

# Search projects
python main.py project search "redesign"

# Delete a project
python main.py project delete --id <project_id>
```

### Tasks

```bash
# Add a task to a project
python main.py task add --project-id <project_id> --title "Write unit tests"

# Add with description and assignee
python main.py task add --project-id <project_id> --title "Deploy" --description "Push to prod" --assigned-to <user_id>

# List tasks in a project
python main.py task list --project-id <project_id>

# Filter tasks by status (todo | in_progress | done)
python main.py task list --project-id <project_id> --status todo

# Update a task
python main.py task update --project-id <project_id> --task-id <task_id> --status in_progress

# Mark a task complete
python main.py task complete --project-id <project_id> --task-id <task_id>

# Delete a task
python main.py task delete --project-id <project_id> --task-id <task_id>
```

---

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# With coverage report
pytest tests/ -v --cov=. --cov-report=term-missing
```

---

## Data Model

```
User
 └── project_ids[]         (one-to-many → Projects)

Project
 ├── owner_id              (FK → User)
 ├── contributor_ids[]     (many-to-many → Users)
 └── tasks[]               (one-to-many → Tasks)

Task
 ├── status: todo | in_progress | done
 └── assigned_to           (FK → User)
```

---

## Dependencies

| Package | Purpose |
|---|---|
| `rich` | Pretty tables, panels, colored output |
| `python-dateutil` | Robust date parsing and validation |
| `pytest` | Unit and integration testing |
| `pytest-cov` | Test coverage reporting |
