# Format: system/management-checklist (version 2)

## Purpose

The log of completed management reviews. Management processes in `process/management.md` check on a set rhythm that the application as a whole is working and force exceptions to resolution. This record holds one row for each completion, so `scripts/management-checklist.py` can show which management processes are due or completed for the current period. It holds no client facts.

## Location

`system/management-checklist.md`. One repository-wide registry.

## Header

The system header defined in `formats/README.md` with `format: system/management-checklist` and `format_version: 2`. No `client` key.

## Body

```markdown
# Completions
| # | Process | Period | Completed | Completed By | Report |
| --- | --- | --- | --- | --- | --- |

One row per completed review, or the single line `None`. `#` is a positive integer, unique and never reused. `Process` is the exact `# <Process Name>` heading of a process in `process/management.md`. `Period` is the period the process names: the period the review covers unless the process says otherwise, written as the process's `## Default Cadence` requires: `YYYY-MM-DD` for Daily and On Demand, `YYYY-Www` (ISO week) for Weekly, `YYYY-MM` for Monthly, `YYYY-Qn` for Quarterly, and `YYYY` for Annually. `Completed` is the `YYYY-MM-DD` date the review was completed. `Completed By` is the email of the person who completed it. `Report` is the repository path of the review's report, or `None`.
```

## Rules

- A row is never deleted or reworded. A repeat review of the same period is a new row.
- A process is `Completed` for a period when a row names that process and period, and `Due` otherwise. An `On Demand` process is never due.
- The review skill that completes a management process appends the row as its last step.
- The record holds no client fact, credential, or contact detail.

## Vocabularies

None.

## Checks

- System header with `format: system/management-checklist` and `format_version: 2`.
- The only `#` section is `# Completions`, containing `None` or a table with the exact columns above.
- Every `#` is a unique positive integer. `Process` names a Management process in `process/management.md`. `Period` matches that process's cadence. `Completed` is `YYYY-MM-DD`. `Completed By` is an email address. `Report` is `None` or a path that exists.
