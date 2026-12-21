"""Command-line interface for the tally task tracker."""

import argparse
from pathlib import Path

from .store import TaskStore

DEFAULT_DB = Path("tasks.json")


def build_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser."""
    parser = argparse.ArgumentParser(prog="tally", description="Simple task tracker")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Path to tasks JSON file")
    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="Add a new task")
    add_p.add_argument("title")
    add_p.add_argument("--priority", default="medium", choices=["low", "medium", "high"])
    add_p.add_argument("--tag", action="append", default=[])

    list_p = sub.add_parser("list", help="List tasks")
    list_p.add_argument("--pending", action="store_true", help="Only show pending tasks")
    list_p.add_argument("--tag", default=None)
    list_p.add_argument("--sort-priority", action="store_true")

    done_p = sub.add_parser("done", help="Mark a task as completed")
    done_p.add_argument("task_id", type=int)

    rm_p = sub.add_parser("remove", help="Remove a task")
    rm_p.add_argument("task_id", type=int)

    search_p = sub.add_parser("search", help="Search tasks by title")
    search_p.add_argument("query")

    sub.add_parser("summary", help="Show task summary")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the tally CLI with the given argument list."""
    parser = build_parser()
    args = parser.parse_args(argv)

    store = TaskStore()
    if args.db.exists():
        store.load(args.db)

    if args.command == "add":
        task = store.add(args.title, priority=args.priority, tags=args.tag)
        store.save(args.db)
        print(f"Added #{task.id}: {task.title} [{task.priority}]")
    elif args.command == "list":
        tasks = store.list_tasks(
            include_done=not args.pending,
            tag=args.tag,
            sort_by_priority=args.sort_priority,
        )
        for task in tasks:
            mark = "x" if task.done else " "
            print(f"[{mark}] #{task.id} ({task.priority}) {task.title}")
    elif args.command == "done":
        task = store.complete(args.task_id)
        store.save(args.db)
        print(f"Completed #{task.id}: {task.title}")
    elif args.command == "remove":
        store.remove(args.task_id)
        store.save(args.db)
        print(f"Removed #{args.task_id}")
    elif args.command == "search":
        for task in store.search(args.query):
            print(f"#{task.id} {task.title}")
    elif args.command == "summary":
        stats = store.summary()
        print(
            f"Total: {stats['total']} | "
            f"Done: {stats['completed']} | "
            f"Pending: {stats['pending']} | "
            f"Rate: {stats['completion_rate']}%"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
