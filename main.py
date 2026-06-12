#!/usr/bin/env python3
"""
Project Management CLI Tool

Entry point for the cl project tracker system.

Usage:
    python main.py user create --name "Alice" --email "alice@example.com"
    python main.py project create --title "Sprint 1" --owner <user_id>
    python main.py task add --project-id <project_id> --title "Implement login"
    python main.py --help
"""

import argparse
import logging
import sys

from utils.storage import ensure_data_dir
from cli import user_commands, project_commands, task_commands

logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s: %(message)s",
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pm",
        description="🗂  Project Management CLI Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py user create --name "Alice" --email "alice@example.com"
  python main.py user list
  python main.py project create --title "Website Redesign" --owner <user_id> --due-date 2025-12-31
  python main.py project show --id <project_id>
  python main.py task add --project-id <project_id> --title "Write tests"
  python main.py task complete --project-id <project_id> --task-id <task_id>
        """,
    )

    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose/debug logging",
    )

    subparsers = parser.add_subparsers(dest="command", help="Top-level command")
    subparsers.required = True

    # Register command groups
    user_commands.register(subparsers)
    project_commands.register(subparsers)
    task_commands.register(subparsers)

    return parser


def main():
    ensure_data_dir()
    parser = build_parser()
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
