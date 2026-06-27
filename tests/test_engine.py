from pathlib import Path

from review_orchestrator_core import ReviewInput, review


def _write(tmp_path: Path, name: str, content: str) -> Path:
    path = tmp_path / name
    path.write_text(content, encoding="utf-8")
    return path


def test_complete_evidence_returns_go(tmp_path: Path) -> None:
    requirements = _write(
        tmp_path,
        "requirements.md",
        """
# Checkout speed improvement

Customers need checkout totals to update immediately after a shipping option changes.

## Acceptance criteria

- [x] The total updates after shipping changes.
- [x] The previous total is not submitted after the user changes shipping.
- [x] Errors are shown beside the shipping selector.
""",
    )
    prototype = _write(tmp_path, "prototype.md", "Covers empty state, loading, error state, permission, and accessibility notes.")
    tests = _write(tmp_path, "tests.md", "pytest tests/test_checkout.py passed in CI. Manual verification passed.")
    release_notes = _write(tmp_path, "release.md", "Risk: low. Rollback: revert the checkout totals change.")

    report = review(
        ReviewInput(
            requirements_path=requirements,
            prototype_path=prototype,
            tests_path=tests,
            release_notes_path=release_notes,
            project_name="checkout",
        )
    )

    assert report.recommendation == "go"
    assert report.readiness_score == 100
    assert report.findings == []


def test_missing_test_evidence_returns_conditional_go(tmp_path: Path) -> None:
    requirements = _write(
        tmp_path,
        "requirements.md",
        """
# Account export

Users can download a copy of account data for retention and support workflows.

## Acceptance criteria

- [x] Export includes profile data.
- [x] Export excludes deleted records.
- [x] Export request produces a downloadable file.
""",
    )
    prototype = _write(tmp_path, "prototype.md", "Prototype notes include empty state, loading, and error state coverage.")
    release_notes = _write(tmp_path, "release.md", "Risk: export may be slow. Rollback: disable export link.")

    report = review(
        ReviewInput(
            requirements_path=requirements,
            prototype_path=prototype,
            tests_path=None,
            release_notes_path=release_notes,
        )
    )

    assert report.recommendation == "conditional_go"
    assert any(finding.id == "TST-001" for finding in report.findings)


def test_missing_acceptance_criteria_blocks_review(tmp_path: Path) -> None:
    requirements = _write(
        tmp_path,
        "requirements.md",
        """
# Notification preferences

Users should be able to adjust notification settings from account preferences.
There are several delivery channels and the details still need product review.
""",
    )

    report = review(ReviewInput(requirements_path=requirements))

    assert report.recommendation == "no_go"
    assert any(finding.id == "REQ-003" for finding in report.findings)


def test_failed_test_signal_blocks_review(tmp_path: Path) -> None:
    requirements = _write(
        tmp_path,
        "requirements.md",
        """
# Search filters

Search results can be filtered by owner, status, and updated date.

## Acceptance criteria

- [x] Owner filter narrows results.
- [x] Status filter narrows results.
- [x] Updated date filter narrows results.
""",
    )
    tests = _write(tmp_path, "tests.md", "Regression suite failed in test_search_filters.py.")

    report = review(ReviewInput(requirements_path=requirements, tests_path=tests))

    assert report.recommendation == "no_go"
    assert any(finding.id == "TST-002" for finding in report.findings)
