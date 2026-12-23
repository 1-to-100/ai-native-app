---
name: report-client-status
description: Report everything in flight, open, waiting on the client, at risk, and recently completed for one client from its process-runs.md and its GitHub client issues, or one uncompared line per client in all mode, without changing any governed file.
roles: system-administrator, sales, customer-success-manager, onboarding
summary: Report what is in flight, open, at risk, and recently completed for one client, or one line per client, changing no governed file.
---

# report-client-status

## When to use

Use this skill before a client meeting, a handoff, or a check-in to see the whole picture for one client: every process run in flight with its task, the task's Type and Owner Role, and its responsible party, every open client issue, every ask waiting on the client, every contracted line coming up for renewal or ending, and what recently completed. It reads and reports. Use `find-next-steps` to take a step on, and `review-open-issues` to resolve an issue or log a risk signal.

It has two modes:

- **`client`** (the default) reports one client in full, as below.
- **`all`** gives one line per client the user may serve, so the whole book of clients can be seen at once without running `client` once per client. Each line is built from that client alone and the lines are never ranked, scored, or compared.

## Boundaries

- **Entry.** In `client` mode, `clients/<slug>/` exists with `process-runs.md` created by `setup-client`. In `all` mode, the user is a recorded user.
- **Work layer disabled.** `system/work-layer.md` is `Disabled`. Stop and point the operator to `setup-application`; the client's issues cannot be read. This does not apply to a named practice client, whose issues are local.
- **Graduation.** The overview has been presented in chat and written to `tmp/report-client-status-<slug>.md`. No governed file changed.
- **Client export.** Optional, on the operator's word only. The overview is internal; what may go to the client is a client-facing subset (step 6), exported as a PDF to the client's own Drive folder under `Reports/YYYY-MM/` with a Gmail draft a person sends. Exporting changes no governed file. A practice client is never exported.
- **Nothing in flight.** `# In Flight` is `None`. Say so, still report the open issues, the renewal notices, and recent completions, write the report, offer the client export, and stop.
- **Unknown client.** The slug is not a folder under `clients/`. Stop and ask the operator to pick a listed slug.
- **Stale row.** An in-flight row cites a process or task that no lifecycle stage file defines, or a `Responsible` that does not fit the task's Type (step 3). Report it as a finding; do not fix it here.
- Client work reads only this client's slug in the users' `## Assigned Clients` in `system/users.md`, and lists issues only by `client:<slug>`.
- **All mode and client isolation.** The `all` mode stays inside the root `AGENTS.md` rule that no client folder references, copies from, or compares against another, and inside `clients/AGENTS.md`. Each client's line is built in its own pass from only `clients/<slug>/` and that slug's own `client-issues.py list --client <slug>` and `remind --client <slug>` output; no value from one client is read into or set beside another's line. Lines are in client-name order, never ranked, scored, sorted by any measure, or compared, and carry no health score, rating, or threshold. The only figures across clients are counts of existing records (clients by Engagement Status, total runs in flight, archived client folders), which state no client fact. Practice clients are never included. No amount, price, or revenue appears.
- **All mode coverage.** The view covers the clients the user may serve: for a user who holds the `system-administrator` role (in any position of their `## Roles`), every folder under `clients/` other than `practice-*`; for anyone else, only the slugs in their own `## Assigned Clients`. The archived count is shown only in the System Administrator's view.
- **All mode graduation.** The lines and counts have been presented in chat and written to `tmp/report-client-status-all.md`, or, on the operator's word, to a private Claude artifact the skill never shares. No governed file changed, and nothing is exported or sent to a client.

## Inputs

- The mode: `client` (default) or `all`. In `all`, the user's email, to resolve their `## Roles` and `## Assigned Clients` in `system/users.md`, and whether to also publish the view as a private Claude artifact.
- In `client`, a client slug. If omitted, list the folders under `clients/` other than practice clients (`practice-*`) and ask the operator to pick one. Never guess. A practice client is reported only when its slug is named, as in `train-me practice`; its issues come from the local practice store through the same `client-issues.py` calls.
- Whether to export the client-facing report (never for a practice client), and the operator's confirmation of its playback.

## Reads

- `formats/clients/process-runs.md`, `formats/system/work-layer.md`, and `formats/system/process.md`.
- `clients/<slug>/process-runs.md`, `clients/<slug>/client.md`, and `clients/<slug>/decision-log.md`.
- `clients/<slug>/contracted-products.md` when it exists, and `formats/clients/contracted-products.md`, for the Renewal Notices part. Only its Product, Specification, Ends, Renewal, and Notice Days columns are reported; amounts never are.
- The client's issues, through `python3 scripts/client-issues.py list --client <slug>` and `python3 scripts/client-issues.py remind --client <slug>`. These only read GitHub.
- `process/README.md` and the lifecycle stage files that define the processes cited by in-flight rows, for each cited task's `#### Type`, `#### Owner Role`, `#### Graduation Criteria`, and `#### Skill` (or `#### Code`).
- `system/users.md` for the names of users named in `Responsible`, and `system/user-roles.md` for the display names of owning roles. Do not read other client slugs from user records.
- In `all`, for each covered slug in turn and only for it: `clients/<slug>/client.md` (`## Name`, `## Owner Role`, `## Engagement Status`), `# In Flight` of `clients/<slug>/process-runs.md`, `clients/<slug>/contracted-products.md` when it exists (dates and terms only), and that slug's `client-issues.py list --client <slug>` and `remind --client <slug>` output; the user's own record in `system/users.md` and, per slug, the users assigned to it; and the folder names under `archive/` for the archived count only.
- For the client export only: the `google-drive` and `gmail` records in `system/external-systems.md`, `## Contact` in `clients/<slug>/client.md`, and this client's own Drive folder and Gmail label.

## Procedure

Steps 1 to 6 are the `client` mode; the `all` mode follows them.

1. **Resolve the slug.** If `clients/<slug>/` does not exist, stop and list the available slugs.
2. **Read the runs and issues.** Read `# In Flight` and `# Completed` in `process-runs.md`. Run `client-issues.py list --client <slug>` for the open client issues and `client-issues.py remind --client <slug>` for the asks that need a reminder or are due. Read `client.md` for the client's name, the engagement start date, `## Owner Role`, and `# Client Handling Notes`. Resolve the account owner: the user in `client.md` `## Team` for the Owner Role when there is a row, otherwise the one `Active` user in `system/users.md` whose `## Assigned Clients` names this slug and who holds the Owner Role in any position of their `## Roles`. Read only this slug in user records.
3. **Resolve each in-flight row.** For each row, open the cited process and current task. Note the lifecycle stage file it lives in, the task's Type, its first Owner Role and backups, what graduation requires, and its Task Skill (or Code). Resolve `Responsible` to a user's name when it is an email, to the role's display name when it is a role slug, or to "the agent" when it is `Agent`. Flag a stale row: one whose `Responsible` does not fit its task's Type (a role or email on a task no person works on, or `Agent` on a `Manual` or `Agent Interactive` task), or an `Agent Scheduled` or `Agent Triggered` row whose `Updated` date is older than its cadence.
4. **Present the overview.** In chat, start with the engagement: `Active`, or `Paused` with its resume date and what continues (from `# Pause`), and a flag when the resume date has passed. Then the account owner: the Owner Role's display name and the owner's name and email, or "no account owner" with the reason (none assigned, more than one, or an Owner Role that is not an `Active` role). Then, under **Handling notes**, the client's `# Client Handling Notes` as written, or "None". The overview is internal and never sent to the client. Then, grouped by lifecycle stage and then by process, list each in-flight run with its task, the task's Type, responsible party, `Updated` date, status notes, and what graduation requires. Then list each open `Gap` and `Client Issue` with its issue number, area, and next step. Then, under **Risk signals**, list each open `Risk` with its issue number, Signal, area, and next step, as recorded and with no score or rating; say "None" when there is none. Then list, under **Waiting on client**, each open `Client Ask` with its due date, default, and whether `remind` flags it for its one reminder, as due, or as `Notice` (more than 10 business days overdue: flag "dated notice due", which the owner may answer with `update-client-engagement` in `pause` mode; a pause never starts automatically). Then, under **Renewal Notices**, read each `# Contracted Products` row of `contracted-products.md` (skip the part when the file does not exist, the section is `None`, or `client.md` `## Account Type` is `Internal`, for which no renewal notice is drafted; a default discount row, whose Specification begins `Default discount:`, follows its product line and is never flagged on its own) and, with today's date, flag (dates in calendar days; "within the next 30 days" means from today through today plus 30, both included):
   - **Notice window.** The notice deadline is Ends minus Notice Days. Flag the line when the deadline is within the next 30 days, or has passed while Ends is still today or later; say how many days remain to the deadline, or that it passed on its date.
   - **Ending.** Flag the line when Ends is within the next 30 days and Renewal is `Manual Renewal` or `Does Not Renew`; say whether it needs a manual renewal or simply ends.
   - **Unknown.** List a line whose Ends, Renewal, or Notice Days is `None` as unknown, without computing a date; a `None` Notice Days is never treated as 0.
   A line meeting both flags is listed once with both reasons. A line with Ends before today gets no deadline and no flag: list it as past its term, for the owner to check with `update-contracted-products`, without editing the file. For each listed line give the Product (or the Specification when Product is `None`), the Specification, the Ends date, the Renewal, the Notice Days, the notice deadline, and the reason, never a price, a quantity times a price, or a total. Note an open `Client Ask` with Area `Contracted Products` whose title begins `Renewal notice:` and names the line, when the issue list already shows one; otherwise offer `update-contracted-products` in `notice` mode for it. Then list `# Completed` rows from the last ninety days, newest first. Flag any stale row as a finding. State the counts on one line each.
5. **Write the report.** Write the same overview to `tmp/report-client-status-<slug>.md` with the date.
6. **Offer the client export.** Skip this step for a practice client. Otherwise, offer to export a client-facing report. On the operator's yes, build it from the overview with only:
   - the work in flight, by process and task, in plain words;
   - what is waiting on the client, with each due date;
   - the renewal notices, with no amount;
   - what was recently completed.
   It leaves out every `Gap`, `Client Issue`, and `Risk`, every finding, issue numbers, the account-owner resolution, the handling notes and any other internal notes, and anything about another client. Play it back and wait for confirmation. Then export it as a PDF to the client's own Drive folder at `Reports/<YYYY-MM>/<YYYY-MM-DD>-status-report.pdf` (`YYYY-MM` the current month), following the `google-drive` record, including its Refused upload rule. Draft one Gmail message to the client's contact in the client's thread, under the client's label, attaching or linking the PDF and following the `gmail` record's Attached wording and Refused attachment rules: a refused or failed file never stops the draft from being saved. The draft ends with the booking footer from the `gmail` record, with the user's own links. Never send it; the user reviews and sends it. Report the PDF's Drive path and the draft, or the saved draft and the records' hand-off (the file, its local path, and the Drive folder and file name).

### `all`

1. **Resolve the coverage.** Stop and point to `setup-application` when `system/work-layer.md` is `Disabled`. Resolve the user's `## Roles` and, unless they hold the `system-administrator` role, their `## Assigned Clients`. List the covered slugs, leaving out every `practice-*` slug and any assigned slug that is not a folder under `clients/` (report that as a finding). With none, say so and stop.
2. **Build each line in its own pass.** For one slug at a time, reading only that slug's folder and running only `client-issues.py list --client <slug>` and `client-issues.py remind --client <slug>`, write one line: the client's `## Name`; the account owner, resolved as in step 2 of `client` (or "no account owner" with the reason); `## Engagement Status`, with the resume date when `Paused`; the number of `# In Flight` rows; the number of open `Gap` and `Client Issue` issues; the number of open `Client Ask` issues, flagging how many are overdue (Due before today) and any `remind` marks `Notice`; the contracted lines flagged under the Renewal Notices rules of step 4 of `client` (Product or Specification and the reason, never an amount); and each open `Risk` with its issue number and Signal, or `None`. Finish the line before starting the next client, and carry nothing from one line into another.
3. **Order and count.** List the lines by client name, A to Z, and by nothing else. Below them state the counts on separate lines: covered clients by Engagement Status (`Active`, `Paused`), total `# In Flight` runs across the covered clients, and, in the System Administrator's view, the number of folders under `archive/`. Add no total, average, ranking, or comparison of issues, asks, risks, or contracted lines.
4. **Present and write.** Present the view in chat and write it to `tmp/report-client-status-all.md` with the date. On the operator's word, also publish it as a private Claude artifact; never share it, export it, or send it to a client.

## Writes

- `tmp/report-client-status-<slug>.md`, or in `all` mode `tmp/report-client-status-all.md` and, on the operator's word, a private Claude artifact. No governed file.
- On the operator's word only: the client-facing PDF in the client's Drive `Reports/YYYY-MM/` (or, when the upload is refused, the hand-off from the `google-drive` record) and one unsent Gmail draft.

## Stops when

In `all` mode, the view has been presented and written to `tmp/report-client-status-all.md` (and the private artifact when asked), or no client is covered, or the work layer is `Disabled`. In `client` mode, the overview has been presented and the temporary report written, and the client export is done (the PDF uploaded and the draft saved, or the draft saved with the hand-off the `google-drive` and `gmail` records name) or declined, or the slug is unknown.

## Never

- Never guess the client slug.
- Never edit `process-runs.md`, `decision-log.md`, any other governed file, or a client issue in this skill. Never run `client-issues.py open`, `update`, or `close` here.
- Never show an amount, price, or total in the Renewal Notices part, and never draft or send a notice here.
- Never invent a status, a date, or a reason; report what the rows say and name gaps as findings.
- Never read or mention another client's folder, issues, or assigned users in `client` mode.
- In `all` mode, never rank, score, rate, or sort clients by any measure, never set one client's values beside another's as a comparison, never include a practice client or a client outside the user's coverage, never show an amount, and never share, export, or send the view.
- Never put a `Risk` or a `# Client Handling Notes` note in the client-facing report.
- Never send the client report or its email, never export the internal overview itself, and never put an internal finding, a Gap, a Client Issue, or an amount in the client-facing report.
