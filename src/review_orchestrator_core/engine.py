from __future__ import annotations

from .io import first_matching_line, read_text, source_name
from .models import Evidence, Finding, Recommendation, ReviewInput, ReviewReport, Severity, StageSummary


def review(review_input: ReviewInput) -> ReviewReport:
    requirements = read_text(review_input.requirements_path)
    prototype = read_text(review_input.prototype_path)
    tests = read_text(review_input.tests_path)
    release_notes = read_text(review_input.release_notes_path)

    findings: list[Finding] = []
    findings.extend(_review_requirements(source_name(review_input.requirements_path, "requirements"), requirements))
    findings.extend(_review_prototype(source_name(review_input.prototype_path, "prototype"), prototype))
    findings.extend(_review_tests(source_name(review_input.tests_path, "test evidence"), tests))
    findings.extend(_review_release_notes(source_name(review_input.release_notes_path, "release notes"), release_notes))

    recommendation = _recommendation(findings)
    readiness_score = _readiness_score(findings)
    stages = _stage_summaries(findings)
    summary = _summary(recommendation, findings)

    return ReviewReport(
        project_name=review_input.project_name,
        recommendation=recommendation,
        readiness_score=readiness_score,
        summary=summary,
        stages=stages,
        findings=findings,
    )


def _review_requirements(source: str, text: str) -> list[Finding]:
    findings: list[Finding] = []
    stripped = text.strip()
    if not stripped:
        return [
            Finding(
                id="REQ-001",
                stage="requirements",
                severity=Severity.BLOCKER,
                title="Requirements document is missing",
                detail="A release decision needs a written requirements source.",
                evidence=[Evidence(source=source)],
            )
        ]

    if len(stripped) < 300:
        findings.append(
            Finding(
                id="REQ-002",
                stage="requirements",
                severity=Severity.WARNING,
                title="Requirements are thin",
                detail="The requirements source is short; reviewers may not have enough context to make a durable release decision.",
                evidence=[Evidence(source=source)],
            )
        )

    if not _has_acceptance_criteria(stripped):
        findings.append(
            Finding(
                id="REQ-003",
                stage="requirements",
                severity=Severity.BLOCKER,
                title="Acceptance criteria are missing",
                detail="Add explicit acceptance criteria so reviewers can connect implementation and tests to the intended behavior.",
                evidence=[Evidence(source=source)],
            )
        )

    unresolved = first_matching_line(source, stripped, ["todo", "tbd", "unclear", "needs decision", "open question"])
    if unresolved:
        findings.append(
            Finding(
                id="REQ-004",
                stage="requirements",
                severity=Severity.BLOCKER,
                title="Requirements contain unresolved decisions",
                detail="Resolve placeholder or open-question language before using the document as release evidence.",
                evidence=[unresolved],
            )
        )

    conflict = first_matching_line(source, stripped, ["conflict", "contradiction", "mutually exclusive"])
    if conflict:
        findings.append(
            Finding(
                id="REQ-005",
                stage="requirements",
                severity=Severity.BLOCKER,
                title="Requirements indicate a conflict",
                detail="Resolve contradictory requirements before approving the release.",
                evidence=[conflict],
            )
        )

    return findings


def _review_prototype(source: str, text: str) -> list[Finding]:
    if not text.strip():
        return [
            Finding(
                id="PRO-001",
                stage="prototype",
                severity=Severity.WARNING,
                title="Prototype evidence is missing",
                detail="Attach a prototype link, screenshot notes, or implementation walkthrough before final approval.",
                evidence=[Evidence(source=source)],
            )
        ]

    findings: list[Finding] = []
    state_evidence = first_matching_line(source, text, ["empty state", "loading", "error state", "permission", "accessibility"])
    if not state_evidence:
        findings.append(
            Finding(
                id="PRO-002",
                stage="prototype",
                severity=Severity.WARNING,
                title="Prototype state coverage is unclear",
                detail="Document empty, loading, error, permission, or accessibility states that affect user readiness.",
                evidence=[Evidence(source=source)],
            )
        )
    return findings


def _review_tests(source: str, text: str) -> list[Finding]:
    stripped = text.strip()
    if not stripped:
        return [
            Finding(
                id="TST-001",
                stage="test_evidence",
                severity=Severity.WARNING,
                title="Test evidence is missing",
                detail="Attach test output, manual verification notes, or CI evidence before final approval.",
                evidence=[Evidence(source=source)],
            )
        ]

    failed = first_matching_line(source, stripped, ["failed", "failure", "error:", "traceback", "regression"])
    if failed:
        return [
            Finding(
                id="TST-002",
                stage="test_evidence",
                severity=Severity.BLOCKER,
                title="Test evidence includes a failure signal",
                detail="Resolve failing or regressed checks before approving the release.",
                evidence=[failed],
            )
        ]

    success = first_matching_line(source, stripped, ["passed", "success", "green", "verified"])
    if not success:
        return [
            Finding(
                id="TST-003",
                stage="test_evidence",
                severity=Severity.WARNING,
                title="Test outcome is not explicit",
                detail="Record a clear pass/fail result, command, and timestamp for the verification evidence.",
                evidence=[Evidence(source=source)],
            )
        ]
    return []


def _review_release_notes(source: str, text: str) -> list[Finding]:
    stripped = text.strip()
    if not stripped:
        return [
            Finding(
                id="REL-001",
                stage="release_notes",
                severity=Severity.WARNING,
                title="Release notes are missing",
                detail="Add user-facing changes, risks, and rollout notes before publishing.",
                evidence=[Evidence(source=source)],
            )
        ]

    findings: list[Finding] = []
    if not first_matching_line(source, stripped, ["risk", "known issue", "limitation"]):
        findings.append(
            Finding(
                id="REL-002",
                stage="release_notes",
                severity=Severity.WARNING,
                title="Release risks are not stated",
                detail="Call out known risks, limitations, or explicitly state that none are known.",
                evidence=[Evidence(source=source)],
            )
        )
    if not first_matching_line(source, stripped, ["rollback", "revert", "mitigation"]):
        findings.append(
            Finding(
                id="REL-003",
                stage="release_notes",
                severity=Severity.WARNING,
                title="Rollback plan is missing",
                detail="Document how maintainers should revert, pause, or mitigate the release if problems appear.",
                evidence=[Evidence(source=source)],
            )
        )
    return findings


def _has_acceptance_criteria(text: str) -> bool:
    lowered = text.lower()
    if "no acceptance criteria" in lowered or "without acceptance criteria" in lowered:
        return False
    return (
        "acceptance criteria" in lowered
        or "given " in lowered and "when " in lowered and "then " in lowered
        or "- [ ]" in lowered
        or "- [x]" in lowered
    )


def _recommendation(findings: list[Finding]) -> Recommendation:
    if any(finding.severity == Severity.BLOCKER for finding in findings):
        return Recommendation.NO_GO
    if any(finding.severity == Severity.WARNING for finding in findings):
        return Recommendation.CONDITIONAL_GO
    return Recommendation.GO


def _readiness_score(findings: list[Finding]) -> int:
    score = 100
    for finding in findings:
        if finding.severity == Severity.BLOCKER:
            score -= 30
        elif finding.severity == Severity.WARNING:
            score -= 10
    return max(score, 0)


def _stage_summaries(findings: list[Finding]) -> list[StageSummary]:
    stage_names = ["requirements", "prototype", "test_evidence", "release_notes"]
    summaries: list[StageSummary] = []
    for stage_name in stage_names:
        stage_findings = [finding for finding in findings if finding.stage == stage_name]
        if any(finding.severity == Severity.BLOCKER for finding in stage_findings):
            status = "blocked"
        elif stage_findings:
            status = "needs_attention"
        else:
            status = "clear"
        summaries.append(StageSummary(name=stage_name, status=status, finding_count=len(stage_findings)))
    return summaries


def _summary(recommendation: Recommendation, findings: list[Finding]) -> str:
    blockers = sum(1 for finding in findings if finding.severity == Severity.BLOCKER)
    warnings = sum(1 for finding in findings if finding.severity == Severity.WARNING)
    if recommendation == Recommendation.GO:
        return "All required review stages are clear."
    if recommendation == Recommendation.CONDITIONAL_GO:
        return f"Review can proceed conditionally with {warnings} warning(s) to resolve or accept."
    return f"Review is blocked by {blockers} blocker(s) and {warnings} warning(s)."
