---
name: find-next-steps
description: Find the in-flight process steps across a user's assigned clients that match any role the user holds, let the user take them on, and walk each one to its graduation criteria.
roles: system-administrator, sales, customer-success-manager, onboarding
summary: Find the in-flight process steps that match a user's roles, let them take steps on, and walk each to its graduation criteria.
---

# find-next-steps

## When to use

Use this skill when a person asks what they should work on next. It reads the roles the user holds and their assigned clients, scans each assigned client's `process-runs.md` for in-flight process runs whose current task one of those roles owns or backs up, lets the user choose, records them as responsible on a person task or triggers an agent or code task, and then executes each chosen task. Use `report-client-status` to see one client's whole picture without taking anything on, and `review-open-issues` to resolve a client's open issues.

## Boundaries

- **Entry.** The user is an `Active` record in `system/users.md` whose `## Roles` are `Active`. At least one lifecycle stage file exists in `process/`, or the skill stops with nothing to offer.
- **Graduation.** Every step the user took on or triggered has been executed to its task's graduation criteria or handed back with a status note, each touched `process-runs.md` reflects the result, and `python3 scripts/check.py <slug>` passes for every client written.
- **Nothing matches.** No in-flight row across the user's assigned clients sits on a task that a role the user holds owns or backs up, and none is already assigned to the user. Report that, mention how many open client issues each assigned client has and any ask `client-issues.py remind` flags, and stop.
- **Work layer disabled.** `system/work-layer.md` is `Disabled`. Stop and point the operator to `setup-application`; client work needs client issues in GitHub. This does not apply when the user named a practice client, whose issues are local.
- **No assigned clients.** The user's `## Assigned Clients` is `None`. Stop and say the user has no client access, unless the user named a practice client.
- **Unknown user.** The email is not in `system/users.md`. Stop and point the operator to `setup-user`.
- **Task Types.** A row on a `Manual` or `Agent Interactive` task is offered to take on. A row on an `Agent On Demand` or `Code` task is offered to the task's owner and backup roles only as a trigger: the skill or code runs with no questions, and `Responsible` stays `Agent`. A row on an `Agent Scheduled` or `Agent Triggered` task is information only; the agent environment runs it. An `Agent Review` task is never offered: it runs when the task before it graduates.
- **Runs next.** When a task graduates and the next task is `Agent On Demand`, `Code`, or `Agent Review`, run it immediately (an `Agent Review` task in a fresh-context subagent that reviews the earlier agent task its Description names). When the next task is `Agent Scheduled` or `Agent Triggered`, the row waits with `Responsible` `Agent`.
- **Handed back.** The user stops a step before graduation. The row keeps the user as `Responsible` with a `Status Notes` entry saying where it stopped, so the next session resumes there.
- Client work reads only the clients listed in this user's `## Assigned Clients`, or the one practice client the user named. Other client slugs on user records are never read or recited.

## Inputs

- The user's email. If omitted, list the `Active` emails in `system/users.md` and ask the operator to pick one. Never guess.
- The user's choice of which offered steps to take on, in the order they want.
- Operator email address, asked once if it is not known. It goes in `updated_by`; the acting user's email goes in `Responsible`.

## Reads

- `system/users.md` (this user's record only), `system/user-roles.md`, and `system/AGENTS.md`.
- `process/README.md` and every lifecycle stage file in `process/`, for the `#### Type`, `#### Owner Role`, `#### Description`, `#### Graduation Criteria`, `#### Branching and Terminal Paths`, `#### Skill`, and `#### Code` of each task cited by an in-flight row.
- `formats/clients/process-runs.md` and `system/work-layer.md`.
- The assigned clients' open issues and due asks, through `python3 scripts/client-issues.py list --client <slug>` and `remind --client <slug>`, one assigned client at a time.
- `clients/<slug>/process-runs.md`, `clients/<slug>/client.md`, and `clients/<slug>/decision-log.md` for each assigned client.
- `.agents/skills/README.md` and the `SKILL.md` of each Task Skill it invokes.

## Procedure

1. **Resolve the user.** Confirm the email is an `Active` record in `system/users.md`. Note the roles in `## Roles`, in their order (the first is the primary role), and the `## Assigned Clients`. Stop on the Unknown user, Work layer disabled, or No assigned clients boundary; the last two do not apply when the user named a practice client (`practice-*`).
2. **Scan the assigned clients.** A practice client (`clients/practice-*/`, used by `train-me practice`) is never assigned and never scanned; it is worked on only when the user names its slug, and then it is scanned alone. For each slug in `## Assigned Clients` (or the one practice slug the user named), read `clients/<slug>/process-runs.md` `# In Flight`, and run `python3 scripts/client-issues.py remind --client <slug>`. Read the client's `## Engagement Status` and `# Pause` in `client.md`. While the client is `Paused`, skip each In Flight row whose process is not listed under `## Continuing Processes`; its open client issues continue. From the pause's `## Resumes` date, offer the client's account owner the decision through `update-client-engagement` in `resume` mode: resume, extend, or exit. For each remaining row, open the cited process in `process/` and its current task's `#### Type` and `#### Owner Role`. Classify the row as:
   - **Mine** when `Responsible` is this user's email.
   - **Owner match** when the task is `Manual` or `Agent Interactive`, `Responsible` is a role slug, and the user holds the first role under `#### Owner Role` (anywhere in their `## Roles`).
   - **Backup match** when the task is `Manual` or `Agent Interactive` and the user holds a later role under `#### Owner Role` (and not the first).
   - **Trigger** when the task is `Agent On Demand` or `Code` and the user holds a role under its `#### Owner Role` (owner matches before backups).
   Note which of the user's roles matched. The order of the user's roles never decides who owns a task; it only orders the list.
   - **Information** when the task is `Agent Scheduled`, `Agent Triggered`, or `Agent Review`.
   - Otherwise skip it.
3. **Present the list.** Show Mine first, then Owner matches, then Backup matches, then Triggers. Within Owner, Backup, and Trigger matches, list the rows matched by the primary role first, then by the user's other roles in their order. Give each row the client slug, the process, the task, its Type, the matched role, the `Status Notes`, and the Description's "Runs only when" condition, if any, in one line. List Information rows separately. List each client ask that `remind` flags for its one reminder or as due, with the client slug and issue number, and offer to take it to `review-open-issues` for that client. Ask which steps the user takes on and in what order. Stop and wait for the answer. If the list is empty, stop on the Nothing matches boundary.
4. **Take each chosen step on.** On a `Manual` or `Agent Interactive` task, set the row's `Responsible` to the user's email; on a Trigger row, `Responsible` stays `Agent`. Set `Updated` to today. Set the file header's `updated` and `updated_by`. Run `python3 scripts/check.py <slug>`.
5. **Execute the task.** Confirm the Description's "Runs only when" condition, if any, from the client folder; if it does not hold, follow the "otherwise" the Description names, or say what is missing and hand the step back with a status note. Otherwise invoke the task's `#### Skill` (in its mode, when one is named) for this client; on an `Agent On Demand` task the skill asks no question and completes the task or fails loudly. On a `Code` task, run the `#### Code` script or workflow. On a `Manual` task, walk the `#### Description` with the user, reading `decision-log.md` before asking a question the log may already answer, and do the work under `AGENTS.md` and the governing formats.
6. **Graduate or branch.** When the `#### Graduation Criteria` are met, either advance the row to the next `Task N: <Name>` with `Responsible` reset to that task's first Owner Role on a `Manual` or `Agent Interactive` task, or `Agent` on any other Type, and run it at once when it is `Agent On Demand`, `Code`, or `Agent Review` (Runs next), or, when a terminal path in `#### Branching and Terminal Paths` was reached, move the row to `# Completed` with today's date, the path name as `Outcome`, and the final note. When a branch returns the run to an earlier task, or hands it to a person task, set `Task` to that task and `Responsible` as the format says for its Type. Update `Updated`, `Status Notes`, and the header. Run `python3 scripts/check.py <slug>`.
7. **Continue** with the next chosen step until all are done or the user stops. Then write `tmp/find-next-steps-<email-slug>.md` (email with `@` and `.` replaced by `-`) listing each step taken on and its outcome, and run `python3 scripts/check.py`.

## Writes

- `clients/<slug>/process-runs.md` for each assigned client where a step was taken on, advanced, handed back, or completed.
- Whatever the invoked Task Skills write for that client, under their own contracts.
- `tmp/find-next-steps-<email-slug>.md`.

## Stops when

The user has no assigned clients, is unknown, or nothing matches their roles; or every chosen step has been executed to its graduation criteria or handed back with a status note, the temporary report is written, and `python3 scripts/check.py` passes with zero errors.

## Never

- Never guess the user, a role, or which step to take on.
- Never read or recite a client the user is not assigned, and never compare clients. The one exception is a practice client the user names, which is fictional.
- Never offer an `Agent Scheduled`, `Agent Triggered`, or `Agent Review` task to a person, and never write a person's email as `Responsible` on a task no person works on.
- Never advance a row past a task whose graduation criteria are not met.
- Never invent a client fact to satisfy a task's condition or graduation criteria. Write `None` and open a `Gap` client issue for that client through `scripts/client-issues.py`.
- Never delete an in-flight or completed row, or a client issue.
- Never write a client fact into `system/`.
- Never start, extend, or end a pause yourself; only the operator does, through `update-client-engagement`.
