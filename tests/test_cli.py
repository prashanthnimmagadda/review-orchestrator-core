from pathlib import Path

from review_orchestrator_core.cli import main


def test_cli_writes_reports_and_returns_success(tmp_path: Path, capsys) -> None:
    requirements = tmp_path / "requirements.md"
    requirements.write_text(
        """
# Billing reminder

Customers need a reminder before annual renewal.
The first release covers annual plans only and avoids changing monthly billing behavior.
The reminder appears on the billing settings screen and can be dismissed by the account owner.
Support teams need this behavior so renewal questions can be answered with a consistent source of truth.

## Acceptance criteria

- [x] Reminder is sent before renewal.
- [x] User can dismiss reminder.
- [x] Reminder does not send after cancellation.
""",
        encoding="utf-8",
    )
    prototype = tmp_path / "prototype.md"
    prototype.write_text("Includes empty state, loading, error state, and accessibility notes.", encoding="utf-8")
    tests = tmp_path / "tests.md"
    tests.write_text("Unit and integration tests passed.", encoding="utf-8")
    release = tmp_path / "release.md"
    release.write_text("Risk: low. Rollback: revert reminder scheduler.", encoding="utf-8")
    json_out = tmp_path / "dist" / "report.json"
    md_out = tmp_path / "dist" / "report.md"

    exit_code = main(
        [
            "review",
            "--requirements",
            str(requirements),
            "--prototype",
            str(prototype),
            "--tests",
            str(tests),
            "--release-notes",
            str(release),
            "--project-name",
            "billing",
            "--output-json",
            str(json_out),
            "--output-md",
            str(md_out),
        ]
    )

    stdout = capsys.readouterr().out
    assert exit_code == 0
    assert "Recommendation: `go`" in stdout
    assert '"recommendation": "go"' in json_out.read_text(encoding="utf-8")
    assert "Review Orchestrator Report" in md_out.read_text(encoding="utf-8")


def test_cli_returns_two_for_missing_requirements(tmp_path: Path, capsys) -> None:
    exit_code = main(["review", "--requirements", str(tmp_path / "missing.md")])

    stderr = capsys.readouterr().err
    assert exit_code == 2
    assert "requirements file not found" in stderr


def test_cli_returns_one_for_blocked_review(tmp_path: Path) -> None:
    requirements = tmp_path / "requirements.md"
    requirements.write_text("# Thin spec\n\nNo acceptance criteria yet.", encoding="utf-8")

    exit_code = main(["review", "--requirements", str(requirements)])

    assert exit_code == 1
