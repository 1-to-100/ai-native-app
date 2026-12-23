---
title: Work Layer
format: system/work-layer
format_version: 6
created: 2026-12-02
created_by: springer@1to100.com
updated: 2026-12-23
updated_by: springer@1to100.com
---

# Mode
## Status
Disabled

## Repository
None

## Client Issues Project
None

# Division of Work
## In Repository Files
Every governed record, process runs, decisions, and backlog rows. For these the repository is the source of truth.

## In GitHub
Every client issue in full, native to GitHub and added to the `Client Issues` project, one mirrored issue per process run of a process where a person may act, and one per backlog row, each with its type, status or task, area or process, the file path and id of its row, and a role label.

# Issues
## Issue Types
| Type | Source | Title Format | Closes When |
| --- | --- | --- | --- |
| Client Issue | GitHub (system of record), through `scripts/client-issues.py` | `[<slug>] <Kind>: <Area> - <summary>` | `client-issues.py close` posts the Resolution comment. |
| In Flight Run | `clients/<slug>/process-runs.md` `# In Flight`, only for a process with at least one `Manual` or `Agent Interactive` task (the mirror rule) | `[<slug> #<id>] <Process>: <Task>` | The row moves to `# Completed`. |
| Backlog Item | `system/application-backlog.md` | `[APP-NNNN] <Title>` | The status is `Done` or `Cancelled`. |

## Client Issue Shape
- Labels: `client:<slug>`, `kind:<kind>` (`kind:gap`, `kind:client-issue`, `kind:client-ask`, or `kind:risk`), `area:<area>` (an Areas slug from `formats/clients/decision-log.md`), and `role:<slug>` for the owning role.
- Body: `Issue:` and `Next Step:` lines, plus `Due:` and `Default:` lines on a Client Ask, and one `Signal:` line (a Risk Signals Display Name) on a Risk.
- Closing: one comment opening `Resolution:`, `Resolution: No decision recorded:`, or `Resolution: Default applied:`.
- `Client Issues` project fields: Client, Kind, Area, Due, Default, and Status (`Open`, `Waiting on Client`, or `Closed`).

## Content Rules
A client issue may hold the issue, the next step, and the resolution in full. No issue ever holds a credential, an API key, a token, a payment card or bank number, an email address, a phone number, any other personal contact detail, or the text of a client's message; meeting notes are linked, never copied. A Risk never holds an amount. A mirrored issue holds only its title, the item's status or task, its area or process, the file path and id of its row, and a role label, and the sync skips and reports any item whose text contains a credential or contact detail.

## Assignment
Work is routed by a `role:<slug>` label naming the owning role: for a run, the current task's first Owner Role. No person's email is written into an issue. People assign themselves in GitHub.

# Sync
## Direction
Client issues are native to GitHub and are written only by `scripts/client-issues.py`. For process runs and backlog rows the repository is the source of truth: `scripts/sync-github.py` creates, edits, closes, and reopens their mirrored issues so GitHub equals the repository. Neither script deletes an issue, and the sync never touches a client issue or writes to a repository file.

## Trigger
Run `python3 scripts/sync-github.py` with your own `gh` login, or let the `sync-github` workflow run it after each push to the main branch and hourly. Run `python3 scripts/client-issues.py` from a client skill whenever a client issue is opened, updated, or closed.
