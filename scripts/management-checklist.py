#!/usr/bin/env python3
"""Show which management processes are due or completed for the current period.

Reads the management processes in process/management.md and the completions logged in
system/management-checklist.md, and prints one line per process. Never edits a file.
Today's date comes from `--today YYYY-MM-DD`, else the AINATIVE_TODAY test variable, else the real date.
Uses only the standard library.
"""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402


def main(argv: list[str]) -> int:
    root = Path(__file__).resolve().parent.parent
    day_text = ""
    index = 0
    while index < len(argv):
        if argv[index] == "--root" and index + 1 < len(argv):
            root = Path(argv[index + 1]).resolve()
            index += 2
        elif argv[index] == "--today" and index + 1 < len(argv):
            day_text = argv[index + 1]
            index += 2
        else:
            index += 1
    check.configure(root)
    try:
        if day_text:
            if not check.DATE_RE.match(day_text):
                raise ValueError(f"--today must be YYYY-MM-DD, got {day_text!r}")
            check.TODAY_OVERRIDE = dt.date.fromisoformat(day_text)
        today = check.today()
    except ValueError as exc:
        print(f"ERROR {exc}")
        return 1

    processes = check.management_processes()
    if not processes:
        print("No management processes are defined in process/management.md.")
        return 0
    completed: dict[tuple[str, str], tuple[str, str]] = {}
    body = check.read_system_body("management-checklist.md")
    rows = None
    if body is not None:
        sections = check.parse_sections(body, 1)
        if sections:
            rows = check.parse_table(sections[0][1], check.CHECKLIST_COLUMNS, [], "")
    for _, name, period, done, by, _ in rows or []:
        completed.setdefault((name, period), (done, by))
    print(f"Management checklist for {today.isoformat()}")
    for name, cadence in processes.items():
        if cadence == "On Demand":
            print(f"On demand  {name} (never scheduled)")
            continue
        period = check.period_key(cadence, today)
        record = completed.get((name, period))
        if record:
            print(f"Completed  {name} ({cadence}, {period}) on {record[0]} by {record[1]}")
        else:
            print(f"Due        {name} ({cadence}, {period})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
