from __future__ import annotations

import json

from .models import ReviewReport


def render_json(report: ReviewReport) -> str:
    return json.dumps(report.to_dict(), indent=2, sort_keys=True) + "\n"


def render_markdown(report: ReviewReport) -> str:
    lines = [
        f"# Review Orchestrator Report: {report.project_name}",
        "",
        f"- Recommendation: `{report.recommendation.value}`",
        f"- Readiness score: `{report.readiness_score}`",
        f"- Generated at: `{report.generated_at.isoformat()}`",
        "",
        report.summary,
        "",
        "## Stages",
        "",
    ]
    for stage in report.stages:
        lines.append(f"- `{stage.name}`: `{stage.status}` ({stage.finding_count} finding(s))")
    lines.extend(["", "## Findings", ""])
    if not report.findings:
        lines.append("No findings.")
    for finding in report.findings:
        lines.extend(
            [
                f"### {finding.id}: {finding.title}",
                "",
                f"- Stage: `{finding.stage}`",
                f"- Severity: `{finding.severity.value}`",
                f"- Detail: {finding.detail}",
            ]
        )
        for evidence in finding.evidence:
            location = evidence.source
            if evidence.line is not None:
                location = f"{location}:{evidence.line}"
            if evidence.quote:
                lines.append(f"- Evidence: `{location}` - {evidence.quote}")
            else:
                lines.append(f"- Evidence: `{location}`")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
