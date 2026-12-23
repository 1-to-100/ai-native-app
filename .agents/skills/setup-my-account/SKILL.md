---
name: setup-my-account
description: Check and complete one user's own account setup, any time it is run. It connects each external system, completes the User Setup steps their roles need (recording Google Calendar booking links), and schedules every recurring duty their roles own. Fixes only what is missing.
roles: system-administrator, sales, customer-success-manager, onboarding
summary: Check your own account setup and fix only what is missing (connections, per-system setup steps, booking links, and scheduled recurring duties).
---

# setup-my-account

## When to use

Use this skill when one person sets up their own account, or at any time afterwards to check it. It covers that person's own connections and permissions in the agent environment, the per-system `## User Setup` steps their roles need, the booking links those steps produce, and the scheduled tasks that carry every recurring duty their roles own, for every role the user holds. It checks first and walks only through what is missing. Shared installation and workspace administration belong to `setup-application`. The agent tool and command grants in each record's `## Agent Permissions` are repository-wide: `scripts/setup-scripts.py` writes them into the vendor's permission settings when a record goes `Active`. A grant only removes the permission prompt; it does not connect anyone's account, so each user still makes their own connections here.

## Boundaries

- **Entry.** The operator invokes this skill for one user email, the user's own agent environment is at hand, and `system/external-systems.md` lists the systems.
- **Graduation.** Every due item in the check is `done`, `skipped` by the user, or `blocked` on shared administration; every required scheduled task is present or declined and named; `python3 scripts/check.py` passes with zero errors; and no credential was written anywhere.
- **Fully set up.** The check finds nothing missing. Say in one line that the account is fully set up, and stop with nothing written.
- **Blocked.** A system is `Planned`, so shared administration is unfinished. Do not invent a connection; point the operator to `setup-application`.
- **No user.** The email is not an `Active` user in `system/users.md`. Stop and point the operator to `setup-user`.
- **Scheduled run.** This skill is never itself scheduled. A scheduled task it creates runs, proposes for, or reminds about a skill under the rules of its entry's action below.
- **Triggers.** A `trigger` entry is carried by the agent environment, not by a scheduled task. List each one due to the user; the user confirms the environment carries it (`done`) or it is recorded `blocked`.

## Inputs

- The user email. Ask if it was not supplied, and list emails from `system/users.md` rather than guessing.
- The user's agent environment, where they approve connections and create scheduled tasks.
- The user's answers: each step done or skipped, each booking page URL, and each scheduled task's time if they change the default.
- Operator email address, asked once, for the header of `system/users.md` when a booking link is written.

## Reads

- `formats/system/external-systems.md` and `system/external-systems.md`.
- `formats/system/users.md`, `system/users.md`, and `system/user-roles.md`.
- The `schedule` and `trigger` entries in the front matter of every skill in `.agents/skills/` (their shape is in `.agents/skills/AGENTS.md`).
- `formats/system/process.md`, `process/README.md`, and every lifecycle stage file in `process/`, for each process's Default Cadence and task names.
- The user's live scheduled tasks, through the agent environment's scheduled-task tool.
- `system/AGENTS.md`.

## Procedure

1. **Confirm the user.** The email must be an `Active` heading in `system/users.md`. Note every role in `## Roles` (the first is the primary role), `## Assigned Clients`, and `## Booking Links`.
2. **Build the required list.** From the repository, list what this user owes:
   - **Connections.** Every `Active` system's `## User Connection`. `Planned` systems are listed as blocked; `Retired` systems are left out.
   - **User Setup steps.** Every row of `## User Setup` in an `Active` system whose `Roles` is `All` or names any role the user holds, with the field it `Fills`. A step is listed once however many of the user's roles it names.
   - **Scheduled tasks.** Every `schedule` entry in any skill's front matter whose `owner` is a role the user holds, or `All users`. The default time is 09:00 in the user's time zone: Daily on business days, Weekly on Monday, and Monthly, Quarterly, and Annually on the first business day of the period. Each task is named `<repository folder>: <skill>[ <mode>] — <run|proposal|reminder>` (`run` for action `Run`, `proposal` for `Propose`, `reminder` for `Remind`; the mode is left out when it is `None`). A live task with an earlier name, `<repository folder>: <Process Name> — reminder` or `<repository folder>: <Process Name> — <the name of a process step>`, is the same duty: offer to replace it with the new name. Each task is required once, however many of the user's roles call for it; list the primary role's items first.
   - **Triggers.** Every `trigger` entry whose `owner` is a role the user holds, or `All users`, listed with its event, skill, mode, and action.
3. **Check first.** For each connection and step, check it with the user (the step's `Check` column), and check that each field it fills is not `None`. List the user's live scheduled tasks and match them by name against the required tasks, treating an earlier name of the same duty as a match to replace. Mark each item `done` or `missing`. When nothing is missing, say in one line that the account is fully set up, and stop.
4. **Walk only what is missing.** One item at a time:
   - **Connection.** Follow `## User Connection` with the user. If the user pastes a token, password, or key, do not write it down; tell them to keep it in the agent environment's own credential store.
   - **Step.** Walk the step with the user, then confirm it by its `Check`. For the Google Calendar booking-page step, have the user create the 15, 30, and 60 minute pages and give each URL, and write each into `## Booking Links` (a Google Calendar booking page URL, or `None` if the user skips that length). Update the header of `system/users.md`. Walk the `gmail` signature-footer step after the booking-page step, since it uses those links.
   - **Scheduled task.** Create it in the agent environment at the default time unless the user changes it. The task's prompt names the repository, the skill and its mode, the action, and the user's email, and carries the rule for its action:
     - `Run`: "Never ask a question or skip a client for lack of input; complete the task, commit the result and its system/proactive-runs.md row in the same commit; on failure log Failed and raise the Open Item." A client-process `Run` works over the user's assigned clients and acts only on the `process-runs.md` rows sitting on its task, so a run by several holders of the role is harmless. A `Run` for a process that is not client-scoped does nothing when its task already has a `Completed` row in `system/proactive-runs.md` for the current cadence period.
     - `Propose`: "Never ask a question; leave a branch; never edit a governed record on main." The `Agent Interactive` task whose Description names this skill applies the branch; a `Propose` run is not logged in `system/proactive-runs.md`.
     - `Remind`: a reminder only; it asks no question and changes no record.
   - **Trigger.** Show the trigger entry and ask the user to confirm the agent environment carries it with the same rule for its action; record it `done`, or `blocked` with a short note.
   Record each item as `done`, `skipped`, or `blocked`, with a short non-secret note.
5. **Close the scheduling check.** List the user's live scheduled tasks again against the required list. Continue until every required task is present, or the user declined it and the report names it.
6. **Report.** Write `tmp/setup-my-account-<email-slug>.md` (the email with `@` and `.` replaced by `-`) with the date and each item's outcome. When `system/users.md` changed, run `python3 scripts/check.py` and fix every error.

## Writes

- `system/users.md`: only the user's own `## Booking Links`, and the file header.
- Scheduled tasks in the user's agent environment.
- `tmp/setup-my-account-<email-slug>.md`.

## Stops when

The account is fully set up at the check, with nothing written. Or every missing item is `done`, `skipped`, or `blocked`, every required scheduled task is present or declined and named, and `python3 scripts/check.py` passes with zero errors.

## Never

- Never write a credential, token, password, or API key anywhere, including `tmp/` and a scheduled task's prompt.
- Never perform shared administration, edit `system/external-systems.md`, or mark a system `Active`; those belong to `setup-application`.
- Never connect a system that is not listed in `system/external-systems.md`.
- Never edit the vendor's permission settings (`.claude/settings.json`) to add or remove a grant; grants come only from `system/external-systems.md` through `setup-application`.
- Never write a field of `system/users.md` other than the user's own `## Booking Links`.
- Never record a booking link that is not a Google Calendar appointment booking page.
- Never create a scheduled task that asks a question. Only a `Run` task commits to a governed record, and only under its rule; a `Propose` task leaves a branch and a `Remind` task changes nothing.
- Never work for an email that is not an `Active` user.
