# Format: clients/process-runs (version 4)

## Purpose

The record of every run of a process from `process/` that this client is moving through or has finished: which process, which task, who is responsible, and how it is going. It continues the run queues of the retired open-items contract. Client issues (missing facts, client issues, and client asks) are not kept here or anywhere else in the repository: they live in GitHub as defined by `system/work-layer.md`. Version 4 tracks the run's current task (`formats/system/process.md` version 11) and writes `Agent` as the responsible party of a task no person works on.

## Location

`clients/<slug>/process-runs.md`. One per client folder. The format identifier is `clients/process-runs`.

## Header

The client header defined in `formats/README.md` with `format: clients/process-runs`, `format_version: 4`, and `client` equal to the folder slug.

## Body

```markdown
# In Flight
| # | Opened | Process | Task | Responsible | Updated | Status Notes |
| --- | --- | --- | --- | --- | --- | --- |

One row per process run currently in progress for this client, or the single line `None`. `#` is a positive integer, unique across both tables in this file, and never reused. `Opened` is the `YYYY-MM-DD` date the run entered its first task: Task 1, or the task a product's `## Onboarding` names. `Process` is the exact `# <Process Name>` heading of a process in a lifecycle stage file under `process/`. `Task` is the exact `Task N: <Name>` heading of the task the run is currently in. `Responsible` is the party responsible for that task right now: on a `Manual` or `Agent Interactive` task, the task's first Owner Role slug while nobody has taken it on, then the email of the user from `system/users.md` who took it on; on every other Type (`Code` included), the literal `Agent`. `Updated` is the `YYYY-MM-DD` date of the last change to the row. `Status Notes` is a short plain-language note on where the work stands.

# Completed
| # | Opened | Completed | Process | Outcome | Status Notes |
| --- | --- | --- | --- | --- | --- |

One row per finished process run, or the single line `None`. When a run reaches a terminal path, its row moves here from `# In Flight` with its original `#` and `Opened` date, `Completed` set to today's date, `Outcome` naming the terminal path reached, and `Status Notes` holding the final note.
```

## Rules

- IDs (`#`) are unique positive integers across `# In Flight` and `# Completed`, and are never reused.
- A row is never deleted. An in-flight row moves to `# Completed`.
- A run enters `# In Flight` when a process starts for this client, at Task 1 with `Responsible` set as the `Responsible` rule below says for that task. The one exception: when `update-contracted-products` records a signed order form that adds a catalog product not already in `# Contracted Products`, it opens one run per entry of that product's `## Onboarding` (`formats/system/product.md`), at Task 1 for an entry naming a process or at the task an entry `<Process Name>: Task N: <Task Name>` names, with `Status Notes` naming the product and the order form file. It never opens a second run of a process already in `# In Flight`. Opening a run does not require a decision row. Each task graduation advances `Task` and resets `Responsible` to the next task's first Owner Role, or to `Agent` when the next task is not a person task. `find-next-steps` replaces the role slug with the email of the user who takes the task on; a task no person works on keeps `Agent`.
- `Responsible` is a role slug only when it is the first Owner Role of the current task and that task is `Manual` or `Agent Interactive`; it is an email only on such a task and only when that email is a record in `system/users.md`; it is `Agent` exactly when the current task is of any other Type. Never an email on a task no person works on.
- A run reaches `# Completed` only through a terminal path named in the process's `#### Branching and Terminal Paths`, and `Outcome` names that path. The one exception: when the client exits, `update-client-engagement` moves every `# In Flight` row here with `Outcome` set to `Client Exited`.
- A run completing does not require a decision row. A decision cites a client issue, never a run.
- A fact a run needs and cannot find is written `None`, and a client issue is opened in GitHub through `scripts/client-issues.py`; the run's `Status Notes` may name that issue as `issue #<n>`.
- `report-client-status` reads this file and writes nothing to it.

## Vocabularies

None. `Process`, `Task`, and `Responsible` resolve to `process/` and `system/` records, not to a vocabulary.

## Checks

- Client header with `format: clients/process-runs`, `format_version: 4`, and `client` matching the folder name.
- `# In Flight` and `# Completed` sections are present in exact order, each containing either `None` or a Markdown table with the exact column headers above.
- Every `#` ID is a positive integer and unique across both tables.
- `Opened`, `Completed`, and `Updated` are valid `YYYY-MM-DD` dates.
- In `# In Flight`, `Process` matches a `# <Process Name>` heading in a lifecycle stage file under `process/`, `Task` matches a `### Task N: <Name>` heading of that process, and `Responsible` is, on a `Manual` or `Agent Interactive` task, that task's first Owner Role slug or an email that is a record heading in `system/users.md`, and on any other task exactly `Agent`.
- In `# Completed`, `Process` matches a process heading under `process/`.
