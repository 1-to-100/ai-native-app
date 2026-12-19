---
name: update-client-owner
description: Hand one client account to a new account owner end to end, in seven steps that each must graduate: assignment, in-flight work, a handover brief, the open client issues, a drafted client notice, external access, and an optional Owner Role change.
roles: customer-success-manager, system-administrator
summary: Take over a client account from its previous owner, end to end, without leaving any step to memory.
---

# update-client-owner

## When to use

The incoming account owner runs this skill when a client's account owner changes from one person to another: a reassignment through `setup-user`, or the outgoing owner's retirement through `remove-user`. Both of those skills point here. It forces the whole handover instead of leaving it to memory. A change of the client's Owner Role with no change of person is only the `client.md` edit and decision-log row in `formats/clients/client.md`; it needs no handover.

## Boundaries

- **Entry.** The operator names the client slug, the outgoing owner's email, and the incoming owner's email. `clients/<slug>/` exists and `system/work-layer.md` is `Enabled`.
- **Graduation.** All seven steps are `done`, or step 7 is `skipped`, in the step ledger of `tmp/update-client-owner-<slug>.md`, and `python3 scripts/check.py <slug>` passes with zero errors. The skill never reports done before that.
- **Resumed.** A ledger already exists for the slug. Recheck every step against the repository and GitHub, mark each `done` or `pending` from what is true now, and resume at the first step that is not `done`.
- **Waiting on assignment.** Step 1 has not graduated. Stop, name what `setup-user` or `remove-user` still has to do, and resume on the next run.
- **Work layer disabled.** `system/work-layer.md` is `Disabled`. Stop: the client's issues live in GitHub.
- One client per run. Never read, cite, or compare another client's folder or issues, and read only this client's slug in users' `## Assigned Clients`.

## Inputs

- The client slug. If omitted, list the folders under `clients/` and ask the operator to pick one. Never guess.
- The outgoing owner's email and the incoming owner's email.
- The incoming owner's decisions in `review-open-issues`.
- The operator's confirmation of each external-access item, and of the drafted client notice.
- Whether to change the client's Owner Role, and to which allowed Owner Role (an `Active` role named in the `roles` front matter of both this skill and `update-client-engagement`).
- Operator email address, asked once if it is not known.

## Reads

- `clients/<slug>/client.md`, `process-runs.md`, `decision-log.md`, and `contracted-products.md` when it exists.
- `formats/clients/client.md`, `formats/clients/process-runs.md`, `formats/clients/decision-log.md`, and `formats/system/work-layer.md`.
- `system/users.md` (the two users, and this client's slug only), `system/user-roles.md`, and `system/external-systems.md`.
- This client's issues, through `python3 scripts/client-issues.py list --client <slug>` and `remind --client <slug>`.
- `tmp/update-client-owner-<slug>.md` when it exists.

## Procedure

Keep the step ledger at the top of `tmp/update-client-owner-<slug>.md`: one line per step with its state (`done`, `pending`, or `skipped`) and the evidence. Update it after every step.

1. **Confirm one owner.** The account owner is the user in the client's `client.md` `## Team` row for its `## Owner Role` when there is one; otherwise the one `Active` user whose `## Assigned Clients` names the slug and who holds the Owner Role anywhere in their `## Roles`. The incoming owner must be an `Active` user assigned to the slug through `setup-user` who holds the Owner Role. When the Team has a row for the Owner Role, or the outgoing owner stays assigned and still holds the Owner Role, set the Team row for the Owner Role to the incoming owner (`| <owner-role> | <incoming email> |`, replacing `None` with the `| Role | User |` table when needed) and update the `client.md` header; a Team change writes no `decision-log.md` row. Otherwise the outgoing owner must no longer qualify, because the slug was removed from their assigned clients through `setup-user` or `remove-user` retired them. When the incoming owner does not hold the Owner Role, either have `setup-user` add it to their roles or plan step 7. Graduate only when the owner, derived as above, is exactly the incoming owner. While it is not, do not go on: stop, record step 1 as `pending`, and name what `setup-user` or `remove-user` still has to do. Never edit `system/users.md` here; point the operator to `setup-user`.
2. **Take over in-flight work.** In `process-runs.md`, set `Responsible` to the incoming owner's email and `Updated` to today on each `# In Flight` row whose `Responsible` is the outgoing owner's email. Leave rows held by a role slug or `Automation`, and never edit `# Completed`. Set the file header's `updated` to today and `updated_by` to the operator's email. Graduate when no In Flight row names the outgoing owner.
3. **Write the handover brief.** Below the ledger in `tmp/update-client-owner-<slug>.md`, write the overview `report-client-status` presents, the `decision-log.md` rows of the last 90 days, the client's open issues and the asks `remind` flags, the `# Contracted Products` in force (`None` when the client has no `contracted-products.md`), the in-flight runs with their stages, and the `# Client Handling Notes` of `client.md` as written (`None` when there are none). The brief stays in `tmp/` and is never committed. Graduate when the incoming owner says they have read it.
4. **Review every open issue.** Run `review-open-issues` in `review` mode for the slug with the incoming owner. Each open client issue ends with a Next Step that says who does what, set through `python3 scripts/client-issues.py update --client <slug> --number <n> --next-step "<who does what>"`, naming a role or an action and never a contact detail. Graduate when `client-issues.py list --client <slug>` shows no open issue without a Next Step.
5. **Draft the client notice.** Following the `gmail` record in `system/external-systems.md`, draft one email in the client's existing Gmail thread, filed under the client's own Gmail label, introducing the incoming owner by name and work email only, with no other contact detail, and saying what continues unchanged. It never draws on `# Client Handling Notes`, which are internal only. Never send it: a person approves and sends it. When `gmail` is `Retired`, write the draft text into the brief instead. Record in the ledger where the draft is. Graduate when the draft exists. It ends with the booking footer from the `gmail` record, with the sender's own links; when it offers a meeting, it follows that record's meeting-length rule and tells the user the length chosen.
6. **Confirm external access.** For each external system in `system/external-systems.md` that is not `Retired` and whose Coordination Guidance gives each client its own space (the client's internal Slack channel and Slack Connect channel, its Drive folder, its Gmail label), ask the operator to confirm that the incoming owner has access and that the outgoing owner's access is handled. Record `confirmed`, `not applicable`, or `pending` for each. Never grant or remove access, and never ask for or write a credential. Graduate when no item is `pending`.
7. **Change the Owner Role, if wanted.** Ask whether the client's Owner Role should change. If not, mark the step `skipped`. If so, the new role must be an allowed Owner Role: an `Active` role named in the `roles` front matter of both this skill and `update-client-engagement` (`formats/clients/client.md`). Edit `## Owner Role` in `client.md`, append one `decision-log.md` row with the next `#`, Area `Client`, and Source `operator`, naming roles and never a person (never reuse or reword an earlier row), and relabel each open client issue labelled with the old role through `python3 scripts/client-issues.py update --client <slug> --number <n> --role <new-role>`. A new Owner Role makes `check.py` re-derive the owner, so the incoming owner must hold the new role, and the `## Team` row moves to the new role (remove the old role's row unless the operator keeps it as an ordinary Team row); otherwise step 1 no longer holds. Graduate when `check.py <slug>` shows exactly one owner for the new role. A role that stays the same writes no decision row.

Then run `python3 scripts/check.py <slug>`, fix every error, and report each step's state and evidence.

## Writes

- `clients/<slug>/process-runs.md` (step 2), `client.md` `## Team` (steps 1 and 7), and `client.md` `## Owner Role` and `decision-log.md` (step 7 only).
- Client issue Next Steps and role labels in GitHub, only through `scripts/client-issues.py`.
- One Gmail draft, never sent.
- `tmp/update-client-owner-<slug>.md`.

## Stops when

Every step is `done` (step 7 may be `skipped`) and `python3 scripts/check.py <slug>` passes with zero errors. Or step 1 is still waiting on `setup-user` or `remove-user`, or the work layer is `Disabled`, and the ledger records where to resume.

## Never

- Never send the client notice; it stays a draft until a person approves and sends it.
- Never write a staff member's name into the client folder, or an email anywhere there but an In Flight `Responsible` cell, which `formats/clients/process-runs.md` permits, and a `## Team` row in `client.md`, which `formats/clients/client.md` permits; the Owner Role stays a role slug.
- Never commit the brief; it stays in `tmp/`.
- Never use `# Client Handling Notes` from `client.md` in anything the client sees; the notes are internal only.
- Never make a staffing decision or edit `system/users.md`; who owns the client is the operator's call, made through `setup-user` or `remove-user`.
- Never add an owner column, a person's name, or a contact detail to a client issue; issues are routed by `role:<slug>` labels.
- Never grant or remove access in an external system, ask for a credential, or store one.
- Never report the handover done while a step is `pending`.
- Never read, cite, or compare another client's folder or issues.
