#!/usr/bin/env python3
"""List the unattended scheduled and triggered tasks and their recent runs.

Reads the Agent Scheduled and Agent Triggered tasks in process/, the `schedule` and `trigger` entries in skill
front matter that run them, and the runs logged in system/proactive-runs.md. For each task it prints the process,
the task, its first Owner Role, its skill and mode, the cadence or event of its Run entry, and its last 5 runs.
It gives no verdict: unattended tasks are fully trusted. Never edits a file. Accepts `--root PATH`.
Uses only the standard library.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402

RECENT_RUNS = 5


def main(argv: list[str]) -> int:
    root = Path(__file__).resolve().parent.parent
    index = 0
    while index < len(argv):
        if argv[index] == "--root" and index + 1 < len(argv):
            root = Path(argv[index + 1]).resolve()
            index += 2
        else:
            index += 1
    check.configure(root)
    tasks = check.proactive_tasks()
    if not tasks:
        print("No Agent Scheduled or Agent Triggered task is defined in process/.")
        return 0
    body = check.read_system_body("proactive-runs.md")
    rows: list[list[str]] = []
    if body is not None:
        sections = check.parse_sections(body, 1)
        if sections:
            rows = check.parse_table(sections[0][1], check.RUN_COLUMNS, [], "") or []
    entries = check.skill_entries()
    print("Scheduled and triggered tasks")
    for (process, task_name), task in tasks.items():
        owner = task.roles[0] if task.roles else "None"
        kind = check.ENTRY_TYPES[task.type]
        runs_on = [
            entry[check.ENTRY_KINDS[kind]]
            for skill, entry in entries
            if skill == task.skill and entry["kind"] == kind and entry["mode"] == task.mode
            and entry["action"] == "Run" and entry["owner"] == owner
        ]
        detail = "; ".join(runs_on) or "no Run entry"
        print(f"{process} / {task_name} ({task.type}; owner {owner}; skill {task.skill} {task.mode}; {kind} {detail})".replace("  ", " "))
        recent = [row for row in rows if row[2] == process and row[3] == task_name][-RECENT_RUNS:]
        if not recent:
            print("  no runs logged")
        for number, day, _, _, _, trigger, outcome, proposal in recent:
            print(f"  #{number} {day} {outcome} {proposal} ({trigger})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
