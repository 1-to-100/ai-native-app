---
title: Work Layer
format: system/work-layer
format_version: 2
created: 2026-12-02
created_by: springer@1to100.com
updated: 2026-12-07
updated_by: springer@1to100.com
---

# Mode
## Status
Disabled

## Repository
None

# Division of Work
## In Repository Files
Every governed record, and the full text of every open item, decision, and backlog row. The repository is the source of truth.

## In GitHub
One issue per work item, with its type, status or stage, area or process, the file path and id of its row, and a role label.

# Issues
## Issue Types
| Type | Source | Title Format | Closes When |
| --- | --- | --- | --- |
| Open Issue | `clients/<slug>/open-items.md` `# Open` | `[<slug> #<id>] <Area>` | The row moves to `# Closed`. |
| In Flight Run | `clients/<slug>/open-items.md` `# In Flight` | `[<slug> #<id>] <Process>: <Stage>` | The row moves to `# Completed`. |
| Backlog Item | `system/application-backlog.md` | `[APP-NNNN] <Title>` | The status is `Done` or `Cancelled`. |

## Content Rules
An issue holds only its title, the item's status or stage, its area or process, the file path and id of its row, and a role label. It never holds a credential, an API key, a token, a payment card or bank number, an email address, a phone number, or any other personal contact detail. The sync skips and reports any item whose text contains one.

## Assignment
Work is routed by a `role:<slug>` label naming the owning role. No person's email is written into an issue. People assign themselves in GitHub.

# Sync
## Direction
The repository is the source of truth. The sync creates, edits, closes, and reopens issues so GitHub equals the repository. It never deletes an issue and never writes to a repository file.

## Trigger
Run `python3 scripts/sync-github.py` with your own `gh` login, or let the `sync-github` workflow run it after each push to the main branch and hourly.
