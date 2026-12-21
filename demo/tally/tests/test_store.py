import pytest

from tally.store import TaskStore


def test_add_and_get_task():
    store = TaskStore()
    task = store.add("Buy milk", priority="low", tags=["errands"])

    assert task.id == 1
    assert store.get(1) is task


def test_get_missing_task_raises_key_error():
    store = TaskStore()
    with pytest.raises(KeyError):
        store.get(99)


def test_complete_task_marks_done():
    store = TaskStore()
    store.add("Write docs")
    completed = store.complete(1)

    assert completed.done is True
    assert store.get(1).done is True


def test_complete_missing_task_raises_key_error():
    store = TaskStore()
    with pytest.raises(KeyError):
        store.complete(42)


def test_remove_task():
    store = TaskStore()
    store.add("Temp task")
    store.remove(1)

    with pytest.raises(KeyError):
        store.get(1)


def test_list_tasks_filters_by_pending_and_tag():
    store = TaskStore()
    t1 = store.add("Fix login", tags=["auth", "backend"])
    t2 = store.add("Update README", tags=["docs"])
    store.complete(t1.id)

    pending = store.list_tasks(include_done=False)
    assert [t.id for t in pending] == [t2.id]

    auth_tasks = store.list_tasks(tag="AUTH")
    assert [t.id for t in auth_tasks] == [t1.id]


def test_list_tasks_sorts_by_priority_high_to_low():
    store = TaskStore()
    store.add("Low task", priority="low")
    store.add("High task", priority="high")
    store.add("Medium task", priority="medium")

    ordered = store.list_tasks(sort_by_priority=True)
    assert [t.priority for t in ordered] == ["high", "medium", "low"]


def test_search_is_case_insensitive():
    store = TaskStore()
    store.add("Fix API timeout")
    store.add("Write unit tests")

    matches = store.search("api")
    assert len(matches) == 1
    assert matches[0].title == "Fix API timeout"


def test_summary_counts_and_empty_store():
    store = TaskStore()
    assert store.summary() == {
        "total": 0,
        "completed": 0,
        "pending": 0,
        "completion_rate": 0.0,
    }

    store.add("One")
    store.add("Two")
    store.complete(1)
    assert store.summary() == {
        "total": 2,
        "completed": 1,
        "pending": 1,
        "completion_rate": 50.0,
    }


def test_save_and_load_preserves_tasks_and_next_id(tmp_path):
    db_file = tmp_path / "tasks.json"

    store = TaskStore()
    store.add("First", priority="high", tags=["core"])
    t2 = store.add("Second", priority="low")
    store.complete(t2.id)
    store.save(db_file)

    reloaded = TaskStore()
    reloaded.load(db_file)
    t3 = reloaded.add("Third")

    assert len(reloaded.list_tasks()) == 3
    assert t3.id == 3
    assert reloaded.get(2).done is True
