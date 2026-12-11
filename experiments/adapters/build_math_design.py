"""Rebuild the archived November 2026 math protocol document."""
from __future__ import annotations

from pathlib import Path

import build_report

REPO = Path(__file__).resolve().parents[2]
build_report.SOURCE = Path(__file__).with_name("report-sources") / "Math-Experimental-Design.md"
build_report.TARGET = REPO / "docs" / "archive" / "plan-2026-11" / "Math-Experimental-Design.docx"


def main() -> int:
    build_report.build()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
