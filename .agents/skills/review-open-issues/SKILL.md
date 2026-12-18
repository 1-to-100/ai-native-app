---
name: review-open-issues
description: Log a client's material issues, asks, and risk signals as GitHub client issues, then walk its open client issues one at a time, recommend a resolution from the client folder, and record accepted decisions.
roles: customer-success-manager
group: customer-success-manager
summary: Log client issues, asks, and risks in GitHub, then walk them one at a time and record each accepted decision.
---

# review-open-issues

## When to use

Use this skill before or during a client meeting, or whenever a client raises something, we need something from them, or we see a warning sign that they may leave. A client's issues live only in GitHub, in the `Client Issues` project (`system/work-layer.md`), and this skill reaches them only through `scripts/client-issues.py`. It has two modes:

- **`review`** (the default) walks the client's open issues one at a time and closes each one the operator accepts. Each accepted resolution is written into the target document in the same change, and into the client's decision log when it passes the significance test in `formats/clients/decision-log.md`.
- **`log`** proposes one new `Gap`, `Client Issue`, `Client Ask`, or `Risk` from what the operator relays (a call, an email, a Slack thread, or the Google Meet notes of a client call) and opens it once the operator confirms.

It does not touch process runs: `report-client-status` reports them and `find-next-steps` advances them.

## Boundaries

- **Entry.** `clients/<slug>/` exists with `decision-log.md` created by `setup-client`, and `system/work-layer.md` is `Enabled` with its repository and `Client Issues Project` named.
- **Work layer disabled.** `system/work-layer.md` is `Disabled`. Stop and point the operator to `setup-application`; client issues cannot be opened or read.
- **Graduation.** In `review`, the operator has accepted or deferred each issue that was presented. Every accepted issue is closed with its Resolution comment, its answer is in the target document, and, when it passes the significance test, one new decision-log row cites it. In `log`, each proposed item is opened or declined. `python3 scripts/check.py <slug>` passes with zero errors.
- **Resolved.** The presented issues are closed and the decision log holds the significant ones.
- **Deferred.** An issue stays open with the next step the operator stated.
- **Declined.** In `log`, the operator chooses not to log an issue. Nothing is opened; a minor fix is simply done.
- **No open issues.** In `review`, `client-issues.py list` shows none. Stop immediately.
- **Unknown client.** The slug is not a folder under `clients/`. Stop and ask the operator to pick a listed slug.
- Closing an issue writes the target document, and the decision log when the answer is significant, in the same change.
- Client work reads only this client's slug in the users' `## Assigned Clients` in `system/users.md`, and lists issues only by `client:<slug>`. It never reads, cites, or copies another client's issues, though the `Client Issues` project shows them.
- Messages to the client (an ask and its one reminder) are Gmail drafts under the client's label, never sent by this skill.
- **Drafts.** Every Gmail draft to the client (an ask or its reminder) ends with the booking footer from the `gmail` record, with the sender's own links. A draft that offers a meeting follows that record's meeting-length rule and tells the user the length chosen.

## Inputs

- A client slug. If omitted, list the folders under `clients/` and ask the operator to pick one. Never guess.
- The mode: `review` (default) or `log`.
- In `review`, the operator's accept, revise, or defer decision for each issue presented. For a `Client Ask` that is due, whether it was answered or its default applies.
- In `log`, what the client raised, what we need from them, or the warning sign seen, in the operator's words or a link to the Google Meet notes of the call, and the operator's confirm or decline of each proposed item.
- Operator email address, asked once if it is not known.

## Reads

- `system/work-layer.md` and `formats/system/work-layer.md` (the Client Issue Shape, the kinds, the Risk Signals, and the materiality and Risk rules).
- `formats/clients/decision-log.md` (the significance test and the Areas) and `formats/clients/client.md`.
- `clients/<slug>/decision-log.md`, `clients/<slug>/client.md`, and the other files in that client folder.
- The client's issues, through `python3 scripts/client-issues.py list --client <slug>` (add `--state all` to see closed ones).
- `system/users.md` entries assigned to this client slug, plus the named users and roles. Do not read other client slugs from user records.

## Procedure

1. **Resolve the slug and the work layer.** If `clients/<slug>/` does not exist, stop and list the available slugs. If `system/work-layer.md` is `Disabled`, stop and point to `setup-application`.
2. **Choose the mode.** Use `log` when the operator brings something new from the client, and `review` otherwise.

### `review`

3. **Read the open list.** Run `python3 scripts/client-issues.py list --client <slug>`. If it lists none, stop and say there is nothing to review. Run `python3 scripts/client-issues.py remind --client <slug>` and take the asks it names first.
4. **Present one issue.** Quote its issue and `Next Step`, for a `Client Ask` its `Due` and `Default`, and for a `Risk` its `Signal` (when the operator says the Signal is wrong, correct it with `client-issues.py update --client <slug> --number <n> --signal "<Signal>"`). Recommend a resolution only from facts already in this client folder or from a user assigned to this client. Cite the heading or section used. If the folder does not support a recommendation, say so and ask the operator. Do not invent a fact to fill the gap.
5. **On a reminder due.** For an ask that `remind` marks `Remind`, draft the one reminder as a Gmail draft in the client's thread and label, restating what is needed, the due date, and the default. Do not send it. Record it with `client-issues.py update --client <slug> --number <n> --reminded <today>`.
6. **On accept or a revised answer.** Write the answer into the document its Area names. Apply the significance test in `formats/clients/decision-log.md`: record a decision only if it changes a document's structure or a rule, or would plausibly change how a future question is answered. If it is significant, append one `# Decisions` row with the same Area, the decision, and `Source` of `issue #<n>`, then close with `client-issues.py close --client <slug> --number <n> --resolution "<what was decided, the section written, and decision-log row N>"`. If it is not, append no row and close with `--no-decision` and a short reason. A `Client Ask` past its due date with no answer closes with `--default-applied` and the default as written; write that default into its target document as for any answer. Update `updated` and `updated_by` on each file written. Run `python3 scripts/check.py <slug>`.
   A `Risk` is accepted once the account owner has dealt with the sign: write any answer it produced into its target document as above, or, when it changed no document, close it with `--no-decision` and what the owner did.
7. **On defer.** Leave the issue open. Change its `Next Step` only to the next step the operator stated, with `client-issues.py update --client <slug> --number <n> --next-step "<step>"`.
8. **Continue** until the operator stops or no open issues remain. Then run `python3 scripts/check.py`.

### `log`

3. **Read what was raised.** Take the operator's account, or read the Google Meet notes the operator links (the summary, decisions, and action items). Never copy the client's message or the transcript into an issue; link the notes in the `Next Step` instead.
4. **Apply the materiality rule.** For each item, say whether it is material: something that would be decided again, could cost the client or us, or the client expects an answer to. A minor fix is simply done and not logged. Propose one `Client Issue` per material issue, one `Gap` per missing or conflicting fact the call surfaced, one `Client Ask` per thing we need from the client, or one `Risk` per warning sign that the client may leave (raised by the client or not) with its one Signal from the Risk Signals (`Silence`, `Missed Meeting`, `Cost Remark`, `Contract or Export Request`, `Staffing Change`, `Other`), each with its Area, owning role (the client's `## Owner Role` unless another role owns it), a one-line summary, the issue, the next step, and for an ask a due date and the default that applies if it is not answered by then.
5. **Confirm each.** Stop and wait for the operator to confirm, revise, or decline each proposed item. A declined item is not opened.
6. **Open each confirmed item.** Run `python3 scripts/client-issues.py open --client <slug> --kind "<Kind>" --area "<Area>" --summary "<summary>" --issue "<issue>" --next-step "<next step>"`, adding `--due <YYYY-MM-DD> --default "<default>"` for a `Client Ask`, or `--signal "<Signal>"` for a `Risk`. Report the issue number it prints. Leave out `--role` to use the client's Owner Role; pass `--role <slug>` only when another role owns the issue.
7. **Draft the ask.** For each `Client Ask` opened, draft a Gmail message under the client's label stating what is needed, why, the due date, and the default. Do not send it; a person approves and sends it.

## Writes

- Client issues in GitHub, only through `scripts/client-issues.py` (open, update, close).
- The client document named by an issue's Area when an issue is accepted.
- `clients/<slug>/decision-log.md` when an accepted issue passes the significance test.
- Gmail drafts for an ask and its one reminder, never sent.

## Stops when

In `review`, the operator has accepted or deferred each presented issue, or the client has no open issue. Every accepted issue is closed with a Resolution comment, has its answer in the target document, and has at most one decision-log row citing it. In `log`, every proposed item is opened or declined. Or the work layer is `Disabled`. `python3 scripts/check.py <slug>` passes with zero errors.

## Never

- Never guess the client slug.
- Never invent a client fact, metric, or commercial term.
- Never open, edit, or close a client issue except through `scripts/client-issues.py`, and never delete one.
- Never close an issue without the target write in the same change, and the decision-log row when the answer is significant, or a `No decision recorded:` resolution when it is not.
- Never put the text of a client's message, a transcript, a contact detail, or a credential into an issue, or an amount into a `Risk`.
- Never open a `Risk` without a warning sign the operator relayed, never give one a score, rating, or threshold, and never draft a client message about one.
- Never send an email; an ask and its reminder stay drafts.
- Never reword an existing decision.
- Never read, list, or mention another client's issues, assigned users, or folder.
