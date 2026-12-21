import pytest

from tally.models import Task


def test_task_strips_title_and_validates_priority():
    task = Task(id=1, title="  Write tests  ", priority="high")
    assert task.title == "Write tests"
    assert task.priority == "high"
    assert task.done is False


def test_task_rejects_empty_title():
    with pytest.raises(ValueError):
        Task(id=1, title="   ")


def test_task_rejects_invalid_priority():
    with pytest.raises(ValueError):
        Task(id=1, title="Valid", priority="urgent")


def test_task_normalizes_and_deduplicates_tags():
    task = Task(id=1, title="Refactor", tags=[" Backend ", "api", "API", "backend", "  "])
    assert task.tags == ["backend", "api"]


def test_task_roundtrip_dict():
    original = Task(id=3, title="Deploy", priority="low", done=True, tags=["ops"])
    restored = Task.from_dict(original.to_dict())
    assert restored == original
