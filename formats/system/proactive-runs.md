# Format: system/proactive-runs (version 1)

## Purpose

The log of proactive runs: skills that ran on a schedule or a trigger with nobody typing them, so the system hands people finished pieces to review. A stage is bound to a schedule or trigger by its owner line in `process/` (`Automation: Recurring (<schedule>)` or `Automation: On Trigger (<trigger>)`); this record logs each run and how a person judged it. The log also decides when a stage becomes eligible to run proactively. It holds no client facts, credentials, or contact details.

## Location

`system/proactive-runs.md`. One repository-wide registry. Schedules and triggers live in `process/`, not here, and the agent environment's scheduler or trigger carries them.

## Header

The system header defined in `formats/README.md` with `format: system/proactive-runs` and `format_version: 1`. No `client` key.

## Body

```markdown
# Runs
| # | Date | Process | Stage | Skill | Trigger | Outcome | Proposal |
| --- | --- | --- | --- | --- | --- | --- | --- |

One row per proactive run, or the single line `None`. `#` is a positive integer, unique and never reused. `Date` is the `YYYY-MM-DD` date the run started. `Process` is the exact `# <Process Name>` heading, and `Stage` the exact `Stage N: <Name>` heading, of an Automation-owned stage in `process/`. `Skill` is the skill the stage names. `Trigger` is the schedule or event that started the run, in plain words, and holds no personal detail. `Outcome` is a Display Name from Run Outcomes. `Proposal` is the branch or pull request reference, written without spaces, where the run left its proposed change for review, or `None` for a `Failed` or `Skipped` run.
```

## Rules

- A run never edits a governed record unreviewed. Its result lands as a proposed change (a branch or pull request) that a person reviews. The row is added in that proposed change, so it becomes part of the record only when a person accepts it.
- A run that lacks access to a system it needs fails loudly: it stops, exits with a non-zero status so the agent environment reports the failure to a person, and never continues with a partial result. When it can still reach the repository, it adds a row with `Outcome` `Failed` and `Proposal` `None` in a proposed change of its own, so the failure is logged once a person accepts that change.
- A person closes each `Proposed` run by changing its `Outcome` to `Accepted` (reviewed with no correction), `Corrected` (accepted after a correction), or `Rejected`. A row is otherwise never edited or deleted.
- A stage is eligible to run proactively when, over the last 30 days, it has at least 3 runs with `Outcome` `Accepted` and none that is `Corrected`, `Rejected`, or `Failed`. `scripts/proactive-runs.py` reports eligibility. A stage that is not eligible is run by a person.
- The record never holds a credential, token, or personal contact detail, and no schedule or trigger definition does either.

## Vocabularies

Run Outcomes:

| Display Name | Meaning |
| --- | --- |
| Proposed | The run finished and left a proposed change awaiting review. |
| Accepted | A person reviewed the proposed change and accepted it with no correction. |
| Corrected | A person accepted the proposed change after correcting it. |
| Rejected | A person rejected the proposed change. |
| Failed | The run stopped because it lacked access or verification failed. |
| Skipped | The trigger occurred and the run was deliberately not made. |

## Checks

- System header with `format: system/proactive-runs` and `format_version: 1`.
- The only `#` section is `# Runs`, containing `None` or a table with the exact columns above.
- Every `#` is a unique positive integer. `Date` is `YYYY-MM-DD`. `Process` and `Stage` name an Automation-owned stage that is not `On-Demand`, and `Skill` is that stage's skill.
- `Outcome` is a Run Outcome Display Name. `Proposal` is `None` or has no spaces, and is `None` only for `Failed` or `Skipped`.
- No cell holds a credential or an email address.
