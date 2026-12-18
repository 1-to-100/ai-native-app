# Format: clients/process-runs (version 3)

## Purpose

The record of every run of a process from `process/` that this client is moving through or has finished: which process, which stage, who is responsible, and how it is going. It continues the run queues of the retired open-items contract. Client issues (missing facts, client issues, and client asks) are not kept here or anywhere else in the repository: they live in GitHub as defined by `system/work-layer.md`. Version 3 lets a run that a product purchase opens enter at the stage the product's `## Onboarding` names.

## Location

`clients/<slug>/process-runs.md`. One per client folder. The format identifier is `clients/process-runs`.

## Header

The client header defined in `formats/README.md` with `format: clients/process-runs`, `format_version: 3`, and `client` equal to the folder slug.

## Body

```markdown
# In Flight
| # | Opened | Process | Stage | Responsible | Updated | Status Notes |
| --- | --- | --- | --- | --- | --- | --- |

One row per process run currently in progress for this client, or the single line `None`. `#` is a positive integer, unique across both tables in this file, and never reused. `Opened` is the `YYYY-MM-DD` date the run entered its first stage: Stage 1, or the stage a product's `## Onboarding` names. `Process` is the exact `# <Process Name>` heading of a process in a lifecycle stage file under `process/`. `Stage` is the exact `Stage N: <Name>` heading of the stage the run is currently in. `Responsible` is the party responsible for that stage right now: the stage's owning role slug (the first role under its `#### Owner`) while nobody has taken it on, the email of the user from `system/users.md` who took it on, or `Automation` when the stage is Automation-owned. `Updated` is the `YYYY-MM-DD` date of the last change to the row. `Status Notes` is a short plain-language note on where the work stands.

# Completed
| # | Opened | Completed | Process | Outcome | Status Notes |
| --- | --- | --- | --- | --- | --- |

One row per finished process run, or the single line `None`. When a run reaches a terminal path, its row moves here from `# In Flight` with its original `#` and `Opened` date, `Completed` set to today's date, `Outcome` naming the terminal path reached, and `Status Notes` holding the final note.
```

## Rules

- IDs (`#`) are unique positive integers across `# In Flight` and `# Completed`, and are never reused.
- A row is never deleted. An in-flight row moves to `# Completed`.
- A run enters `# In Flight` when a process starts for this client, at `Stage 1` with `Responsible` set to that stage's owning role (or `Automation`). The one exception: when `update-contracted-products` records a signed order form that adds a catalog product not already in `# Contracted Products`, it opens one run per entry of that product's `## Onboarding` (`formats/system/product.md`), at `Stage 1` for an entry naming a process or at the stage an entry `<Process Name>: Stage N: <Stage Name>` names, with `Status Notes` naming the product and the order form file. It never opens a second run of a process already in `# In Flight`. Opening a run does not require a decision row. Each stage graduation advances `Stage` and resets `Responsible` to the next stage's owning role (or `Automation`). `find-next-steps` replaces the role slug with the email of the user who takes the stage on.
- `Responsible` is a role slug only when it is the current stage's owning role; it is an email only when that email is a record in `system/users.md`; it is `Automation` only when the current stage is Automation-owned.
- A run reaches `# Completed` only through a terminal path named in the process's `#### Branching and Terminal Paths`, and `Outcome` names that path. The one exception: when the client exits, `update-client-engagement` moves every `# In Flight` row here with `Outcome` set to `Client Exited`.
- A run completing does not require a decision row. A decision cites a client issue, never a run.
- A fact a run needs and cannot find is written `None`, and a client issue is opened in GitHub through `scripts/client-issues.py`; the run's `Status Notes` may name that issue as `issue #<n>`.
- `report-client-status` reads this file and writes nothing to it.

## Vocabularies

None. `Process`, `Stage`, and `Responsible` resolve to `process/` and `system/` records, not to a vocabulary.

## Checks

- Client header with `format: clients/process-runs`, `format_version: 3`, and `client` matching the folder name.
- `# In Flight` and `# Completed` sections are present in exact order, each containing either `None` or a Markdown table with the exact column headers above.
- Every `#` ID is a positive integer and unique across both tables.
- `Opened`, `Completed`, and `Updated` are valid `YYYY-MM-DD` dates.
- In `# In Flight`, `Process` matches a `# <Process Name>` heading in a lifecycle stage file under `process/`, `Stage` matches a `### Stage N: <Name>` heading of that process, and `Responsible` is that stage's owning role slug, an email that is a record heading in `system/users.md`, or `Automation` on an Automation-owned stage.
- In `# Completed`, `Process` matches a process heading under `process/`.
