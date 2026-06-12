"""Display utilities using the `rich` library for pretty CLI output."""

from rich.console import Console
from rich.table import Table
from rich import box
from rich.panel import Panel
from rich.text import Text

console = Console()


def success(msg: str):
    console.print(f"[bold green]✔[/bold green] {msg}")


def error(msg: str):
    console.print(f"[bold red]✘[/bold red] {msg}")


def info(msg: str):
    console.print(f"[bold cyan]ℹ[/bold cyan] {msg}")


def warn(msg: str):
    console.print(f"[bold yellow]⚠[/bold yellow] {msg}")


# ── Table renderers 

def print_users_table(users: list):
    if not users:
        warn("No users found.")
        return
    table = Table(title="Users", box=box.ROUNDED, show_lines=True)
    table.add_column("ID", style="dim", width=10)
    table.add_column("Name", style="bold")
    table.add_column("Email", style="cyan")
    table.add_column("Projects", justify="center")
    table.add_column("Created", style="dim")
    for u in users:
        table.add_row(
            u.user_id,
            u.name,
            u.email,
            str(len(u.project_ids)),
            u.created_at[:10],
        )
    console.print(table)


def print_projects_table(projects: list, user_map: dict = None):
    if not projects:
        warn("No projects found.")
        return
    table = Table(title="Projects", box=box.ROUNDED, show_lines=True)
    table.add_column("ID", style="dim", width=10)
    table.add_column("Title", style="bold")
    table.add_column("Owner", style="cyan")
    table.add_column("Due Date")
    table.add_column("Tasks", justify="center")
    table.add_column("Progress", justify="right")
    table.add_column("Status")

    for p in projects:
        owner_label = user_map.get(p.owner_id, p.owner_id) if user_map else (p.owner_id or "—")
        due = p.due_date[:10] if p.due_date else "—"
        rate = p.completion_rate()
        bar = _progress_bar(rate)
        overdue = "[red]OVERDUE[/red]" if p.is_overdue() and rate < 1.0 else "[green]OK[/green]"
        table.add_row(
            p.project_id,
            p.title,
            owner_label,
            due,
            str(len(p.tasks)),
            bar,
            overdue,
        )
    console.print(table)


def print_tasks_table(tasks: list, user_map: dict = None):
    if not tasks:
        warn("No tasks found.")
        return
    table = Table(title="Tasks", box=box.ROUNDED, show_lines=True)
    table.add_column("ID", style="dim", width=10)
    table.add_column("Title", style="bold")
    table.add_column("Description")
    table.add_column("Status")
    table.add_column("Assigned To")
    table.add_column("Created", style="dim")

    status_styles = {"done": "green", "in_progress": "yellow", "todo": "white"}

    for t in tasks:
        style = status_styles.get(t.status, "white")
        assignee = user_map.get(t.assigned_to, t.assigned_to) if (user_map and t.assigned_to) else (t.assigned_to or "—")
        table.add_row(
            t.task_id,
            t.title,
            t.description or "—",
            Text(t.status, style=style),
            assignee,
            t.created_at[:10],
        )
    console.print(table)


def print_project_detail(project, user_map: dict = None):
    owner = user_map.get(project.owner_id, project.owner_id) if user_map else (project.owner_id or "—")
    contributors = [user_map.get(c, c) for c in project.contributor_ids] if user_map else project.contributor_ids
    rate = project.completion_rate()
    panel_text = (
        f"[bold]ID:[/bold] {project.project_id}\n"
        f"[bold]Title:[/bold] {project.title}\n"
        f"[bold]Description:[/bold] {project.description or '—'}\n"
        f"[bold]Owner:[/bold] {owner}\n"
        f"[bold]Contributors:[/bold] {', '.join(contributors) or '—'}\n"
        f"[bold]Due Date:[/bold] {project.due_date or '—'}\n"
        f"[bold]Progress:[/bold] {_progress_bar(rate)} ({int(rate*100)}%)\n"
        f"[bold]Overdue:[/bold] {'Yes' if project.is_overdue() and rate < 1.0 else 'No'}\n"
    )
    console.print(Panel(panel_text, title=f"Project: {project.title}", border_style="cyan"))
    if project.tasks:
        print_tasks_table(project.tasks, user_map)


def _progress_bar(rate: float, width: int = 12) -> str:
    filled = int(rate * width)
    bar = "█" * filled + "░" * (width - filled)
    color = "green" if rate == 1.0 else "yellow" if rate > 0 else "red"
    return f"[{color}]{bar}[/{color}]"