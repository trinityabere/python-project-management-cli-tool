"""CLI subcommands for task management."""

from models.project import Project
from models.task import Task, TaskStatus
from models.user import User
from utils import (
    load_users, save_users, load_projects, save_projects,
    success, error, info, warn,
    print_tasks_table, validate_task_status,
)


def _load_projects() -> list[Project]:
    return [Project.from_dict(p) for p in load_projects()]


def _save_projects(projects: list[Project]):
    save_projects([p.to_dict() for p in projects])


def _load_users() -> list[User]:
    return [User.from_dict(u) for u in load_users()]


def _build_user_map(users: list[User]) -> dict:
    return {u.user_id: u.name for u in users}


# ── Commands ──────────────────────────────────────────────────────────────────

def cmd_task_add(args):
    projects = _load_projects()
    project = next((p for p in projects if p.project_id == args.project_id), None)
    if not project:
        error(f"No project found with ID '{args.project_id}'.")
        return

    users = _load_users()
    assigned_to = None
    if args.assigned_to:
        user = next((u for u in users if u.user_id == args.assigned_to), None)
        if not user:
            error(f"No user found with ID '{args.assigned_to}'.")
            return
        assigned_to = user.user_id

    task = Task(
        title=args.title,
        description=args.description or "",
        assigned_to=assigned_to,
    )
    project.add_task(task)
    _save_projects(projects)
    success(f"Added task [bold]{task.title}[/bold] (ID: {task.task_id}) to project '{project.title}'")


def cmd_task_list(args):
    projects = _load_projects()
    project = next((p for p in projects if p.project_id == args.project_id), None)
    if not project:
        error(f"No project found with ID '{args.project_id}'.")
        return

    tasks = project.tasks
    if args.status:
        if not validate_task_status(args.status):
            error(f"Invalid status '{args.status}'. Choose from: {', '.join(TaskStatus.ALL)}")
            return
        tasks = [t for t in tasks if t.status == args.status]

    users = _load_users()
    info(f"Tasks for project: [bold]{project.title}[/bold]")
    print_tasks_table(tasks, _build_user_map(users))


def cmd_task_update(args):
    projects = _load_projects()
    project = next((p for p in projects if p.project_id == args.project_id), None)
    if not project:
        error(f"No project found with ID '{args.project_id}'.")
        return

    task = project.get_task(args.task_id)
    if not task:
        error(f"No task found with ID '{args.task_id}' in project '{project.title}'.")
        return

    if args.title:
        task.title = args.title
    if args.description:
        task.description = args.description
    if args.status:
        if not validate_task_status(args.status):
            error(f"Invalid status '{args.status}'. Choose from: {', '.join(TaskStatus.ALL)}")
            return
        task.status = args.status
    if args.assigned_to:
        users = _load_users()
        user = next((u for u in users if u.user_id == args.assigned_to), None)
        if not user:
            error(f"No user found with ID '{args.assigned_to}'.")
            return
        task.assigned_to = user.user_id

    _save_projects(projects)
    success(f"Updated task '{task.title}' (ID: {task.task_id})")


def cmd_task_complete(args):
    projects = _load_projects()
    project = next((p for p in projects if p.project_id == args.project_id), None)
    if not project:
        error(f"No project found with ID '{args.project_id}'.")
        return

    task = project.get_task(args.task_id)
    if not task:
        error(f"No task with ID '{args.task_id}' in project '{project.title}'.")
        return

    task.mark_complete()
    _save_projects(projects)
    success(f"Task '{task.title}' marked as [green]done[/green]!")


def cmd_task_delete(args):
    projects = _load_projects()
    project = next((p for p in projects if p.project_id == args.project_id), None)
    if not project:
        error(f"No project found with ID '{args.project_id}'.")
        return

    removed = project.remove_task(args.task_id)
    if not removed:
        error(f"No task with ID '{args.task_id}' in project '{project.title}'.")
        return

    _save_projects(projects)
    success(f"Deleted task (ID: {args.task_id}) from project '{project.title}'")


# ── Subparser registration ────────────────────────────────────────────────────

def register(subparsers):
    task_parser = subparsers.add_parser("task", help="Manage tasks")
    task_sub = task_parser.add_subparsers(dest="task_cmd", help="Task subcommand")
    task_sub.required = True

    # add
    p = task_sub.add_parser("add", help="Add a task to a project")
    p.add_argument("--project-id", dest="project_id", required=True, help="Project ID")
    p.add_argument("--title", required=True, help="Task title")
    p.add_argument("--description", help="Task description")
    p.add_argument("--assigned-to", dest="assigned_to", help="Assign to user ID")
    p.set_defaults(func=cmd_task_add)

    # list
    p = task_sub.add_parser("list", help="List tasks in a project")
    p.add_argument("--project-id", dest="project_id", required=True, help="Project ID")
    p.add_argument("--status", help=f"Filter by status ({', '.join(TaskStatus.ALL)})")
    p.set_defaults(func=cmd_task_list)

    # update
    p = task_sub.add_parser("update", help="Update a task")
    p.add_argument("--project-id", dest="project_id", required=True, help="Project ID")
    p.add_argument("--task-id", dest="task_id", required=True, help="Task ID")
    p.add_argument("--title", help="New title")
    p.add_argument("--description", help="New description")
    p.add_argument("--status", help=f"New status ({', '.join(TaskStatus.ALL)})")
    p.add_argument("--assigned-to", dest="assigned_to", help="Reassign to user ID")
    p.set_defaults(func=cmd_task_update)

    # complete
    p = task_sub.add_parser("complete", help="Mark a task as done")
    p.add_argument("--project-id", dest="project_id", required=True, help="Project ID")
    p.add_argument("--task-id", dest="task_id", required=True, help="Task ID")
    p.set_defaults(func=cmd_task_complete)

    # delete
    p = task_sub.add_parser("delete", help="Delete a task from a project")
    p.add_argument("--project-id", dest="project_id", required=True, help="Project ID")
    p.add_argument("--task-id", dest="task_id", required=True, help="Task ID")
    p.set_defaults(func=cmd_task_delete)
