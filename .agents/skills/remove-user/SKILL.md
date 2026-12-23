---
name: remove-user
description: Remove a user fully from the system, the complement of setup-user. It retires the record, clears assigned clients and client Team rows, hands over ownership and in-flight work, and has the operator confirm the user's external accounts are removed.
roles: system-administrator
group: system-administrator
summary: Remove a user fully. Retire the record, clear assigned clients, hand over owned work, and confirm external accounts are closed.
---

# remove-user

## When to use

Use this skill when a person stops using the application. It is the complement of `setup-user`: that skill sets a person up, and this one takes them out completely. To change a person's name, role, or clients while they stay, use `setup-user`.

## Boundaries

This skill covers `system/users.md`, the `## Owner` of records in `system/external-systems.md`, the `Responsible` cell of the user's in-flight rows in the assigned clients' `process-runs.md`, the user's rows in the assigned clients' `client.md` `## Team`, and a non-secret confirmation that the user's external accounts are removed. A user record is never deleted: it is retired, because `AGENTS.md` forbids deleting a user and history keeps resolving the email. The skill does not remove accounts itself; the operator or the system's owner does, and the operator confirms. Client issues in GitHub are routed by `role:<slug>` labels, never by a person's email, so no client issue needs an edit; the skill does not unassign the user from issues in GitHub, which the GitHub account removal covers.

- **Entry.** The operator names an `Active` user in `system/users.md` and gives their own email.
- **Graduation.** The user is `Retired` with `## Assigned Clients` of `None`, no client's `## Team` names the user, no `## Owner` in `system/external-systems.md` names the user, no in-flight row names the user as `Responsible`, every `Planned`, `Active`, or `Retired` external system has an account outcome, and `python3 scripts/check.py` passes with zero errors.
- **Removed.** Everything above holds and the skill ends.
- **Accounts pending.** The operator says an account is not yet removed. The record is still retired and the report lists the account as `pending` for the operator to finish.
- **Not found or already retired.** The email is not an `Active` user. Say so and stop.
- **Cancelled.** The operator does not approve the impact summary. No governed file is changed.

## Inputs

- The user email. Ask if it was not supplied, and list `Active` emails from `system/users.md` rather than guessing.
- Operator email address, asked once if it is not known.
- Approval of the impact summary, and the operator's choice of successor for each owned external system and each in-flight task.
- For each external system, the operator's confirmation of the account outcome.

## Reads

- `formats/system/users.md`, `formats/system/external-systems.md`, and `formats/clients/process-runs.md`.
- `system/users.md`, `system/user-roles.md`, `system/external-systems.md`, and `system/AGENTS.md`.
- For each slug in the user's `## Assigned Clients`, that client's `process-runs.md`, to find rows where `Responsible` is the user's email, and that client's `client.md` `## Owner Role` and `## Team` only. No other client folder is read.
- The lifecycle stage files in `process/`, to find the Type and first Owner Role of the task a row is in.

## Procedure

1. **Confirm the user.** The email must be an `Active` heading in `system/users.md`. Otherwise stop.
2. **Scan the impact.** Build a summary with:
   - each role the user holds, primary first, and a warning for each role no other `Active` user holds;
   - each external system whose `## Owner` is this user;
   - each assigned client's `## Team` row that names the user;
   - each assigned client the user owns as its account owner (the client's `## Team` row for its `## Owner Role` names the user, or, with no such row, the user holds the Owner Role in any position), with a warning that the client will have no account owner and that `check.py` will warn until `setup-user` assigns a successor with that role. Read only the user's own assigned slugs. The handover of the account itself is not part of this skill: once `setup-user` assigns the successor, the successor runs `update-client-owner` for that client;
   - each `# In Flight` row in an assigned client's `process-runs.md` whose `Responsible` is this email, with its process, task, and the task's first Owner Role;
   - each `Planned`, `Active`, or `Retired` external system, with the account and access this user probably holds, derived from its `## Purpose`, `## Coordination Guidance`, `## User Connection`, and the user's roles and clients.
3. **Get approval and choices.** Present the summary. Ask the operator to approve the removal and to choose, for each owned system, an `Active` user from `system/users.md` or `None` as the new owner. Each in-flight row returns to its task's first Owner Role; the operator may instead name an `Active` user to take it. A row naming the user on a task no person works on (not `Manual` or `Agent Interactive`) is wrong by the format and returns to `Agent`. Do not write anything before approval. For each client the user owns, name the `Active` users who hold the Owner Role and could be assigned through `setup-user`, or say there are none.
4. **Walk the external accounts.** For each external system, one at a time, tell the operator which account and access to remove or disable (for example "remove the user from the workspace and revoke their API access"), then ask for the outcome: `removed`, `not applicable` (the user never had an account), or `pending` (the operator will finish it). Never ask for, accept, or write a password, token, or key. If one is pasted, ignore it.
5. **Retire the record.** In `system/users.md` set the user's `## Status` to `Retired`, `## Assigned Clients` to `None`, and add one line to `## Notes` that records the removal date (`Removed YYYY-MM-DD`) and, if any account is `pending`, that it is pending. Keep `## Roles` as it is. Update the file header's `updated` and `updated_by`.
6. **Remove Team rows.** In each assigned client's `client.md`, remove every `## Team` row that names the user (an emptied table becomes `None`) and update that file's header. Do this in the same change as step 5: `check.py` errors on a Team row naming a user who is not an `Active` assigned holder of the role. A Team change writes no `decision-log.md` row. Edit only the user's rows, only in that user's assigned clients.
7. **Hand over ownership.** For each system the user owned, set `## Owner` to the operator's choice (an `Active` user's email heading, or `None`) and update that file's header.
8. **Hand back in-flight work.** For each approved row, set `Responsible` to the task's first Owner Role, `Agent` on a task no person works on, or the named `Active` user's email, set `Updated` to today, and update that client file's header. Edit only the user's rows, only in that user's assigned clients.
9. **Report and verify.** Write `tmp/remove-user-<email-slug>.md` (the email with `@` and `.` replaced by `-`) with the user email, the date, each Team row removed, each owner change, each in-flight change, and one account outcome per system. Run `python3 scripts/check.py` and fix every error before reporting done. Tell the operator about any `pending` account.

## Writes

- `system/users.md`.
- `system/external-systems.md` when the user owned a system.
- `clients/<slug>/process-runs.md` for assigned clients where the user held in-flight rows.
- `clients/<slug>/client.md` `## Team` for assigned clients whose Team named the user.
- `tmp/remove-user-<email-slug>.md`.

## Stops when

The operator approved, the user is `Retired` with `None` assigned clients, no Team, owner, or in-flight reference to the user remains, every external system has an account outcome in the temporary report, and `python3 scripts/check.py` passes with zero errors.

## Never

- Never delete the user record, a history row, or a decision-log row; retire by status.
- Never write before the operator approves the impact summary.
- Never store a credential in the repository, including `tmp/`.
- Never read or edit a client folder that is not in the user's `## Assigned Clients`.
- Never reassign an owner or in-flight row to a `Retired` user.
- Never report an account `removed` that the operator did not confirm.
