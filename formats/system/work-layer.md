# Format: system/work-layer (version 2)

## Purpose

The single definition of what lives in repository files and what lives in GitHub issues when GitHub is used as the application's work layer. GitHub Team is part of the default stack in `system/external-systems.md`. The record ships `Disabled` so the template syncs to no repository, and a full `setup-application` run sets it to `Enabled` and names the deployment's repository. When `Enabled`, `scripts/sync-github.py` keeps GitHub issues equal to the repository, one way, from the files to the issues, so the repository stays the source of truth. The record names the issue types, what an issue may and may not hold, and how work is assigned. It holds no client fact.

## Location

`system/work-layer.md`. One repository-wide record.

## Header

The system header defined in `formats/README.md` with `format: system/work-layer` and `format_version: 2`. No `client` key.

## Body

```markdown
# Mode
## Status
A Display Name from Work Layer Statuses.

## Repository
The GitHub repository that holds the issues, written `owner/name`, or `None` while `Disabled`.

# Division of Work
## In Repository Files
What stays in repository files: every governed record, and the full text of every open item, decision, and backlog row.

## In GitHub
What GitHub holds: one issue per work item, with its type, status, and a pointer to the file row.

# Issues
## Issue Types
| Type | Source | Title Format | Closes When |
| --- | --- | --- | --- |

## Content Rules
What an issue may and may not hold.

## Assignment
How a work item is routed to a person.

# Sync
## Direction
Which side is the source of truth and what the script writes.

## Trigger
When the sync runs.
```

`## Issue Types` holds exactly three rows, in this order. `Open Issue` comes from a `# Open` row of a client's `open-items.md`, with a title of `[<slug> #<id>] <Area>`, and closes when the row moves to `# Closed`. `In Flight Run` comes from a `# In Flight` row, with a title of `[<slug> #<id>] <Process>: <Stage>`, and closes when the row moves to `# Completed`. `Backlog Item` comes from an `# APP-NNNN` row of `system/application-backlog.md`, with a title of `[APP-NNNN] <Title>`, and closes when its status is `Done` or `Cancelled`.

## Rules

- The repository is the source of truth. The sync only creates, edits, closes, and reopens issues. It never deletes an issue and never writes to a repository file.
- An issue holds only: its title, the item's status or stage, its area or process, the item's file path and id, and a role label. It never holds a credential, an API key, a token, a payment card or bank number, an email address, a phone number, or any other personal contact detail. The sync skips and reports any item whose text it would otherwise copy and that contains one.
- Work is routed by a `role:<slug>` label naming the owning role, never by writing a person's email into an issue. People assign themselves in GitHub.
- A client's items are never placed in an issue that names another client.
- `## Status` is `Disabled` until the operator sets it to `Enabled` and names the repository. When `Disabled`, the sync does nothing.

## Vocabularies

Work Layer Statuses:

| Display Name | Meaning |
| --- | --- |
| Disabled | GitHub is not used as the work layer. The sync does nothing. |
| Enabled | The sync keeps GitHub issues equal to the repository. |

## Checks

- System header with `format: system/work-layer` and `format_version: 2`.
- The `#` sections are `# Mode`, `# Division of Work`, `# Issues`, and `# Sync` in order, each holding the `##` fields listed above in order, none empty.
- `## Status` is a Work Layer Status Display Name. `## Repository` is `None` or `owner/name`, and is `owner/name` when `Enabled`.
- `## Issue Types` is a table with the columns `Type`, `Source`, `Title Format`, and `Closes When` and exactly the three types above.
- `## Content Rules` states that an issue never holds a credential or a personal contact detail.
