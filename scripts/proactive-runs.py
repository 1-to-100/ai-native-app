#!/usr/bin/env python3
"""Report which Automation stages are bound to a schedule or trigger and whether each is eligible to run proactively.

Reads the Recurring and On Trigger Automation stages in process/ and the runs logged in
system/proactive-runs.md. A stage is eligible when it has at least 3 Accepted runs in the last 30 days and
no Corrected, Rejected, or Failed run. Never edits a file. Today's date comes from `--today YYYY-MM-DD`,
else the AINATIVE_TODAY test variable, else the real date. Uses only the standard library.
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
    stages = check.proactive_stages()
    if not stages:
        print("No Automation stage is bound to a schedule or trigger in process/.")
        return 0
    body = check.read_system_body("proactive-runs.md")
    rows: list[list[str]] = []
    if body is not None:
        sections = check.parse_sections(body, 1)
        if sections:
            rows = check.parse_table(sections[0][1], check.RUN_COLUMNS, [], "") or []
    print(f"Proactive stages on {today.isoformat()}")
    for (process, stage), (mode, detail, skill) in stages.items():
        eligible, reason = check.stage_eligibility(rows, process, stage, today)
        label = "Eligible    " if eligible else "Not eligible"
        print(f"{label} {process} / {stage} ({mode}: {detail}; skill {skill}): {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
