from __future__ import annotations

from pathlib import Path

from .models import Evidence


def read_text(path: Path | None) -> str:
    if path is None:
        return ""
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def first_matching_line(source: str, text: str, needles: list[str]) -> Evidence | None:
    lowered_needles = [needle.lower() for needle in needles]
    for index, line in enumerate(text.splitlines(), start=1):
        lowered = line.lower()
        if any(needle in lowered for needle in lowered_needles):
            quote = line.strip()
            return Evidence(source=source, line=index, quote=quote[:220] if quote else None)
    return None


def source_name(path: Path | None, fallback: str) -> str:
    return str(path) if path else fallback
