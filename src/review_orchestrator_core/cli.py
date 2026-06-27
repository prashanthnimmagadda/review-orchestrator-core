from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .engine import review
from .models import Recommendation, ReviewInput
from .render import render_json, render_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="review-orchestrator")
    subparsers = parser.add_subparsers(dest="command", required=True)

    review_parser = subparsers.add_parser("review", help="Run a staged product and release readiness review.")
    review_parser.add_argument("--requirements", required=True, type=Path, help="Path to requirements or PRD markdown.")
    review_parser.add_argument("--prototype", type=Path, help="Path to prototype evidence notes.")
    review_parser.add_argument("--tests", type=Path, help="Path to test evidence notes.")
    review_parser.add_argument("--release-notes", type=Path, help="Path to release notes.")
    review_parser.add_argument("--project-name", default="project", help="Name to include in the report.")
    review_parser.add_argument("--output-json", type=Path, help="Write the JSON report to this path.")
    review_parser.add_argument("--output-md", type=Path, help="Write the Markdown report to this path.")
    review_parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Stdout format.")

    args = parser.parse_args(argv)
    if args.command == "review":
        return _review_command(args)
    parser.error("unknown command")
    return 2


def _review_command(args: argparse.Namespace) -> int:
    if not args.requirements.exists():
        print(f"requirements file not found: {args.requirements}", file=sys.stderr)
        return 2

    review_input = ReviewInput(
        requirements_path=args.requirements,
        prototype_path=args.prototype,
        tests_path=args.tests,
        release_notes_path=args.release_notes,
        project_name=args.project_name,
    )
    report = review(review_input)
    markdown = render_markdown(report)
    json_report = render_json(report)

    if args.output_md:
        _write(args.output_md, markdown)
    if args.output_json:
        _write(args.output_json, json_report)

    print(json_report if args.format == "json" else markdown, end="")
    if report.recommendation == Recommendation.NO_GO:
        return 1
    return 0


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
