---
name: report-client-status
description: Report everything in flight, open, waiting on the client, and recently completed for one client from its process-runs.md and its GitHub client issues, without changing any governed file.
roles: system-administrator, sales, customer-success-manager
summary: Report what is in flight, open, and recently completed for one client, without changing any governed file.
---

# report-client-status

## When to use

Use this skill before a client meeting, a handoff, or a check-in to see the whole picture for one client: every process run in flight with its stage and responsible party, every open client issue, every ask waiting on the client, and what recently completed. It reads and reports. Use `find-next-steps` to take a step on, and `review-open-issues` to resolve an issue.

## Boundaries

- **Entry.** `clients/<slug>/` exists with `process-runs.md` created by `setup-client`.
- **Work layer disabled.** `system/work-layer.md` is `Disabled`. Stop and point the operator to `setup-application`; the client's issues cannot be read. This does not apply to a named practice client, whose issues are local.
- **Graduation.** The overview has been presented in chat and written to `tmp/report-client-status-<slug>.md`. No governed file changed.
- **Nothing in flight.** `# In Flight` is `None`. Say so, still report the open issues and recent completions, and stop.
- **Unknown client.** The slug is not a folder under `clients/`. Stop and ask the operator to pick a listed slug.
- **Stale row.** An in-flight row cites a process or stage that no lifecycle stage file defines, or a `Responsible` that does not fit the stage. Report it as a finding; do not fix it here.
- Client work reads only this client's slug in the users' `## Assigned Clients` in `system/users.md`, and lists issues only by `client:<slug>`.

## Inputs

- A client slug. If omitted, list the folders under `clients/` other than practice clients (`practice-*`) and ask the operator to pick one. Never guess. A practice client is reported only when its slug is named, as in `train-me practice`; its issues come from the local practice store through the same `client-issues.py` calls.

## Reads

- `formats/clients/process-runs.md`, `formats/system/work-layer.md`, and `formats/system/process.md`.
- `clients/<slug>/process-runs.md`, `clients/<slug>/client.md`, and `clients/<slug>/decision-log.md`.
- The client's issues, through `python3 scripts/client-issues.py list --client <slug>` and `python3 scripts/client-issues.py remind --client <slug>`. These only read GitHub.
- `process/README.md` and the lifecycle stage files that define the processes cited by in-flight rows, for each cited stage's `#### Owner`, `#### Graduation Criteria`, and `#### Stage Skill` (or the deprecated `#### Implementing Skills`).
- `system/users.md` for the names of users named in `Responsible`, and `system/user-roles.md` for the display names of owning roles. Do not read other client slugs from user records.

## Procedure

1. **Resolve the slug.** If `clients/<slug>/` does not exist, stop and list the available slugs.
2. **Read the runs and issues.** Read `# In Flight` and `# Completed` in `process-runs.md`. Run `client-issues.py list --client <slug>` for the open client issues and `client-issues.py remind --client <slug>` for the asks that need a reminder or are due. Read `client.md` for the client's name, the engagement start date, and `## Owner Role`. Resolve the account owner: the one `Active` user in `system/users.md` whose `## Assigned Clients` names this slug and whose primary role is the Owner Role. Read only this slug in user records.
3. **Resolve each in-flight row.** For each row, open the cited process and current stage. Note the lifecycle stage file it lives in, the stage's owning role and backups (or its Automation mode), what graduation requires, and the implementing skill. Resolve `Responsible` to a user's name when it is an email, or to the role's display name when it is a role slug.
4. **Present the overview.** In chat, start with the engagement: `Active`, or `Paused` with its resume date and what continues (from `# Pause`), and a flag when the resume date has passed. Then the account owner: the Owner Role's display name and the owner's name and email, or "no account owner" with the reason (none assigned, more than one, or an Owner Role that is not an `Active` role). The overview is internal and never sent to the client. Then, grouped by lifecycle stage and then by process, list each in-flight run with its stage, responsible party, `Updated` date, status notes, and what graduation requires. Then list each open `Gap` and `Client Issue` with its issue number, area, and next step. Then list, under **Waiting on client**, each open `Client Ask` with its due date, default, and whether `remind` flags it for its one reminder, as due, or as `Notice` (more than 10 business days overdue: flag "dated notice due", which the owner may answer with `update-client-engagement` in `pause` mode; a pause never starts automatically). Then list `# Completed` rows from the last ninety days, newest first. Flag any stale row as a finding. State the counts on one line each.
5. **Write the report.** Write the same overview to `tmp/report-client-status-<slug>.md` with the date.

## Writes

- `tmp/report-client-status-<slug>.md` only.

## Stops when

The overview has been presented and the temporary report written, or the slug is unknown.

## Never

- Never guess the client slug.
- Never edit `process-runs.md`, `decision-log.md`, any other governed file, or a client issue in this skill. Never run `client-issues.py open`, `update`, or `close` here.
- Never invent a status, a date, or a reason; report what the rows say and name gaps as findings.
- Never read or mention another client's folder, issues, or assigned users.
