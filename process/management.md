# Lifecycle Stage: management (version 6)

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
Once each calendar month, and whenever the operator suspects the application has drifted. Task 1 starts when `python3 scripts/management-checklist.py` shows the period due, or when the operator asks for the review.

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

## Tasks
### Task 1: Review Application Health
#### Type
Agent Interactive

#### Owner Role
- system-administrator

#### Description
Run the full check and the tests, list backlog items and question-journal rows that are open past a reasonable age, list in-flight runs that have not changed for the period, and list every `Failed` run in `system/proactive-runs.md` since the last checklist row of this process. For each exception, decide with the operator whether to fix it now, add it to the backlog, or accept it, and record the decision.

#### Graduation Criteria
Every exception has a recorded resolution, `python3 scripts/check.py --all` exits 0, and the operator confirms the review is complete.

#### Branching and Terminal Paths
Exceptions found: each is resolved or added to the backlog, then the task advances. Nothing found: the task advances directly to the next task.

#### Skill
`review-application-health`

### Task 2: Record Completion
#### Type
Agent Interactive

#### Owner Role
- system-administrator

#### Description
After the operator confirms the review is complete, append one row to `system/management-checklist.md` naming this process, the period, the completion date, the person who completed it, and `None` for the report, which stays in `tmp/` as a working file and is never committed.

#### Graduation Criteria
The checklist row exists and `python3 scripts/check.py` passes.

#### Branching and Terminal Paths
Done: the review is complete for the period and the run ends.

#### Skill
`review-application-health`

## Outputs
- A row in `system/management-checklist.md` for the period.
- Backlog items or journal rows for any exception the operator deferred.

## Rules
- The review reports facts the checks and records show. It never edits a client folder and never records a client fact.
- A repeat review of a period is a new checklist row, never an edit of an earlier one.
- Never skip an exception: each ends resolved, on the backlog, or accepted with the operator's word.
- The review needs the operator, so it is never run as a scheduled task. Its reminder is the `schedule` entry in the front matter of `review-application-health` (action `Remind`, cadence `Monthly`, owner `system-administrator`), which `setup-my-account` schedules for each user who holds that role; the reminder asks no question and changes no record.

## Related
- `system/management-checklist.md`, `scripts/management-checklist.py`, `scripts/check.py`, `scripts/run-tests.py`
- `review-application-health`

## Reporting
- Recipient: system-administrator
- Record: `system/management-checklist.md`

# Billing Review
## Purpose
Give finance, once a month and before the month starts, a complete view of which contracted lines start, continue, stop, or change in the coming month, so no line is billed before the client should pay or after service ends, and no fee change reaches finance without a record. It never carries an amount: finance bills from the signed order forms and the recorded decisions it points to.

## Scope
Covers every client folder in `clients/`, read one at a time, and the folders archived in the review month or the month before: their contracted lines (`contracted-products.md`), the fee changes, billing starts, and third-party cost approvals recorded in their `decision-log.md`, and the pauses and exits in their `client.md`. A folder whose Account Type is `Internal` is listed only as "Internal, not billed". Invoicing, payment, collections, prepaid balances, and any change to a signed order form are out of scope.

## Target Scope
Management

## Supervisor Role
customer-success-manager

## Cadence
Once each calendar month, for the coming month, and again whenever a late change order, pause, or exit must reach finance before the month starts. Task 1 starts when `python3 scripts/management-checklist.py` shows the period due, or when the owner asks for the review.

## Default Cadence
Monthly

## System of Record
### Mode
Repository Markdown

### Location
`system/management-checklist.md` (format `system/management-checklist`) logs each completed review, with the month the review is run in as its Period; the review covers the month after it. The lines come from each client's `clients/<slug>/contracted-products.md` (format `clients/contracted-products`), `clients/<slug>/decision-log.md` (format `clients/decision-log`), and `clients/<slug>/client.md` (format `clients/client`). The review itself is a Gmail draft to the Billing Email in `system/organization.md` and a private Claude artifact; neither is stored in the repository.

## Inputs
- Each client folder's `client.md`, `contracted-products.md` when it exists, and `decision-log.md`, and the `client.md` and `ARCHIVED.md` of each folder in `archive/` archived in the review month or the month before.
- The Billing Email in `system/organization.md`.
- `system/management-checklist.md` and the output of `python3 scripts/management-checklist.py`.

## Tasks
### Task 1: Prepare Billing Review
#### Type
Agent Interactive

#### Owner Role
- customer-success-manager

#### Description
Runs only when the Billing Email in `system/organization.md` is not `None`; otherwise it stops as its Branching says. Read each client folder in its own pass, in client-name order, and build one section per client from that folder alone. An `Internal` folder gets the single line "Internal, not billed". For a `Client` folder, list every contracted line that starts billing (by its Bills From), continues, stops, or changes in the coming month, by product and order form with its dates; each `On Confirmation` line as not yet billable until a `Billing starts` decision row records the date; each `Fee change:` and `Third-party cost approved:` decision row dated in the review month; each `Auto-Renew` line whose notice deadline falls between today and the end of the coming month; and each pause and exit with its dates and Billing position or last day of service. Anything the records leave unclear, such as a `None` date, is listed as an exception and resolved with the owner. The result is one Gmail draft to the Billing Email and the same content as one private Claude artifact, with no amount anywhere.

#### Graduation Criteria
Every exception has a recorded resolution, the owner confirmed the content, the draft is in Gmail unsent, and the artifact is published privately.

#### Branching and Terminal Paths
Exceptions found: each is resolved, opened as a client issue for that client, or accepted with the owner's word, then the task advances. No billable change: the draft says so for each client and the task advances. Billing Email is `None`: stop; it is filled through `update-legal-documents` or `setup-application` before the review runs.

#### Skill
`management-review-billing` `review`

### Task 2: Record Completion
#### Type
Agent Interactive

#### Owner Role
- customer-success-manager

#### Description
Append one row to `system/management-checklist.md` naming this process, the period, the completion date, the person who completed it, and `None` for the report, which lives in Gmail and the artifact.

#### Graduation Criteria
The checklist row exists and `python3 scripts/check.py` passes.

#### Branching and Terminal Paths
Done: the review is complete for the period and the run ends. A person sends the draft to finance.

#### Skill
`management-review-billing` `review`

## Outputs
- One unsent Gmail draft to the Billing Email and one private Claude artifact with the same content.
- A row in `system/management-checklist.md` for the period.
- Client issues for any exception the owner chose to track.

## Rules
- No amount, price, total, payment detail, or invoice number appears in the draft, the artifact, a working file, a client issue, or the repository. Finance bills from the signed order forms and the decision rows the review names.
- Each client is read from its own folder in its own pass. Clients appear in client-name order and are never compared, ranked, or totalled across clients. The review never edits a client folder and records no client fact in `system/`.
- A fee change is listed only when it is on the record: a signed change order recorded in `contracted-products.md`, or a `Fee change:` decision row. A change heard only in conversation is listed as an exception, never as a change.
- An `On Confirmation` line is not billable until a `Billing starts` decision row records the date billing starts.
- An `Internal` folder is listed only as "Internal, not billed": no line, renewal, pause, or exit of it is listed.
- A person sends the draft; the agent never sends it. A repeat review of a period is a new checklist row.
- The review needs the owner, so it is never run as a scheduled task. Its reminder is the `schedule` entry in the front matter of `management-review-billing` (mode `review`, action `Remind`, cadence `Monthly`, owner `customer-success-manager`), which `setup-my-account` schedules for each user who holds that role; the reminder asks no question and changes no record.

## Related
- `clients/contracted-products`, `clients/decision-log`, `clients/client`, `system/organization`, `system/management-checklist`
- `management-review-billing`, `update-contracted-products` (Bills From at signature), `update-client-engagement` (billing notes at a pause or exit), `scripts/management-checklist.py`

## Reporting
- Recipient: customer-success-manager
- Record: `system/management-checklist.md`
