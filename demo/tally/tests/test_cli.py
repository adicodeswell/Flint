from tally.cli import main


def test_cli_add_list_done_and_summary(tmp_path, capsys):
    db_path = tmp_path / "tasks.json"

    assert main(["--db", str(db_path), "add", "Ship v1", "--priority", "high"]) == 0
    assert main(["--db", str(db_path), "done", "1"]) == 0
    assert main(["--db", str(db_path), "summary"]) == 0

    output = capsys.readouterr().out
    assert "Added #1: Ship v1 [high]" in output
    assert "Completed #1: Ship v1" in output
    assert "Total: 1 | Done: 1 | Pending: 0 | Rate: 100.0%" in output
