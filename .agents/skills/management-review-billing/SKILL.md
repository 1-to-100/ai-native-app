---
name: management-review-billing
description: Run the monthly Billing Review management process for the coming month, reading each client folder in its own pass, draft the result for finance as an unsent Gmail draft to the Billing Email and a private Claude artifact with no amount, and log the completion in system/management-checklist.md.
roles: customer-success-manager
group: management
summary: Draft the monthly Billing Review for finance, client by client and with no amounts, then log the completion in the management checklist.
schedule:
  - mode: review
    cadence: Monthly
    action: Remind
    owner: customer-success-manager
---

# management-review-billing

## When to use

Use this skill when `python3 scripts/management-checklist.py` shows the Billing Review as due, or when the owner wants it run now, such as after a late change order, pause, or exit. It completes both tasks of the Billing Review process in `process/management.md` in its `review` mode, and its monthly reminder is the `schedule` entry in this skill's front matter (mode `review`, action `Remind`, owner `customer-success-manager`), which `setup-my-account` schedules for each user who holds that role; the review needs the owner, so it is never run unattended. The review tells finance which contracted lines start, continue, stop, or change in the coming month, which fee changes were recorded, which auto-renewals have a notice deadline coming up, and which pauses and exits affect billing. In `practice` mode it runs over the fictional practice folders for training.

## Boundaries

- **Modes.** `review` (the default) covers every client folder in `clients/` except practice folders, drafts to finance, and logs the completion. `practice` covers only the `practice-` folders, writes its result only to `tmp/management-review-billing-practice-<period>.md`, drafts nothing, publishes nothing, and logs nothing.
- **Entry.** The working tree is clean, the review is due for the period or the owner asked for it, and the Billing Email in `system/organization.md` is not `None`.
- **Period.** The period is the month the review is run in (`YYYY-MM`). The review covers the coming month: its first day through its last day.
- **Graduation.** Every exception has a recorded resolution, the owner confirmed the content, one unsent Gmail draft to the Billing Email and one private Claude artifact hold the same content, one new row is in `system/management-checklist.md`, and `python3 scripts/check.py` passes.
- **Already completed.** The checklist already shows the period as completed. Say so and ask whether to run a repeat review, such as after a late change. A repeat is a new row, never an edit.
- **No Billing Email.** The Billing Email is `None`. Stop; it is filled through `update-legal-documents` or `setup-application` first.
- **Internal folder.** A folder whose `client.md` `## Account Type` is `Internal` gets the single line "Internal, not billed", and nothing else of it is read or listed.
- **Exception.** Anything the records leave unclear for billing: a line with a `None` Starts, Ends, or Bills From date it needs, an `On Confirmation` line whose start was announced but not recorded, a fee change the owner mentions that has no `Fee change:` row or signed change order, or a pause or exit with no billing note drafted. Each is resolved now on the record, opened as a client issue for that client through `scripts/client-issues.py`, or accepted with the owner's word. None is skipped, and none is listed to finance as a change.
- **Client isolation.** Each client is read from its own folder in its own pass, and its own `client:<slug>` issues only. Clients appear in client-name order and are never compared, ranked, scored, or totalled across clients.
- Never write an amount, price, quantity times a price, total, payment detail, or invoice number anywhere: not in the draft, the artifact, the working file, a client issue, or the repository. Finance bills from the signed order forms and the written agreements the review names.

## Inputs

- The mode (`review` or `practice`) and the period (defaults to the current period from `scripts/management-checklist.py`).
- The owner's decision for each exception.
- The owner's confirmation of the content before the draft and artifact are made, and that the review is complete.
- Operator email address, asked once if it is not known.

## Reads

- `process/management.md`, `formats/system/management-checklist.md`, `system/management-checklist.md`, and the output of `python3 scripts/management-checklist.py`.
- `system/organization.md` (the Billing Email) and the `gmail` record in `system/external-systems.md`.
- `formats/clients/client.md`, `formats/clients/contracted-products.md`, and `formats/clients/decision-log.md`.
- For each client folder, one at a time: `client.md`, `contracted-products.md` when it exists, and `decision-log.md`; and the `client.md` and `ARCHIVED.md` of each folder in `archive/` archived in the review month or the month before.
- Each client's open issues, through `python3 scripts/client-issues.py list --client <slug>`, only to avoid opening a second issue for an exception.

## Procedure

1. **Confirm it is due.** Run `python3 scripts/management-checklist.py` and read the status of Billing Review. Read the Billing Email; stop if it is `None`. Set the coming month from the period.
2. **Read each client in its own pass.** List the folders in `clients/` (only the `practice-` ones in `practice` mode, none of them otherwise) and the folders in `archive/` archived in the review month or the month before, and take them in client-name order. For each, read only that folder and build its section:
   - **Internal.** When `## Account Type` is `Internal`, the section is the client's name and "Internal, not billed". Go to the next folder.
   - **Starts.** Each line of `# Contracted Products` whose billing begins in the coming month: Bills From `Starts` with Starts in the month, or a Bills From date in the month. Give Product (or Specification when Product is `None`), the Source order form, Starts, Bills From, and Ends.
   - **Not yet billable.** Each line whose Bills From is `On Confirmation` and that has no `Billing starts` row in `decision-log.md` naming its Source and line: listed as not yet billable, with its Starts. A line with such a row is a start in the month that row's date falls in, and continues after it.
   - **Continues.** Each line already billable before the coming month that is still in force on its first day.
   - **Stops.** Each line whose Ends falls in the coming month and whose Renewal is `Manual Renewal` or `Does Not Renew`, and each row of `# Ended Products` whose Ended falls in the review month or the coming month, with Ended By.
   - **Changes.** Each line a signed form replaced or cancelled in the review month or the coming month, shown as the ended line and its replacing line by Source; each `Fee change:` row dated in the review month, by its decision number and words; and each `Third-party cost approved:` row dated in the review month.
   - **Renewal notices coming up.** Each `Auto-Renew` line whose notice deadline (Ends minus Notice Days) falls between today and the last day of the coming month, with Ends and the deadline.
   - **Pause and exit.** A `# Pause` in force or starting or resuming in the coming month, with Started, Resumes, and its Billing position; a `# Exit`, with Contract End and Last Day of Service, and each line it ends.
   - **Exceptions.** Anything the Boundaries call an exception, noted against this client only.
   A section with nothing to list says "No billing change in <coming month>". Write no amount and no Unit Price.
3. **Resolve each exception.** Present each one with the client it belongs to, recommend a fix on the record (through the skill that owns that record, such as `update-contracted-products`), a client issue, or acceptance, and wait for the owner's decision. Open an issue only when none already covers it: `python3 scripts/client-issues.py open --client <slug> --kind Gap --area "Contracted Products" --summary "<line and what is unclear>" --issue "<what the record does not say for billing>" --next-step "<who does what>"`, with no amount. Note each decision.
4. **Write the working file.** Write the sections and the exceptions with their resolutions to `tmp/management-review-billing-<period>.md` (in `practice` mode, `tmp/management-review-billing-practice-<period>.md`). Present it and ask the owner to confirm the content. Stop and wait. In `practice` mode, stop here: report the file and change nothing else.
5. **Draft for finance.** Draft one email in Gmail, never sent, addressed to the Billing Email, with the subject `Billing Review <coming month>` and the confirmed content: an opening line saying it covers the coming month and holds no amounts, then one section per client in client-name order. It is internal, so it carries no booking footer and is filed under no client's label. It names no client handling note and quotes no client message.
6. **Publish the artifact.** Publish the same content as one private Claude artifact titled `Billing Review <coming month>`, created private and never shared by this skill. Put its link in the draft's last line when the draft is made after it, or tell the owner both locations.
7. **Record completion.** Ask the owner to confirm the review is complete. Then append one row to `# Completions` in `system/management-checklist.md` with the next unused `#`, `Billing Review`, the period, today's date, the operator email, and `None` for `Report` (the review lives in Gmail and the artifact). Update the file header.
8. **Verify.** Run `python3 scripts/check.py` until it exits 0, then run `python3 scripts/management-checklist.py` to show the period as completed. Report the draft's location, the artifact link, and each exception's resolution. A person reviews and sends the draft.

## Writes

- One unsent Gmail draft to the Billing Email and one private Claude artifact (not in `practice` mode).
- `system/management-checklist.md` (one appended row; not in `practice` mode).
- `tmp/management-review-billing-<period>.md`, or `tmp/management-review-billing-practice-<period>.md` in `practice` mode.
- `Gap` client issues only through `scripts/client-issues.py`, for an exception the owner chose to track.

## Stops when

The draft and artifact hold the confirmed review, the completion is logged, and `python3 scripts/check.py` passes; or, in `practice` mode, the working file is written; or the Billing Email is `None`, or the owner stops, and nothing is drafted or logged.

## Never

- Never write an amount, price, total, payment detail, or invoice number in the draft, the artifact, the working file, a client issue, or the repository.
- Never send the draft; a person sends it.
- Never list a fee change that is not on the record as a signed change order or a `Fee change:` decision row.
- Never list an `Internal` folder's lines, renewals, pauses, or exits; it is "Internal, not billed".
- Never compare, rank, score, or total clients, and never read one client's folder or issues while building another's section.
- Never edit a client folder; changes to a client's record go through the skill that owns it.
- Never use `# Client Handling Notes` in the draft or the artifact.
- Never edit or delete an earlier checklist row, and never log a completion while an exception has no recorded resolution.
