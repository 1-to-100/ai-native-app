# Format: system/work-layer (version 6)

## Purpose

The single definition of what lives in repository files and what lives in GitHub when GitHub is used as the application's work layer. GitHub Team is part of the default stack in `system/external-systems.md`. The record ships `Disabled` so the template syncs to no repository, and a full `setup-application` run sets it to `Enabled`, names the deployment's repository, and names its `Client Issues` project. Client work needs it `Enabled`: client issues live only in GitHub.

Two directions apply. **Client issues** (missing facts, issues a client raises, asks of the client, and warning signs that a client may leave) are native GitHub issues: GitHub is their system of record, every one is added to the `Client Issues` project, and skills create, update, and close them only through `scripts/client-issues.py`. **Everything else** stays in repository files, which are the source of truth: `scripts/sync-github.py` mirrors the process runs where a person may act, and backlog rows, into issues one way, from the files to the issues. Version 6 mirrors a run only when its process has a `Manual` or `Agent Interactive` task, titles it by its current task, and labels it with that task's first Owner Role. The record names the issue types, the client-issue shape, what an issue may and may not hold, and how work is assigned. It holds no client fact.

## Location

`system/work-layer.md`. One repository-wide record.

## Header

The system header defined in `formats/README.md` with `format: system/work-layer` and `format_version: 6`. No `client` key.

## Body

```markdown
# Mode
## Status
A Display Name from Work Layer Statuses.

## Repository
The GitHub repository that holds the issues, written `owner/name`, or `None` while `Disabled`.

## Client Issues Project
The GitHub Project named `Client Issues` that every client issue is added to, written `owner/number` (the project owner and the project number), or `None` while `Disabled`.

# Division of Work
## In Repository Files
What stays in repository files: every governed record, process runs, decisions, and backlog rows.

## In GitHub
What GitHub holds: every client issue in full, one mirrored issue per process run of a process where a person may act, and one per backlog row.

# Issues
## Issue Types
| Type | Source | Title Format | Closes When |
| --- | --- | --- | --- |

## Client Issue Shape
The labels, body, closing comment, and `Client Issues` project fields of a client issue.

## Content Rules
What an issue may and may not hold.

## Assignment
How a work item is routed to a person.

# Sync
## Direction
Which side is the source of truth for each type and what each script writes.

## Trigger
When the sync runs.
```

`## Issue Types` holds exactly three rows, in this order. `Client Issue` is native to GitHub: it is created by `scripts/client-issues.py`, with a title of `[<slug>] <Kind>: <Area> - <summary>`, and closes when `client-issues.py close` posts its Resolution comment. `In Flight Run` comes from a `# In Flight` row of a client's `process-runs.md` whose process has at least one `Manual` or `Agent Interactive` task (the mirror rule), with a title of `[<slug> #<id>] <Process>: <Task>`, where `<Task>` is the row's `Task N: <Name>`, and closes when the row moves to `# Completed`. `Backlog Item` comes from an `# APP-NNNN` row of `system/application-backlog.md`, with a title of `[APP-NNNN] <Title>`, and closes when its status is `Done` or `Cancelled`.

`## Client Issue Shape` states:
- **Labels:** `client:<slug>`, `kind:<kind>` (the slug of a Client Issue Kinds Display Name), `area:<area>` (the slug of an Areas Display Name in `formats/clients/decision-log.md`), and `role:<slug>` (the owning role). A Display Name's slug is the name lowercased with each run of spaces or punctuation turned into one hyphen, so `Client Ask` is `kind:client-ask`, `Risk` is `kind:risk`, and `Contracted Products` is `area:contracted-products`.
- **Body:** `Issue:` and `Next Step:` lines, for a Client Ask `Due:` (`YYYY-MM-DD`) and `Default:` lines, and for a Risk one `Signal:` line holding a Risk Signals Display Name.
- **Closing:** one comment opening `Resolution:` that states what was decided, which document was written, and the decision-log row (`issue #<n>`), or opening `Resolution: No decision recorded:` with a reason, or `Resolution: Default applied:` for an ask whose due date passed.
- **Project fields:** `Client`, `Kind`, `Area`, `Due`, and `Default`, and `Status` from Client Issue Statuses.

## Rules

- Client issues are native to GitHub. `scripts/client-issues.py` is the only way a skill opens, updates, lists, reminds, or closes one, and it adds every client issue to the `Client Issues` project. No repository file holds a client issue's text.
- A Client Ask has a `Due` and a `Default`; a Gap, a Client Issue, or a Risk has neither. A Risk has exactly one `Signal` from Risk Signals; no other kind has one. `client-issues.py` refuses anything else.
- Risk: a warning sign that a client may leave (going quiet, a missed meeting, a remark about cost, a request for the contract or an export of their data, a change of people on their side) is opened as a `Risk` with its Signal, whether or not the client raised it, written in our own words. It never holds the text of a client's message, a contact detail, a credential, or an amount. It closes with its Resolution comment once the account owner has dealt with it, usually `Resolution: No decision recorded:` stating what was done. No Risk is opened automatically, and a Risk carries no score, rating, or threshold. A Risk is internal: it never appears in anything sent to a client.
- Materiality: every material issue a client raises, on any channel and to anyone, is opened as a `Client Issue` unless the operator declines that one issue. A minor fix is simply done. An ask of the client is opened as a `Client Ask` with its due date, default, and one reminder two business days before it is due. A decision or ask that exists only in a meeting transcript, an email, or Slack does not exist until it is opened here.
- A client issue may hold the issue, the next step, and the resolution in full. It never holds a credential, an API key, a token, a payment card or bank number, an email address, a phone number, any other personal contact detail, or the text of a client's message. Meeting notes and recordings are linked, never copied.
- Mirrored issues (`In Flight Run` and `Backlog Item`) hold only their title, the item's status or task, its area or process, the item's file path and id, and a role label. An `In Flight Run` body names the current task on a `Task:` line, and its one `role:<slug>` label is the current task's first Owner Role, whatever the task's Type; there is no `role:automation` label. The sync removes a stale `role:` label from an `In Flight Run` issue. The sync skips and reports any item whose text it would otherwise copy and that contains a credential or a personal contact detail.
- **Mirror rule.** A process run is mirrored only when its process has at least one `Manual` or `Agent Interactive` task. A run of a process with no person task gets no issue, a `# Completed` row never creates an issue, and an open mirrored issue whose process is no longer mirrored is closed with the comment "Its process needs no person, so its run is no longer mirrored. Closed by sync-github.py; never deleted." Existing issues take the current title format on the next normal sync.
- For mirrored issues the repository is the source of truth. The sync only creates, edits, closes, and reopens them. It never touches a client issue, never deletes an issue, and never writes to a repository file.
- Work is routed by a `role:<slug>` label naming the owning role, never by writing a person's email into an issue. People assign themselves in GitHub.
- Client isolation: a client's items are never placed in an issue that names another client, and a client issue names one client. The `Client Issues` project is a cross-client view in GitHub only. A skill working one client lists issues by `client:<slug>` and never reads, cites, compares, or copies another client's issues. The all-clients mode of `report-client-status` builds each client's line in its own pass, from only that client's folder and its own `client:<slug>` issues; it never ranks, scores, or compares clients, and its only cross-client figures are counts of existing records.
- A client issue is never deleted. A closed issue is history.
- `## Status` is `Disabled` until the operator sets it to `Enabled` and names the repository and the project. When `Disabled`, the sync does nothing, `client-issues.py` refuses to run, and client skills stop and point to `setup-application`.

## Vocabularies

Work Layer Statuses:

| Display Name | Meaning |
| --- | --- |
| Disabled | GitHub is not used as the work layer. The sync does nothing and no client issue can be opened. |
| Enabled | Client issues live in GitHub, and the sync keeps mirrored issues equal to the repository. |

Client Issue Kinds:

| Display Name | Label | Meaning |
| --- | --- | --- |
| Gap | `kind:gap` | A missing, conflicting, or unconfirmed fact about the client. |
| Client Issue | `kind:client-issue` | A material issue the client raised, tracked to an outcome. |
| Client Ask | `kind:client-ask` | Something we need from the client, with a due date, a default, and one reminder. |
| Risk | `kind:risk` | A warning sign that the client may leave, with one Signal, closed once the account owner has dealt with it. |

Risk Signals:

| Display Name | Meaning |
| --- | --- |
| Silence | The client has gone quiet: replies or usage have stopped. |
| Missed Meeting | The client missed or cancelled a meeting without rebooking. |
| Cost Remark | The client remarked on cost, price, or value. |
| Contract or Export Request | The client asked for a copy of the contract or an export of their data. |
| Staffing Change | A person who sponsored or used the service on the client's side left or changed role. |
| Other | Another warning sign, stated in the issue. |

Client Issue Statuses:

| Display Name | Meaning |
| --- | --- |
| Open | A Gap, Client Issue, or Risk being worked. |
| Waiting on Client | An open Client Ask. |
| Closed | The issue is closed with its Resolution comment. |

## Checks

- System header with `format: system/work-layer` and `format_version: 6`.
- The `#` sections are `# Mode`, `# Division of Work`, `# Issues`, and `# Sync` in order, each holding the `##` fields listed above in order, none empty.
- `## Status` is a Work Layer Status Display Name. `## Repository` is `None` or `owner/name`, and is `owner/name` when `Enabled`. `## Client Issues Project` is `None` or `owner/number`, and is `owner/number` when `Enabled`.
- `## Issue Types` is a table with the columns `Type`, `Source`, `Title Format`, and `Closes When` and exactly the three types above, in order.
- `## Content Rules` states that an issue never holds a credential or a personal contact detail.
