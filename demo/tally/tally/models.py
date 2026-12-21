"""Data models for the tally task tracker."""

from dataclasses import dataclass, field

VALID_PRIORITIES = ("low", "medium", "high")


@dataclass
class Task:
    """Represents a single task item with priority and optional tags."""

    id: int
    title: str
    priority: str = "medium"
    done: bool = False
    tags: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Validate task fields and normalize title and tags."""
        self.title = self.title.strip()
        if not self.title:
            raise ValueError("Task title cannot be empty")
        if self.priority not in VALID_PRIORITIES:
            raise ValueError(f"Invalid priority: {self.priority!r}")
        self.tags = list(self.tags)

    def to_dict(self) -> dict:
        """Serialize the task into a JSON-compatible dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "priority": self.priority,
            "done": self.done,
            "tags": list(self.tags),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Create a Task instance from a dictionary."""
        return cls(
            id=int(data["id"]),
            title=str(data["title"]),
            priority=str(data.get("priority", "medium")),
            done=bool(data.get("done", False)),
            tags=list(data.get("tags", [])),
        )
