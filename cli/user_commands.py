"""CLI subcommands for user management."""

from models.user import User
from utils import (
    load_users, save_users, load_projects,
    success, error, info, warn,
    print_users_table, print_projects_table,
    validate_email,
)
from utils.display import console


def _load_user_objects() -> list[User]:
    return [User.from_dict(u) for u in load_users()]


def _save_user_objects(users: list[User]):
    save_users([u.to_dict() for u in users])


def _build_user_map(users: list[User]) -> dict:
    return {u.user_id: u.name for u in users}


# ── Commands 

def cmd_user_create(args):
    if not validate_email(args.email):
        error(f"'{args.email}' is not a valid email address.")
        return

    users = _load_user_objects()
    if any(u.email.lower() == args.email.lower() for u in users):
        error(f"A user with email '{args.email}' already exists.")
        return

    user = User(name=args.name, email=args.email)
    users.append(user)
    _save_user_objects(users)
    success(f"Created user [bold]{user.name}[/bold] (ID: {user.user_id})")


def cmd_user_list(args):
    users = _load_user_objects()
    if not users:
        warn("No users yet. Create one with: user create --name ... --email ...")
        return
    print_users_table(users)


def cmd_user_show(args):
    from models.project import Project
    users = _load_user_objects()
    user = next((u for u in users if u.user_id == args.id), None)
    if not user:
        error(f"No user found with ID '{args.id}'.")
        return

    info(f"User: [bold]{user.name}[/bold] | Email: {user.email} | ID: {user.user_id}")

    all_projects = [Project.from_dict(p) for p in load_projects()]
    user_projects = [p for p in all_projects if p.project_id in user.project_ids]
    user_map = _build_user_map(users)
    print_projects_table(user_projects, user_map)


def cmd_user_delete(args):
    users = _load_user_objects()
    target = next((u for u in users if u.user_id == args.id), None)
    if not target:
        error(f"No user found with ID '{args.id}'.")
        return

    users = [u for u in users if u.user_id != args.id]
    _save_user_objects(users)
    success(f"Deleted user '{target.name}' (ID: {args.id})")


def cmd_user_search(args):
    users = _load_user_objects()
    query = args.query.lower()
    results = [u for u in users if query in u.name.lower() or query in u.email.lower()]
    if not results:
        warn(f"No users match '{args.query}'.")
        return
    print_users_table(results)


# ── Subparser registration ────────────────────────────────────────────────────

def register(subparsers):
    user_parser = subparsers.add_parser("user", help="Manage users")
    user_sub = user_parser.add_subparsers(dest="user_cmd", help="User subcommand")
    user_sub.required = True

    # create
    p = user_sub.add_parser("create", help="Create a new user")
    p.add_argument("--name", required=True, help="Full name")
    p.add_argument("--email", required=True, help="Email address")
    p.set_defaults(func=cmd_user_create)

    # list
    p = user_sub.add_parser("list", help="List all users")
    p.set_defaults(func=cmd_user_list)

    # show
    p = user_sub.add_parser("show", help="Show a user and their projects")
    p.add_argument("--id", required=True, help="User ID")
    p.set_defaults(func=cmd_user_show)

    # delete
    p = user_sub.add_parser("delete", help="Delete a user")
    p.add_argument("--id", required=True, help="User ID")
    p.set_defaults(func=cmd_user_delete)

    # search
    p = user_sub.add_parser("search", help="Search users by name or email")
    p.add_argument("query", help="Search term")
    p.set_defaults(func=cmd_user_search)
