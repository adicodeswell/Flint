"""In-memory and JSON-backed storage for tasks."""

import json
from pathlib import Path

from .models import Task


class TaskStore:
    """Manages a collection of tasks and supports JSON persistence."""

    def __init__(self) -> None:
        """Initialize an empty task store."""
        self._tasks: list[Task] = []
        self._next_id: int = 1

    def add(
        self,
        title: str,
        priority: str = "medium",
        tags: list[str] | None = None,
    ) -> Task:
        """Create and store a new task with an auto-incremented ID."""
        task = Task(
            id=self._next_id,
            title=title,
            priority=priority,
            tags=tags or [],
        )
        self._next_id += 1
        self._tasks.append(task)
        return task

    def get(self, task_id: int) -> Task:
        """Return the task with the given ID, or raise KeyError if missing."""
        for task in self._tasks:
            if task.id == task_id:
                return task
        raise KeyError(f"Task {task_id} not found")

    def complete(self, task_id: int) -> Task | None:
        """Mark a task as completed and return it, raising KeyError if missing."""
        for task in self._tasks:
            if task.id == task_id:
                task.done = True
                return task
        return None

    def remove(self, task_id: int) -> None:
        """Delete the task with the given ID, or raise KeyError if missing."""
        task = self.get(task_id)
        self._tasks.remove(task)

    def list_tasks(
        self,
        include_done: bool = True,
        tag: str | None = None,
        sort_by_priority: bool = False,
    ) -> list[Task]:
        """Return tasks, optionally filtered by completion or tag and sorted by priority."""
        results = list(self._tasks)

        if not include_done:
            results = [t for t in results if not t.done]

        if tag is not None:
            clean_tag = tag.strip().lower()
            results = [t for t in results if clean_tag in [x.lower() for x in t.tags]]

        if sort_by_priority:
            results.sort(key=lambda t: t.priority)

        return results

    def search(self, query: str) -> list[Task]:
        """Return tasks whose title contains the query string (case-insensitive)."""
        q = query.strip()
        if not q:
            return []
        return [t for t in self._tasks if q in t.title]

    def summary(self) -> dict[str, int | float]:
        """Return total, completed, pending counts and completion rate percentage."""
        total = len(self._tasks)
        completed = sum(1 for t in self._tasks if t.done)
        pending = total - completed
        completion_rate = round((completed / total) * 100, 1)
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "completion_rate": completion_rate,
        }

    def save(self, path: str | Path) -> None:
        """Write all tasks to a JSON file at the given path."""
        data = [t.to_dict() for t in self._tasks]
        Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, path: str | Path) -> None:
        """Load tasks from a JSON file and update the next available ID."""
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        self._tasks = [Task.from_dict(item) for item in raw]
        self._next_id = 1
