# Processes — inventory

Domain workflows for this repository, grouped into customer lifecycle stage files. The skills that ship with the template carry their own start conditions, graduation criteria, and branches, and they do not have process documents here. The rules for this directory live in `process/AGENTS.md`.

## Lifecycle stage files

A lifecycle stage is one phase of the customer lifecycle. Each one the operator defines gets a file at the root of this directory, `process/<lifecycle-slug>.md`, governed by `formats/system/process.md`. Lifecycle stages are optional and named however the operator decides; typical names are `marketing.md`, `sales.md`, `onboarding.md`, `account-management.md`, and `delivery.md`. The template ships only `management.md`, which holds the Management processes that check, on a set rhythm, the application as a whole and every client's records.

Each lifecycle stage file holds one or more `# <Process Name>` sections. A process is a core activity of that lifecycle stage, and its name is unique across every file in this directory: that exact heading text is how roles, the question journal, and each client's `process-runs.md` refer to it.

## The processes

| Lifecycle Stage | Process | Supervisor Role | Cadence | System of Record |
| --- | --- | --- | --- | --- |
| [`management.md`](management.md) | Application Health Review | system-administrator | Monthly | Repository Markdown |
| [`management.md`](management.md) | Billing Review | customer-success-manager | Monthly | Repository Markdown |

Each Management process logs every completion as a row in `system/management-checklist.md`. Neither keeps its report in the repository, so the row's `Report` is `None`: the Application Health Review report stays in `tmp/` once the operator confirms the review, and the Billing Review report lives in Gmail and a private Claude artifact.

## Where a process sits

```text
AGENTS.md        the Global Context and universal boundaries (highest authority)
process/         lifecycle stage files holding the business processes (each task's Type and Owner Role, when, graduation criteria, branches)
formats/         what each document holds                    (the format wins on document structure)
system/          application-wide shared records             (users and their assigned clients, roles, integrations, backlog, journal)
.agents/skills/  how an agent executes the work              (shipped skills include their own task rules; schedules and triggers live in skill front matter)
scripts/         what is enforced mechanically               (the lint)
```

A process names the skill that executes each task and the format each written outcome lands in. A task without a skill is `Manual` (a person does the work) with `#### Skill` `None`, or `Code` (a script or workflow named under `#### Code`), so the gap is explicit.

## Shape of a process

Every process section conforms to [`formats/system/process.md`](../formats/system/process.md) and carries these twelve `##` sections in exact order:

1. `## Purpose`
2. `## Scope`
3. `## Target Scope`
4. `## Supervisor Role`
5. `## Cadence`
6. `## Default Cadence`
7. `## System of Record` (`### Mode`, `### Location`)
8. `## Inputs`
9. `## Tasks` (`### Task N: <Name>` with `#### Type`, `#### Owner Role`, `#### Description`, `#### Graduation Criteria`, `#### Branching and Terminal Paths`, `#### Skill`, and `#### Code` only on a `Code` task)
10. `## Outputs`
11. `## Rules`
12. `## Related`, and optionally `## Process Skill` and `## Reporting`

## Ownership

A process is an ordered list of tasks, and every task is typed and owned by a role. A task starts when the one before it graduates; Task 1 starts as `## Cadence` and `## Inputs` say.

- **Owner Role.** `#### Owner Role` lists one or more role slugs from `system/user-roles.md`. The first role owns the task: users who hold it (anywhere in their `## Roles` in `system/users.md`) are the default assignees, and `find-next-steps` offers the task to them first; the order of a user's roles never decides who owns a task. Every later role is a backup, offered second. The owning role coordinates its backups outside the system. A task an agent or code runs also has an Owner Role: the role that triggers it and receives its failures. No work is owned by an Automation.
- **Type.** `#### Type` is one of the Task Types in `formats/system/process.md`: `Manual` (a person does the work), `Agent Interactive` (an agent does it and a person takes the decisions), `Agent On Demand` (a person only triggers it), `Agent Scheduled` and `Agent Triggered` (unattended, on a schedule or an event), `Agent Review` (a fresh-context agent reviews an earlier agent task), and `Code` (a script or workflow). Unattended tasks are fully trusted: their skill never asks a question and never skips a client for lack of input; it completes and commits, or fails loudly to the task owner. Their schedules and triggers live in the skill's front matter (`.agents/skills/AGENTS.md`), never in `process/`.
- **Supervisor Role.** Every process names one role responsible for checking that the process is executed properly. The supervisor checks; the task owners do the work.

Each client's run of a process is tracked as an `# In Flight` row in `clients/<slug>/process-runs.md`, holding the current task and the responsible party. Client issues are not process runs: they live in GitHub (`system/work-layer.md`). `find-next-steps` matches those rows to a user's role, and `report-client-status` reports them for one client.

## Roles

Task owners, backups, and supervisors are the operational roles in `system/user-roles.md`, referenced by slug. Fewer, well-defined roles are better: a role is a group of people who do the same work, not a job title, and the application does not need a role for every title. Before a process introduces a new role, check whether an existing one already does that work. Prose inside a task may still speak of the client, a reviewer, or the agent; those are not roles in the system.
