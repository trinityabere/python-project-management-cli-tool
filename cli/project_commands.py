"""CLI subcommands for project management."""

from models.project import Project
from models.user import User
from utils import (
    load_users, save_users, load_projects, save_projects,
    success, error, info, warn,
    print_projects_table, print_project_detail,
    validate_date,
)


def _load_projects() -> list[Project]:
    return [Project.from_dict(p) for p in load_projects()]


def _save_projects(projects: list[Project]):
    save_projects([p.to_dict() for p in projects])


def _load_users() -> list[User]:
    return [User.from_dict(u) for u in load_users()]


def _save_users(users: list[User]):
    save_users([u.to_dict() for u in users])


def _build_user_map(users: list[User]) -> dict:
    return {u.user_id: u.name for u in users}


# ── Commands ──────────────────────────────────────────────────────────────────

def cmd_project_create(args):
    users = _load_users()
    owner = next((u for u in users if u.user_id == args.owner), None)
    if not owner:
        error(f"No user found with ID '{args.owner}'.")
        return

    if args.due_date and not validate_date(args.due_date):
        error(f"'{args.due_date}' is not a valid date. Use YYYY-MM-DD.")
        return

    projects = _load_projects()
    project = Project(
        title=args.title,
        description=args.description or "",
        due_date=args.due_date,
        owner_id=owner.user_id,
    )
    projects.append(project)
    _save_projects(projects)

    owner.add_project(project.project_id)
    _save_users(users)

    success(f"Created project [bold]{project.title}[/bold] (ID: {project.project_id}) for {owner.name}")


def cmd_project_list(args):
    projects = _load_projects()
    users = _load_users()
    user_map = _build_user_map(users)

    if args.owner:
        projects = [p for p in projects if p.owner_id == args.owner]

    print_projects_table(projects, user_map)


def cmd_project_show(args):
    projects = _load_projects()
    project = next((p for p in projects if p.project_id == args.id), None)
    if not project:
        error(f"No project found with ID '{args.id}'.")
        return
    users = _load_users()
    print_project_detail(project, _build_user_map(users))


def cmd_project_edit(args):
    projects = _load_projects()
    project = next((p for p in projects if p.project_id == args.id), None)
    if not project:
        error(f"No project found with ID '{args.id}'.")
        return

    if args.title:
        project.title = args.title
    if args.description:
        project.description = args.description
    if args.due_date:
        if not validate_date(args.due_date):
            error(f"'{args.due_date}' is not a valid date. Use YYYY-MM-DD.")
            return
        project.due_date = args.due_date

    _save_projects(projects)
    success(f"Updated project '{project.title}' (ID: {project.project_id})")


def cmd_project_delete(args):
    projects = _load_projects()
    target = next((p for p in projects if p.project_id == args.id), None)
    if not target:
        error(f"No project found with ID '{args.id}'.")
        return

    projects = [p for p in projects if p.project_id != args.id]
    _save_projects(projects)

    # Remove from owner's project list
    users = _load_users()
    for u in users:
        u.remove_project(args.id)
    _save_users(users)

    success(f"Deleted project '{target.title}' (ID: {args.id})")


def cmd_project_add_contributor(args):
    projects = _load_projects()
    project = next((p for p in projects if p.project_id == args.project_id), None)
    if not project:
        error(f"No project found with ID '{args.project_id}'.")
        return

    users = _load_users()
    contributor = next((u for u in users if u.user_id == args.user_id), None)
    if not contributor:
        error(f"No user found with ID '{args.user_id}'.")
        return

    project.add_contributor(args.user_id)
    _save_projects(projects)
    success(f"Added {contributor.name} as contributor to '{project.title}'")


def cmd_project_search(args):
    projects = _load_projects()
    query = args.query.lower()
    results = [p for p in projects if query in p.title.lower() or query in (p.description or "").lower()]
    users = _load_users()
    print_projects_table(results, _build_user_map(users))


# ── Subparser registration ────────────────────────────────────────────────────

def register(subparsers):
    proj_parser = subparsers.add_parser("project", help="Manage projects")
    proj_sub = proj_parser.add_subparsers(dest="project_cmd", help="Project subcommand")
    proj_sub.required = True

    # create
    p = proj_sub.add_parser("create", help="Create a new project")
    p.add_argument("--title", required=True, help="Project title")
    p.add_argument("--owner", required=True, help="Owner user ID")
    p.add_argument("--description", help="Project description")
    p.add_argument("--due-date", dest="due_date", help="Due date (YYYY-MM-DD)")
    p.set_defaults(func=cmd_project_create)

    # list
    p = proj_sub.add_parser("list", help="List all projects")
    p.add_argument("--owner", help="Filter by owner user ID")
    p.set_defaults(func=cmd_project_list)

    # show
    p = proj_sub.add_parser("show", help="Show project details")
    p.add_argument("--id", required=True, help="Project ID")
    p.set_defaults(func=cmd_project_show)

    # edit
    p = proj_sub.add_parser("edit", help="Edit a project")
    p.add_argument("--id", required=True, help="Project ID")
    p.add_argument("--title", help="New title")
    p.add_argument("--description", help="New description")
    p.add_argument("--due-date", dest="due_date", help="New due date (YYYY-MM-DD)")
    p.set_defaults(func=cmd_project_edit)

    # delete
    p = proj_sub.add_parser("delete", help="Delete a project")
    p.add_argument("--id", required=True, help="Project ID")
    p.set_defaults(func=cmd_project_delete)

    # add-contributor
    p = proj_sub.add_parser("add-contributor", help="Add a contributor to a project")
    p.add_argument("--project-id", dest="project_id", required=True, help="Project ID")
    p.add_argument("--user-id", dest="user_id", required=True, help="Contributor user ID")
    p.set_defaults(func=cmd_project_add_contributor)

    # search
    p = proj_sub.add_parser("search", help="Search projects by title or description")
    p.add_argument("query", help="Search term")
    p.set_defaults(func=cmd_project_search)
