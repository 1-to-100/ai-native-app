---
name: review-application-health
description: Run the Application Health Review management process for the current period, resolve every exception with the operator, and log the completion in system/management-checklist.md.
roles: system-administrator
group: management
summary: Run the monthly application health review, resolve each exception with the operator, and log the completion in the management checklist.
schedule:
  - mode: None
    cadence: Monthly
    action: Remind
    owner: system-administrator
---

# review-application-health

## When to use

Use this skill when `python3 scripts/management-checklist.py` shows the Application Health Review as due, or when the operator wants the review run now. It completes both tasks of the Application Health Review process in `process/management.md`. Its monthly reminder is the `schedule` entry in this skill's front matter (action `Remind`, owner `system-administrator`), which `setup-my-account` schedules for each user who holds that role; the review needs the operator, so it is never run unattended.

## Boundaries

- **Entry.** The working tree is clean, and the review is due for the period or the operator asked for it.
- **Graduation.** Every exception has a recorded resolution, `python3 scripts/check.py --all` exits 0, the operator confirms the review is complete, and one new row is in `system/management-checklist.md`.
- **Already completed.** The checklist already shows the period as completed. Say so and ask whether to log a repeat review. A repeat is a new row, never an edit.
- **Exception.** An exception is anything the checks or records show that is wrong or aging. Each is fixed now, added to the backlog through `add-to-backlog`, or accepted with the operator's word. None is skipped.
- Never record a client fact. This review looks at mechanisms and shared records, and in client folders only at the run tasks, dates, and statuses in each `process-runs.md`.

## Inputs

- The period (defaults to the current period from `scripts/management-checklist.py`).
- The operator's decision for each exception.
- The operator's confirmation that the review is complete.
- Operator email address, asked once if it is not known.

## Reads

- `process/management.md`, `formats/system/management-checklist.md`, and `system/management-checklist.md`.
- `system/application-backlog.md`, `system/question-journal.md`, and `system/proactive-runs.md`.
- Each client's `clients/<slug>/process-runs.md`, `# In Flight` dates and status only (the run's process, task, `Updated` date, and status), to find in-flight runs with no recent update.
- The output of `python3 scripts/management-checklist.py`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py`.

## Procedure

1. **Confirm it is due.** Run `python3 scripts/management-checklist.py` and read the status of Application Health Review.
2. **Run the checks.** Run `python3 scripts/check.py --all` and `python3 scripts/run-tests.py`. Each error, warning, or failing test is an exception.
3. **Find aging items.** List `Proposed`, `Ready`, and `In Progress` backlog items and open question-journal rows that have waited longer than a period without a change, and, from each client's `process-runs.md` `# In Flight` (its tasks, dates, and statuses only), in-flight runs with no recent update, and every `Failed` row in `system/proactive-runs.md` dated after the last checklist row of this process (each a failed unattended run). Each is an exception. Record a run exception by client slug, process, task, and date, never with a client fact.
4. **Resolve each exception.** Present each one, recommend fix, backlog, or accept, and wait for the operator's decision. Make the fix or add the backlog item as decided, and note the decision.
5. **Write the report.** Write a short report of what was checked, each exception, and its resolution to `tmp/review-application-health-<period>.md`. Run `python3 scripts/check.py --all` until it exits 0, present the report, and ask the operator to confirm the review is complete. Stop and wait; do not record completion until the operator confirms.
6. **Record completion.** Append one row to `# Completions` in `system/management-checklist.md` with the next unused `#`, the process name, the period, today's date, the operator email, and `None` for `Report` (the report stays in `tmp/`). Update the file header.
7. **Verify.** Run `python3 scripts/check.py` until it exits 0, then run `python3 scripts/management-checklist.py` to show the period as completed.

## Writes

- `system/management-checklist.md` (one appended row).
- `tmp/review-application-health-<period>.md`.
- Backlog rows only through `add-to-backlog`.

## Stops when

The review is recorded and `python3 scripts/check.py` passes, or the operator stops and nothing is logged.

## Never

- Never log a completion while an exception has no recorded resolution.
- Never edit or delete an earlier checklist row.
- In a client folder, read only the run tasks, dates, and statuses in `process-runs.md`, and never record a client fact.
- Never fix an exception the operator has not agreed to.
