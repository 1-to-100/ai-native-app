# Format: system/proactive-runs (version 2)

## Purpose

The log of unattended scheduled and triggered runs and their outcome: skills that ran an `Agent Scheduled` or `Agent Triggered` task with nobody typing them. A task is bound to its schedule or trigger by a `Run` entry in its skill's front matter (`.agents/skills/AGENTS.md`); this record logs each run, in the same commit as its result. It holds no client facts, credentials, or contact details. Version 2 names the task a run carried out and logs a run as `Completed` or `Failed`; unattended tasks are fully trusted, so no run waits for review and no eligibility is computed.

## Location

`system/proactive-runs.md`. One repository-wide registry. Schedules and triggers live in skill front matter, not here, and the agent environment's scheduler or trigger carries them.

## Header

The system header defined in `formats/README.md` with `format: system/proactive-runs` and `format_version: 2`. No `client` key.

## Body

```markdown
# Runs
| # | Date | Process | Task | Skill | Trigger | Outcome | Proposal |
| --- | --- | --- | --- | --- | --- | --- | --- |

One row per run, or the single line `None`. `#` is a positive integer, unique and never reused. `Date` is the `YYYY-MM-DD` date the run started. `Process` is the exact `# <Process Name>` heading, and `Task` the exact `Task N: <Name>` heading, of an `Agent Scheduled` or `Agent Triggered` task in `process/`. `Skill` is the skill the task names. `Trigger` is the schedule or event that started the run, in plain words, and holds no personal detail. `Outcome` is a Display Name from Run Outcomes. `Proposal` is, on a `Completed` run, the hash of the commit the run started from (7 to 40 lowercase hexadecimal characters), and `None` on a `Failed` run.
```

## Rules

- A run is fully trusted: it never asks a question and never skips a client for lack of input. It completes the task and commits its result and its row here in the same commit, with `Outcome` `Completed`.
- A run that lacks access to a system it needs, or whose verification fails, fails loudly: it stops, exits with a non-zero status so the agent environment reports the failure to a person, never continues with a partial result, logs a row with `Outcome` `Failed` and `Proposal` `None` when it can still reach the repository, and raises one Open Item for the task's first Owner Role. For a client-scoped run the Open Item is one `Gap` client issue opened through `scripts/client-issues.py`, Area `Process`, labelled `role:<first Owner Role>`, with the summary `Agent run failed: <Process> — <Task N: Name>`; if an open `Gap` issue already names that task, the run adds an update line to it instead. For a run that is not client-scoped the Open Item is the `Failed` row plus the agent environment's failure notice to the owner whose scheduled task it is, and the Application Health Review lists every `Failed` run since its last review as an exception.
- A row is never edited or deleted. Rows logged before version 2 keep, in the `Task` column, the stage heading they were logged with (it starts with `Stage `) and their outcome; they are frozen history.
- The record never holds a credential, token, or personal contact detail, and no schedule or trigger entry does either.

## Vocabularies

Run Outcomes:

| Display Name | Meaning |
| --- | --- |
| Completed | The run finished and committed its result and this row in the same commit. |
| Failed | The run stopped because it lacked access or verification failed. |
| Proposed | Retired: valid only on rows logged before version 2. The run left a proposed change awaiting review. |
| Accepted | Retired: valid only on rows logged before version 2. A person accepted the proposed change with no correction. |
| Corrected | Retired: valid only on rows logged before version 2. A person accepted the proposed change after correcting it. |
| Rejected | Retired: valid only on rows logged before version 2. A person rejected the proposed change. |
| Skipped | Retired: valid only on rows logged before version 2. The trigger occurred and the run was deliberately not made. |

## Checks

- System header with `format: system/proactive-runs` and `format_version: 2`.
- The only `#` section is `# Runs`, containing `None` or a table with the exact columns above.
- Every `#` is a unique positive integer. `Date` is `YYYY-MM-DD`. No cell holds a credential or an email address.
- A row whose `Task` cell starts with `Stage ` is frozen history and is checked only for the above.
- Every other row names, by `Process` and `Task`, an `Agent Scheduled` or `Agent Triggered` task, and `Skill` is that task's skill. `Outcome` is `Completed` or `Failed`. `Proposal` is a 7-to-40-character lowercase hexadecimal commit hash on a `Completed` row and `None` on a `Failed` row.
