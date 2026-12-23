# Format: system/process (version 11)

## Purpose

Defines a lifecycle stage file: one file per customer lifecycle stage (for example marketing, sales, onboarding, account management, or delivery) holding one or more business processes. Each process is an ordered list of discrete, handoff-sized tasks, each with a Type, an Owner Role, a description, graduation criteria, branching or terminal outcomes, and the one skill (or, on a `Code` task, the script or workflow) that carries it out, an optional master Process Skill, plus the system of record where the process is modeled and the role that supervises it.

## Location

`process/<lifecycle-slug>.md`, with a row per process in `process/README.md`. The format identifier is `system/process`. Lifecycle stages are optional and named by the operator; the template ships only `management.md`, which holds Management processes.

## Header

No YAML front matter. The first line is `# Lifecycle Stage: <slug> (version N)`, where `<slug>` matches the filename without `.md` and `N` is a positive integer. That version is bumped whenever any process in the file changes, and it is independent of this format contract's version.

## Body

One `# <Process Name>` section per process in the lifecycle stage. A process name is Title Case prose, is unique across every file in `process/`, and is the text every other document uses to reference the process. Each process contains the twelve `##` sections below in exact order, optionally followed by `## Process Skill` and `## Reporting` (in that order, each optional except that `## Reporting` is required for a Management process):

```markdown
# <Process Name>
## Purpose
One paragraph stating what this process achieves for the business and why it exists.

## Scope
What this process covers from start to finish, and what it leaves to upstream or downstream processes.

## Target Scope
What the process is run against, written as a Display Name from Target Scopes.

## Supervisor Role
The single role slug (a `#` heading in `system/user-roles.md`, status `Active`) responsible for checking that this process is executed properly. The supervisor does not own the tasks; the task owners do.

## Cadence
When this process runs or what event triggers it.

## Default Cadence
How often the process is due by default, written as a Display Name from Default Cadences. `On Demand` means it is never scheduled.

## System of Record
### Mode
Where the state of work moving through this process is modeled, written as a Display Name from System of Record Modes (`Repository Markdown` or `External System`).

### Location
When Mode is `Repository Markdown`, the repository path(s) and governing format identifier(s) that hold the state; the in-flight row for each client run lives in `clients/<slug>/process-runs.md`. When Mode is `External System`, the name of the external tracking system, the full `https://` URL to the project or board, and how repository files link to external record IDs.

## Inputs
A bullet list of the documents, contracts, or signals required before Task 1 can begin.

## Tasks
One `### Task N: <Task Name>` section per discrete task in execution order (starting at `Task 1`). Every task must be small enough for a single session to execute and hand off via a durable artifact. A task starts when the one before it graduates; Task 1 starts as `## Cadence` and `## Inputs` say. Each task contains the six `####` subsections below in exact order, and a `Code` task adds `#### Code` seventh:

### Task 1: <Task Name>
#### Type
A Display Name from Task Types.

#### Owner Role
A bullet list of role slugs, one `- <role-slug>` per line, each an `Active` heading in `system/user-roles.md`. The first role owns the task and users who hold it are its default assignees; every later role is a backup the owning role coordinates outside the system. On a task an agent or code runs, the Owner Role is the role that triggers it and receives its failures.

#### Description
What happens during this task, what decisions are made, and what artifact or state change is produced. A task that runs only under a condition says so in a sentence "Runs only when <condition>; otherwise <what happens>."

#### Graduation Criteria
The exact proof, `scripts/check.py` validation, or explicit human approval required to complete this task and advance to the next task.

#### Branching and Terminal Paths
How work branches when it does not advance linearly to the next task. Name every branch or terminal state explicitly and state what happens on each path. Write `None (advances directly to next task)` only when no branch exists.

#### Skill
The one skill slug in `.agents/skills/` that carries out this task, in backticks, optionally followed by the skill's mode in backticks (`` `<skill>` `<mode>` ``), or `None` on a `Manual` or `Code` task. Every Agent Type names a skill; `Agent Scheduled` and `Agent Triggered` also name its mode. A skill that serves several tasks is named once per task.

#### Code
Only on a `Code` task: the one script or workflow that runs it, in backticks, as `scripts/<file>.py <subcommand>` or `.github/workflows/<file>.yml`. The path exists in the repository.

## Outputs
A bullet list of the durable repository documents or external system records that exist when the process completes.

## Rules
A bullet list of defaults, override rules, and `Never` constraints specific to this process.

## Related
A bullet list naming the formats, skills, scripts, other processes, and any known gap where a task is still `Manual`.

## Process Skill
Optional. The one master skill, in backticks, that tracks this process's runs across operators with the modes `open`, `resume`, and `status`, or the single line `None`. A Process Skill holds a `## Progress Record` naming where progress is kept and, per run, the current task, the last operator, the last action date, the next step, and the terminal path reached.

## Reporting
Required for a Management process, otherwise omitted. Two bullets: `- Recipient: <role-slug>`, the `Active` role that receives the result, and `- Record: <repository path>`, the governed record where each completion is logged, normally `system/management-checklist.md`.
```

## Rules

- A lifecycle stage file holds one or more processes. A process name is unique across all of `process/` and is referenced by its exact heading text in `system/user-roles.md` (`## Processes`), `system/question-journal.md` (`Process`), and `clients/<slug>/process-runs.md` (`Process`).
- Every task is governed by its process section and sized so a fresh-context agent can run it to its `Graduation Criteria` and stop. A task starts when the one before it graduates; Task 1 starts as `## Cadence` and `## Inputs` say. A skip or a mid-process entry point is written in an earlier task's `#### Branching and Terminal Paths`, in a "Runs only when <condition>; otherwise <what happens>." sentence in the Description, or in the `## Cadence`. Cite a task by its name in prose; `Task 1` and `### Task N: <Name>` are structural.
- **Owner Role.** The first role under `#### Owner Role` owns the task. Users who hold that role (anywhere in their `## Roles`) are the default assignees, and `find-next-steps` offers the task to them first; the order of a user's roles never decides who owns a task. Later roles are backups and are offered second. The owning role coordinates backups outside the system. Every task has an Owner Role, including an `Agent Review` or `Code` task, where it is the role that triggers the task and receives its failures.
- `## Supervisor Role` names the one role that checks the process is executed properly. It may also own tasks.
- **Types.** `#### Type` says how much human attention the task takes (Task Types below). `Manual` and `Agent Interactive` tasks are person tasks: a person does the work or takes its decisions. Anything that needs a person is `Agent Interactive`, never an unattended Type. A branch that hands work to a person sends the run to a `Manual` or `Agent Interactive` task of the same process. An `Agent Review` task runs in a fresh context, reviews the earlier agent task its Description names, and its Branching returns the run to an earlier task or hands it to a person task.
- **Unattended tasks.** `Agent On Demand`, `Agent Scheduled`, and `Agent Triggered` tasks are fully trusted: their skill never asks a question and never skips a client for lack of input; it completes the task and commits the result, or fails loudly. An `Agent Scheduled` task runs on the `schedule` entry, and an `Agent Triggered` task on the `trigger` entry, in its skill's front matter (`.agents/skills/AGENTS.md`) with the same mode, action `Run`, and owner equal to the task's first Owner Role; the repository records the entry and the agent environment runs it. Schedules and triggers live only there, never in `process/`. A scheduled or triggered run logs itself in `system/proactive-runs.md` in the same commit as its result; a failed run logs `Failed` and raises one Open Item for the task's first Owner Role (`formats/system/proactive-runs.md`). A Management process that needs a person is scheduled only as a `Remind` entry on its skill.
- **Run issues.** When the work layer is `Enabled`, a client's run of a process that has at least one `Manual` or `Agent Interactive` task is mirrored as one GitHub issue labelled with the current task's first Owner Role (`formats/system/work-layer.md`). A process with no person task is not mirrored.
- **Task view.** `python3 scripts/check.py --tasks` prints every task with its Type, Owner Role, Skill or Code, and any schedule or trigger entry.
- A process never copies the full field list of a format or the internal step list of a skill. It names the format or skill and states the business intent.
- When a process is modeled in `Repository Markdown`, every skill slug under `#### Skill` must exist in `.agents/skills/<skill-slug>/SKILL.md` and in `.agents/skills/README.md`.
- When a process is modeled in an `External System`, `### Location` under `## System of Record` must include an `https://` link.
- A **Management** process (Target Scope `Management`) checks on a set rhythm that the application as a whole is working, or reviews every client's records for the organization (such as the monthly Billing Review for finance), and forces exceptions to resolution. One that reads client folders reads each in its own pass, never compares clients, and records no client fact in `system/`. It lives only in `process/management.md`, which holds only Management processes, names a `## Reporting` recipient and record, and is completed by exactly one skill named across its tasks. `system/management-checklist.md` logs each completion and `scripts/management-checklist.py` computes which are due for the current period from `## Default Cadence`.
- A process may name one `## Process Skill`. Every Agent task names exactly one skill under `#### Skill`. A new skill is not created when an existing skill, or a new mode of one, covers the work.
- When any process in the file changes, bump `(version N)` in the file's title line and update `process/README.md` in the same commit.
- Fewer, well-defined roles are better. Before introducing a new role to own a task, check whether an existing role in `system/user-roles.md` already does that work.
- **Converting a stage-based process.** A process written before version 11 (`## Stages` with `### Stage N:` headings, including one still on `#### Implementing Skills`) converts straight to tasks: each stage becomes a task of the same name and order. An `Automation: On-Demand` owner becomes `Agent On Demand`, `Automation: Recurring (...)` becomes `Agent Scheduled` and `Automation: On Trigger (...)` becomes `Agent Triggered` (its schedule or trigger moves into the skill's front matter as a `Run` entry), and a review step becomes `Agent Review`. A `Manual (Gap)` or `External (...)` stage becomes `Manual` unless a skill walks the person through it, in which case it is `Agent Interactive`. An unattended skill that asks a question or needs review becomes `Agent Interactive`, and every other stage becomes `Agent Interactive`. An old Automation stage takes the process's Supervisor Role as its Owner Role. `#### Entry Criteria` is dropped, and every real condition in it moves to the Cadence, a "Runs only when" sentence in the Description, or an earlier task's Branching, so no condition is lost. The retired structure is a `## Stages` section, a `### Stage N:` heading, `#### Entry Criteria`, `#### Owner`, `#### Stage Skill`, `#### Implementing Skills`, an `Automation:` owner line, and a `Manual (Gap)` or `External (...)` skill value; `scripts/check.py` reports each as an error.

## Vocabularies

Target Scopes:

| Display Name | Meaning |
| --- | --- |
| Client | Run once per client, tracked in that client's `process-runs.md`. |
| Prospect | Run against a prospective client before onboarding. |
| Management | Run on a set rhythm against the application as a whole, or across every client's records one client at a time, to check the work is on track. |
| Application | Run to change or maintain the application's own mechanisms. |

Default Cadences:

| Display Name | Period |
| --- | --- |
| On Demand | Never scheduled. |
| Daily | Each calendar day. |
| Weekly | Each ISO week. |
| Monthly | Each calendar month. |
| Quarterly | Each calendar quarter. |
| Annually | Each calendar year. |

System of Record Modes:

| Display Name | Description |
| --- | --- |
| Repository Markdown | State and artifacts are stored natively as structured Markdown files in this Git repository. |
| External System | State is tracked in an external system of record linked from `## System of Record` -> `### Location`. |

Task Types:

| Display Name | Human Attention | Skill | Code |
| --- | --- | --- | --- |
| Manual | A person does the work. | `None` | Absent |
| Agent Interactive | An agent does the work; a person takes the decisions. | Required | Absent |
| Agent On Demand | A person only triggers it; the skill asks nothing. | Required | Absent |
| Agent Scheduled | None; it runs on its skill's `schedule` entry. | Required, with mode | Absent |
| Agent Triggered | None; it runs on its skill's `trigger` entry. | Required, with mode | Absent |
| Agent Review | None; a fresh-context agent reviews the earlier agent task its Description names. | Required | Absent |
| Code | A person or a workflow only triggers it. | `None` | Required |

## Checks

- First line matches `# Lifecycle Stage: <slug> (version N)` where `<slug>` equals the filename stem.
- The body holds at least one `# <Process Name>` section, and every process name is unique across all files in `process/`.
- Every process holds all twelve `##` sections (`## Purpose`, `## Scope`, `## Target Scope`, `## Supervisor Role`, `## Cadence`, `## Default Cadence`, `## System of Record`, `## Inputs`, `## Tasks`, `## Outputs`, `## Rules`, `## Related`) in exact order, optionally followed by `## Process Skill` and `## Reporting`. `## Target Scope` and `## Default Cadence` are Display Names from their vocabularies.
- A Management process is in `process/management.md` and nothing else is. It has `## Reporting` with an `Active` recipient role and an existing record path, and its tasks name exactly one skill between them.
- `## Supervisor Role` is one role slug that resolves to an `Active` record in `system/user-roles.md`.
- `## System of Record` contains `### Mode` and `### Location`, and `### Mode` is `Repository Markdown` or `External System`. If `External System`, `### Location` contains an `https://` URL.
- `## Tasks` contains at least one `### Task N: <Name>` section, numbered sequentially from `Task 1`, and every task contains `#### Type`, `#### Owner Role`, `#### Description`, `#### Graduation Criteria`, `#### Branching and Terminal Paths`, and `#### Skill` in exact order, none empty, then `#### Code` exactly when the Type is `Code`.
- Every piece of retired structure the conversion rule names is an error.
- `#### Type` is a Task Type Display Name. `#### Owner Role` is a bullet list of unique role slugs that each resolve to an `Active` record in `system/user-roles.md`.
- `#### Skill` is `None` on a `Manual` or `Code` task, and on every Agent Type names exactly one skill that resolves to an existing `.agents/skills/<slug>/SKILL.md`, optionally followed by one mode. `Agent Scheduled` and `Agent Triggered` name a mode. A named mode that does not appear in backticks in that skill's `SKILL.md` is a warning.
- `#### Code` names an existing `scripts/<file>.py` (with an optional subcommand) or `.github/workflows/<file>.yml`.
- An `Agent Scheduled` task has a `schedule` entry, and an `Agent Triggered` task a `trigger` entry, in its skill's front matter with the same mode, action `Run`, and owner equal to its first Owner Role. The entry checks themselves are listed in `.agents/skills/AGENTS.md`.
- `## Process Skill`, when present, is `None` or one skill whose `SKILL.md` has `## Modes` naming `open`, `resume`, and `status`, and `## Progress Record`.
- A task role missing from the `roles` of the skill the task names is a warning, for each role under the task's `#### Owner Role`.
