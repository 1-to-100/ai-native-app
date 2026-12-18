# Format: system/process (version 10)

## Purpose

Defines a lifecycle stage file: one file per customer lifecycle stage (for example marketing, sales, onboarding, account management, or delivery) holding one or more business processes. Each process is a sequence of discrete, handoff-sized stages with explicit entry criteria, an owner, a description, graduation criteria, branching or terminal outcomes, and the one skill that implements each stage, an optional master Process Skill, plus the system of record where the process is modeled and the role that supervises it.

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
The single role slug (a `#` heading in `system/user-roles.md`, status `Active`) responsible for checking that this process is executed properly. The supervisor does not own the stages; the stage owners do.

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
A bullet list of the documents, contracts, or signals required before Stage 1 can begin.

## Stages
One `### Stage N: <Stage Name>` section per discrete stage in execution order (starting at `Stage 1`). Every stage must be small enough for a single session to execute and hand off via a durable artifact. Each stage contains the six `####` subsections below in exact order. The sixth, `#### Stage Skill`, replaces the deprecated `#### Implementing Skills`, which `scripts/check.py` still accepts with a warning:

### Stage 1: <Stage Name>
#### Entry Criteria
What must be true, and which artifacts or approvals must exist, before work may enter this stage.

#### Owner
Who owns this stage. Either a bullet list of role slugs, one `- <role-slug>` per line, each an `Active` heading in `system/user-roles.md`, where the first role owns the stage and users of that role are its default assignees, and every later role is a backup the owning role coordinates outside the system; or the single line `Automation: On-Demand`, `Automation: Recurring (<schedule>)`, or `Automation: On Trigger (<trigger>)`, where the stage is executed by an agent with no human interaction, on request, on the written schedule, or when the written trigger occurs.

#### Description
What happens during this stage, what decisions are made, and what artifact or state change is produced.

#### Graduation Criteria
The exact proof, `scripts/check.py` validation, or explicit human approval required to complete this stage and advance to the next stage.

#### Branching and Terminal Paths
How work branches when it does not advance linearly to the next stage. Name every branch or terminal state explicitly and state what happens on each path. Write `None (advances directly to next stage)` only when no branch exists.

#### Stage Skill
When System of Record Mode is `Repository Markdown`, the one skill slug in `.agents/skills/` that executes this stage, in backticks, or `Manual (Gap)` when a human currently performs the stage by hand. When Mode is `External System`, either the one skill slug that operates the stage or `External (<System Name>)`. An Automation-owned stage always names a skill. A skill that serves several stages is named once per stage.

## Outputs
A bullet list of the durable repository documents or external system records that exist when the process completes.

## Rules
A bullet list of defaults, override rules, and `Never` constraints specific to this process.

## Related
A bullet list naming the formats, skills, scripts, other processes, and any known gap where a stage is still manual.

## Process Skill
Optional. The one master skill, in backticks, that tracks this process's runs across operators with the modes `open`, `resume`, and `status`, or the single line `None`. A Process Skill holds a `## Progress Record` naming where progress is kept and, per run, the current stage, the last operator, the last action date, the next step, and the terminal path reached.

## Reporting
Required for a Management process, otherwise omitted. Two bullets: `- Recipient: <role-slug>`, the `Active` role that receives the result, and `- Record: <repository path>`, the governed record where each completion is logged, normally `system/management-checklist.md`.
```

## Rules

- A lifecycle stage file holds one or more processes. A process name is unique across all of `process/` and is referenced by its exact heading text in `system/user-roles.md` (`## Processes`), `system/question-journal.md` (`Process`), and `clients/<slug>/process-runs.md` (`Process`).
- Every stage is governed by its process section and sized so a fresh-context agent can run it from its `Entry Criteria` to its `Graduation Criteria` and stop.
- The first role under `#### Owner` owns the stage. Users who hold that role (anywhere in their `## Roles`) are the default assignees, and `find-next-steps` offers the stage to them first; the order of a user's roles never decides who owns a stage. Later roles are backups and are offered second. The owning role coordinates backups outside the system.
- `## Supervisor Role` names the one role that checks the process is executed properly. It may also own stages.
- An Automation stage is executed by an agent independently. `On-Demand` runs when a person or a preceding stage calls for it. `Recurring` runs on the schedule written in the parentheses, carried by the agent environment's scheduled task; the repository records the schedule and does not run it. `On Trigger` runs when the event written in the parentheses occurs, such as a new transcript, a new file in a client folder, or a date in a plan, carried by the agent environment; the repository records the trigger and does not run it. A Recurring or On Trigger run proposes its result for a person to review and logs itself in `system/proactive-runs.md`; it never edits a governed record unreviewed. A Recurring or On Trigger run never asks a question: where its skill would ask, it skips that client and says why in its proposed change (the pull request description, naming the client by slug only), never in `system/`. A run that skipped every client logs `Skipped` in `system/proactive-runs.md`, in a proposed change of its own whose description gives the reasons. A Management process that needs the operator is scheduled only as a reminder to run its Process Skill. An Automation stage cannot be `Manual (Gap)`.
- A process never copies the full field list of a format or the internal step list of a skill. It names the format or skill and states the business intent.
- When a process is modeled in `Repository Markdown`, every skill slug under `#### Stage Skill` (unless marked `Manual (Gap)`) must exist in `.agents/skills/<skill-slug>/SKILL.md` and in `.agents/skills/README.md`.
- When a process is modeled in an `External System`, `### Location` under `## System of Record` must include an `https://` link.
- A **Management** process (Target Scope `Management`) checks on a set rhythm that the application as a whole is working, or reviews every client's records for the organization (such as the monthly Billing Review for finance), and forces exceptions to resolution. One that reads client folders reads each in its own pass, never compares clients, and records no client fact in `system/`. It lives only in `process/management.md`, which holds only Management processes, names a `## Reporting` recipient and record, and is completed by exactly one skill named across its stages. `system/management-checklist.md` logs each completion and `scripts/management-checklist.py` computes which are due for the current period from `## Default Cadence`.
- A process may name one `## Process Skill`. Every stage names exactly one `#### Stage Skill`. A new skill is not created when an existing skill, or a new mode of one, covers the work.
- When any process in the file changes, bump `(version N)` in the file's title line and update `process/README.md` in the same commit.
- Fewer, well-defined roles are better. Before introducing a new role to own a stage, check whether an existing role in `system/user-roles.md` already does that work.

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

Automation Modes:

| Display Name | Written as | Description |
| --- | --- | --- |
| On-Demand | `Automation: On-Demand` | The agent executes the stage when a person or a preceding stage calls for it. |
| Recurring | `Automation: Recurring (<schedule>)` | The agent executes the stage on the schedule in the parentheses, run as a scheduled task in the agent environment. |
| On Trigger | `Automation: On Trigger (<trigger>)` | The agent executes the stage when the trigger in the parentheses occurs, run by the agent environment. |

## Checks

- First line matches `# Lifecycle Stage: <slug> (version N)` where `<slug>` equals the filename stem.
- The body holds at least one `# <Process Name>` section, and every process name is unique across all files in `process/`.
- Every process holds all twelve `##` sections (`## Purpose`, `## Scope`, `## Target Scope`, `## Supervisor Role`, `## Cadence`, `## Default Cadence`, `## System of Record`, `## Inputs`, `## Stages`, `## Outputs`, `## Rules`, `## Related`) in exact order, optionally followed by `## Process Skill` and `## Reporting`. `## Target Scope` and `## Default Cadence` are Display Names from their vocabularies.
- A Management process is in `process/management.md` and nothing else is. It has `## Reporting` with an `Active` recipient role and an existing record path, and its stages name exactly one skill between them.
- `## Supervisor Role` is one role slug that resolves to an `Active` record in `system/user-roles.md`.
- `## System of Record` contains `### Mode` and `### Location`, and `### Mode` is `Repository Markdown` or `External System`. If `External System`, `### Location` contains an `https://` URL.
- `## Stages` contains at least one `### Stage N: <Name>` section, numbered sequentially from `Stage 1`, and every stage contains `#### Entry Criteria`, `#### Owner`, `#### Description`, `#### Graduation Criteria`, `#### Branching and Terminal Paths`, and `#### Stage Skill` in exact order, none empty. A stage that still has `#### Implementing Skills` in the sixth place is accepted with a warning.
- `#### Owner` is a bullet list of unique role slugs that each resolve to an `Active` record in `system/user-roles.md`, or exactly `Automation: On-Demand`, `Automation: Recurring (<schedule>)` with a non-empty schedule, or `Automation: On Trigger (<trigger>)` with a non-empty trigger.
- An Automation-owned stage's `#### Stage Skill` is not `Manual (Gap)`.
- `#### Stage Skill` names exactly one skill, or `Manual (Gap)`, or `External (<System Name>)`, and the skill resolves to an existing `.agents/skills/<slug>/SKILL.md`.
- `## Process Skill`, when present, is `None` or one skill whose `SKILL.md` has `## Modes` naming `open`, `resume`, and `status`, and `## Progress Record`.
- A skill that implements a stage lists at least one of that stage's owning roles in its `roles`; otherwise `scripts/check.py` warns.
