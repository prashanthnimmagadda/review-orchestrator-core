from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any


class Recommendation(StrEnum):
    GO = "go"
    CONDITIONAL_GO = "conditional_go"
    NO_GO = "no_go"


class Severity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    BLOCKER = "blocker"


@dataclass(frozen=True)
class ReviewInput:
    requirements_path: Path
    prototype_path: Path | None = None
    tests_path: Path | None = None
    release_notes_path: Path | None = None
    project_name: str = "project"


@dataclass(frozen=True)
class Evidence:
    source: str
    line: int | None = None
    quote: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "line": self.line,
            "quote": self.quote,
        }


@dataclass(frozen=True)
class Finding:
    id: str
    stage: str
    severity: Severity
    title: str
    detail: str
    evidence: list[Evidence] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "stage": self.stage,
            "severity": self.severity.value,
            "title": self.title,
            "detail": self.detail,
            "evidence": [item.to_dict() for item in self.evidence],
        }


@dataclass(frozen=True)
class StageSummary:
    name: str
    status: str
    finding_count: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "status": self.status,
            "findingCount": self.finding_count,
        }


@dataclass(frozen=True)
class ReviewReport:
    project_name: str
    recommendation: Recommendation
    readiness_score: int
    summary: str
    stages: list[StageSummary]
    findings: list[Finding]
    generated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def to_dict(self) -> dict[str, Any]:
        return {
            "schemaVersion": "review-orchestrator.report.v1",
            "projectName": self.project_name,
            "recommendation": self.recommendation.value,
            "readinessScore": self.readiness_score,
            "summary": self.summary,
            "generatedAt": self.generated_at.isoformat(),
            "stages": [stage.to_dict() for stage in self.stages],
            "findings": [finding.to_dict() for finding in self.findings],
        }
