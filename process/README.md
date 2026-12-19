# Processes — inventory

Domain workflows for this repository, grouped into customer lifecycle stage files. The skills that ship with the template carry their own entry criteria, graduation criteria, and branches, and they do not have process documents here. The rules for this directory live in `process/AGENTS.md`.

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
process/         lifecycle stage files holding the business processes (who owns each stage, when, entry/graduation criteria, branches)
formats/         what each document holds                    (the format wins on document structure)
system/          application-wide shared records             (users and their assigned clients, roles, integrations, backlog, journal)
.agents/skills/  how an agent executes the work              (shipped skills include their own stage rules)
scripts/         what is enforced mechanically               (the lint)
```

A process names the skill that executes each stage and the format each written outcome lands in. A stage without a skill is marked `Manual (Gap)` under `#### Stage Skill` so the gap is explicit.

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
9. `## Stages` (`### Stage N: <Name>` with `#### Entry Criteria`, `#### Owner`, `#### Description`, `#### Graduation Criteria`, `#### Branching and Terminal Paths`, and `#### Stage Skill`)
10. `## Outputs`
11. `## Rules`
12. `## Related`, and optionally `## Process Skill` and `## Reporting`

## Ownership

A process is a series of stages, and every stage is owned.

- **Role-owned stages.** `#### Owner` lists one or more role slugs from `system/user-roles.md`. The first role owns the stage: users who hold it (anywhere in their `## Roles` in `system/users.md`) are the default assignees, and `find-next-steps` offers the stage to them first; the order of a user's roles never decides who owns a stage. Every later role is a backup, offered second. The owning role coordinates its backups outside the system.
- **Automation-owned stages.** `#### Owner` is `Automation: On-Demand`, `Automation: Recurring (<schedule>)`, or `Automation: On Trigger (<trigger>)`. An Automation is a standardized, agent-executable approach to the stage. It needs no human interaction and the agent runs it independently: on request for On-Demand, or on the written schedule for Recurring, which the agent environment runs as a scheduled task that each user whose role supervises the process creates through `setup-my-account`. A scheduled run never asks a question: where its skill would ask, it skips that client and says why in its proposed change. An Automation stage always names a stage skill.
- **Supervisor Role.** Every process names one role responsible for checking that the process is executed properly. The supervisor checks; the stage owners do the work.

Each client's run of a process is tracked as an `# In Flight` row in `clients/<slug>/process-runs.md`, holding the current stage and the responsible party. Client issues are not process runs: they live in GitHub (`system/work-layer.md`). `find-next-steps` matches those rows to a user's role, and `report-client-status` reports them for one client.

## Roles

Stage owners, backups, and supervisors are the operational roles in `system/user-roles.md`, referenced by slug. Fewer, well-defined roles are better: a role is a group of people who do the same work, not a job title, and the application does not need a role for every title. Before a process introduces a new role, check whether an existing one already does that work. Prose inside a stage may still speak of the client, a reviewer, or the agent; those are not roles in the system.
