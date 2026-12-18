---
name: update-client-engagement
description: Put a client's pause, resume, or exit on the record: pause under recorded terms that force a decision at the resume date, decide at that date, or exit with who initiated it, the client's stated reason from a fixed list, the real last day of service, and an archived folder.
roles: customer-success-manager, system-administrator
summary: Pause, resume, or exit one client, with the terms, the stated reason, and every save concession on the record.
---

# update-client-engagement

## When to use

The client's account owner runs this skill when a client agrees a pause, when a pause reaches its resume date (`find-next-steps` offers it then), or when a client is leaving. It has three modes: `pause`, `resume`, and `exit`. A pause never starts automatically: `report-client-status` and `client-issues.py remind` may flag that a dated notice is due for a long-overdue ask, but only the operator starts a pause.

## Boundaries

- **Entry.** The operator names the client slug and the mode. `clients/<slug>/` exists and `system/work-layer.md` is `Enabled`. `pause` needs the client `Active`; `resume` needs it `Paused`; `exit` accepts either.
- **Graduation.** The mode's record is complete in `client.md` and `decision-log.md`, its notice is a Gmail draft, and `python3 scripts/check.py <slug>` passes with zero errors. For `exit`, the folder is in `archive/<slug>/` and every step of the exit order is done.
- **Wrong state.** The client's `## Engagement Status` does not allow the mode. Stop and say which mode fits.
- **Exit waiting.** An exit step waits on the operator (users not yet unassigned through `setup-user`, or an external access item `pending`). Stop before archiving, record where it stands in `tmp/update-client-engagement-<slug>.md`, and resume there on the next run.
- One client per run. Never read, cite, or compare another client's folder or issues.
- **Billing note.** At a pause and at an exit, one more Gmail draft goes to finance: a new internal email, never sent, addressed to the Billing Email in `system/organization.md`, with the subject `Billing note: <client name> <pause | exit>`. For a pause it gives Started, Resumes, and the Billing position; for an exit, the Contract End and the Last Day of Service. It names each line of `# Contracted Products` affected by Product (or Specification when Product is `None`) and Source order form, and says the next Billing Review will list it. It holds no amount, price, payment detail, or invoice number, no client handling note, and no booking footer. No billing note is drafted for a folder whose `## Account Type` is `Internal`. When the Billing Email is `None`, say so and draft the note without an address for the operator to complete.
- **Drafts.** Every Gmail draft this skill writes to the client ends with the booking footer from the `gmail` record, with the sender's own links. A draft that offers a meeting follows that record's meeting-length rule and tells the user the length chosen.

## Inputs

- The client slug and the mode. If the slug is omitted, list the folders in `clients/` and ask; never guess.
- For `pause`: the start and resume dates, what stops, what continues, which processes keep running, the billing position, and the client's stated reason, in their words.
- For `resume`: resume, extend (with a new resume date), or exit.
- For `exit`: who initiated it, the client's stated reason and, for `Other (as stated)`, their words; the contract end and the real last day of service; every concession offered to keep the client.
- The operator's confirmation of each record, each draft, and each external access item.
- Operator email address, asked once if it is not known.

## Reads

- `clients/<slug>/client.md`, `process-runs.md`, `decision-log.md`, and `contracted-products.md` when it exists (only to say what the signed order form governs and which lines a billing note names; no amount is copied).
- `system/organization.md` (the Billing Email).
- `formats/clients/client.md`, `formats/clients/decision-log.md`, `formats/clients/process-runs.md`, and `formats/system/work-layer.md`.
- `system/users.md` (this client's slug only), `system/external-systems.md`, `archive/README.md`, and `clients/README.md`.
- This client's issues, through `python3 scripts/client-issues.py list --client <slug>` and `remind --client <slug>`.

## Procedure

### pause

1. **Collect the terms.** Ask for each `# Pause` field. The Stated Reason is the client's own words or `No Reason Given`; never infer one. Billing is `Billing Paused`, `Billing Continues`, or `Per Order Form`; never an amount. Continuing Processes names processes in `process/` whose In Flight steps keep going, or `None`. Open client issues always continue.
2. **Record the decision.** Append one `decision-log.md` row with the next `#`, today's date, Area `Client`, the pause and its resume date, and Source `operator`.
3. **Write the pause.** Set `## Engagement Status` to `Paused` and fill `# Pause`, with `## Decision` naming that row. Update the header.
4. **Draft the notice.** Following the `gmail` record, draft one email in the client's thread under its Gmail label confirming the pause terms and resume date. When the pause answers a long-overdue ask (`remind` shows `Notice`), the draft is that dated notice. Never send it.
5. **Draft the billing note.** Unless the folder is `Internal`, draft the billing note to finance (see **Billing note**) with the pause dates, the Billing position, and each line affected. Never send it.
6. **Verify.** Run `python3 scripts/check.py <slug>` and report the decision row and the draft.

### resume

1. **Show the pause.** Read `# Pause` and its decision row. From the `Resumes` date, ask the owner to decide: resume, extend, or exit.
2. **Resume.** Append a decision row (Area `Client`) recording the resume, set `## Engagement Status` to `Active`, and set `# Pause` to `None`. Draft a short Gmail notice confirming work restarts. Never send it.
3. **Extend.** Ask for the new resume date and any changed terms. Append a decision row (Area `Client`) recording the extension, then update `## Resumes` and `## Decision` (and any changed field). Draft a Gmail notice of the new date. Never send it.
4. **Exit.** Go to `exit`.
5. **Verify.** Run `python3 scripts/check.py <slug>`.

### exit

Run these steps in order and record each one's state in `tmp/update-client-engagement-<slug>.md`, so a stopped exit resumes where it left off.

1. **Record save concessions.** Ask what was offered to keep the client. Append one `decision-log.md` row per concession with Area `Contracted Products`, whether or not it was accepted. Name the concession (for example a discount, a credit, a free period, or a changed scope) and point to the signed order form for its terms; never write an amount, a payment detail, or an invoice number. A concession the client accepted in writing that changes a fee is written as a `Fee change:` row (`formats/clients/decision-log.md`); one not accepted, or agreed only verbally, changes no fee.
2. **Record the exit.** Append one decision row with Area `Client` recording the exit. Fill `# Exit` with who initiated it, the stated reason from the list exactly as the client stated it (`Other (as stated)` with their words in `## Reason Detail`, or `No Reason Given`), the contract end, the real last day of service, and `## Decision` naming that row. Never infer a reason. If the client was `Paused`, set `## Engagement Status` to `Active` and `# Pause` to `None` so the record is consistent.
3. **Complete in-flight runs.** Move each `# In Flight` row of `process-runs.md` to `# Completed` with its original `#` and `Opened`, `Completed` set to today, `Outcome` set to `Client Exited`, and a short status note.
4. **Close open client issues.** For each open issue from `client-issues.py list --client <slug>`, run `python3 scripts/client-issues.py close --client <slug> --number <n> --no-decision --resolution "Client exited <YYYY-MM-DD>; issue closed on archive"`. Never delete one. This must happen before the folder moves, because `client-issues.py` refuses a slug with no folder.
5. **Unassign users.** Have the operator remove the slug from every user's `## Assigned Clients` through `setup-user`. Wait until no user names it; `check.py` errors on a slug with no folder.
6. **Confirm external spaces.** For each external system in `system/external-systems.md` that is not `Retired` and gives each client its own space, ask the operator to confirm: the client's internal Slack channel and its Slack Connect channel archived; its Drive folder and Gmail label kept, with access removed. Record `confirmed`, `not applicable`, or `pending` for each. Never act in Slack, Drive, or Gmail yourself.
7. **Draft the exit notice and the billing note.** Draft one Gmail email in the client's thread confirming the last day of service, and, unless the folder is `Internal`, the billing note to finance (see **Billing note**) with the Contract End, the Last Day of Service, and each line affected. Never send either.
8. **Archive.** Run `python3 scripts/check.py <slug>`. Then move `clients/<slug>/` to `archive/<slug>/` with `git mv`, write `archive/<slug>/ARCHIVED.md` with one line giving the date, the operator email, and the stated reason, add a row to `archive/README.md`, and set the client's status in `clients/README.md` to `Archived`. Run `python3 scripts/check.py` and fix every error. When the work layer sync runs next, `sync-github.py` closes the client's mirrored run issues.

## Writes

- `clients/<slug>/client.md`, `decision-log.md`, and `process-runs.md`.
- Client issue closures in GitHub, only through `scripts/client-issues.py`.
- Gmail drafts, never sent: notices to the client and, at a pause or exit, a billing note to the Billing Email.
- On exit: `archive/<slug>/` (moved), `archive/<slug>/ARCHIVED.md`, `archive/README.md`, and `clients/README.md`.
- `tmp/update-client-engagement-<slug>.md`.

## Stops when

The mode's record and decision rows are written, its notice is drafted, and `python3 scripts/check.py` passes with zero errors; for `exit`, the folder is archived. Or the client's state does not allow the mode, or an exit step waits on the operator, with the state recorded for the next run.

## Never

- Never start a pause automatically.
- Never record a reason the client did not state, and never infer one.
- Never write an amount, a payment detail, or an invoice number into `# Pause`, `# Exit`, or a decision row.
- Never send a notice or a billing note; every one is a Gmail draft a person approves and sends.
- Never put an amount, price, payment detail, or invoice number in a billing note, and never draft one for an `Internal` folder.
- Never use `# Client Handling Notes` from `client.md` in anything the client sees; the notes are internal only.
- Never act in Slack, Drive, or Gmail beyond drafting; the operator confirms access changes.
- Never move a paused client's folder; only an exit archives.
- Never delete a client issue, a decision row, or a client folder.
- Never read, cite, or compare another client's folder or issues.
