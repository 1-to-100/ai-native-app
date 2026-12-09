# Lifecycle Stage: management (version 2)

# Application Health Review
## Purpose
Confirm on a set rhythm that the application as a whole is working: its checks pass, its backlog and question journal are not silently growing, and no run is stuck. Exceptions found are forced to a resolution rather than left to age.

## Scope
Covers the repository's mechanisms and shared records: `scripts/check.py --all`, the regression tests, the application backlog, the question journal, and in-flight runs that have not moved. It does not review one client's delivery or any client business fact.

## Target Scope
Management

## Supervisor Role
system-administrator

## Cadence
Once each calendar month, and whenever the operator suspects the application has drifted.

## Default Cadence
Monthly

## System of Record
### Mode
Repository Markdown

### Location
`system/management-checklist.md` (format `system/management-checklist`) logs each completed review. Findings that need a decision go to `system/application-backlog.md` or `system/question-journal.md`.

## Inputs
- The output of `python3 scripts/check.py --all` and `python3 scripts/run-tests.py`.
- `system/application-backlog.md` and `system/question-journal.md`.
- `system/management-checklist.md`.

## Stages
### Stage 1: Review Application Health
#### Entry Criteria
The period is due according to `python3 scripts/management-checklist.py`, or the operator asks for the review.

#### Owner
- system-administrator

#### Description
Run the full check and the tests, list backlog items and question-journal rows that are open past a reasonable age, and list in-flight runs that have not changed for the period. For each exception, decide with the operator whether to fix it now, add it to the backlog, or accept it, and record the decision.

#### Graduation Criteria
Every exception has a recorded resolution, `python3 scripts/check.py --all` exits 0, and the operator confirms the review is complete.

#### Branching and Terminal Paths
Exceptions found: each is resolved or added to the backlog, then the stage advances. Nothing found: the stage advances directly to the next stage.

#### Stage Skill
`review-application-health`

### Stage 2: Record Completion
#### Entry Criteria
Stage 1 graduated for the period.

#### Owner
- system-administrator

#### Description
Append one row to `system/management-checklist.md` naming this process, the period, the completion date, the person who completed it, and the report path.

#### Graduation Criteria
The checklist row exists and `python3 scripts/check.py` passes.

#### Branching and Terminal Paths
Done: the review is complete for the period and the run ends.

#### Stage Skill
`review-application-health`

## Outputs
- A row in `system/management-checklist.md` for the period.
- Backlog items or journal rows for any exception the operator deferred.

## Rules
- The review reports facts the checks and records show. It never edits a client folder and never records a client fact.
- A repeat review of a period is a new checklist row, never an edit of an earlier one.
- Never skip an exception: each ends resolved, on the backlog, or accepted with the operator's word.
- The review needs the operator, so it is never run as a scheduled task. `setup-my-account` schedules it, for each user whose primary role owns a stage, only as a reminder at the `## Default Cadence` to run `review-application-health`; the reminder asks no question and changes no record.

## Related
- `system/management-checklist.md`, `scripts/management-checklist.py`, `scripts/check.py`, `scripts/run-tests.py`
- `review-application-health`

## Reporting
- Recipient: system-administrator
- Record: `system/management-checklist.md`
