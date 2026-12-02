---
name: review-open-issues
description: Walk one client's open issues (the Open queue of open-items.md) one at a time, recommend a resolution from the client folder, and record accepted decisions.
roles: customer-success-manager
summary: Walk one client's open issues one at a time, recommend a resolution, and record each accepted decision.
---

# review-open-issues

## When to use

Use this skill before or during a client meeting to resolve rows in the `# Open` table of `clients/<slug>/open-items.md`. It does not touch the `# In Flight` queue; `report-client-status` reports it and `find-next-steps` advances it. Each accepted resolution is written into the target document in the same change, and into that client's decision log when it passes the significance test in `formats/clients/decision-log.md`.

## Boundaries

- **Entry.** `clients/<slug>/` exists, and `open-items.md` and `decision-log.md` were created by `setup-client`.
- **Graduation.** The operator has accepted or deferred each issue that was presented. Every accepted issue has its answer in the target document and, when it passes the significance test, one new decision-log row. `python3 scripts/check.py <slug>` passes with zero errors.
- **Resolved.** The presented issues are closed and the decision log holds them.
- **Deferred.** An issue stays on `# Open` with the next step the operator stated.
- **No open issues.** `# Open` is `None`. Stop immediately.
- **Unknown client.** The slug is not a folder under `clients/`. Stop and ask the operator to pick a listed slug.
- Closing an issue writes the target document, and the decision log when the answer is significant, in the same change.
- Client work reads only this client's slug in the users' `## Assigned Clients` in `system/users.md`.

## Inputs

- A client slug. If omitted, list the folders under `clients/` and ask the operator to pick one. Never guess.
- The operator's accept, revise, or defer decision for each issue presented.
- Operator email address, asked once if it is not known.

## Reads

- `formats/clients/open-items.md`, `formats/clients/decision-log.md`, and `formats/clients/client.md`.
- `clients/<slug>/open-items.md`, `clients/<slug>/decision-log.md`, `clients/<slug>/client.md`, and the other files in that client folder.
- `system/users.md` entries assigned to this client slug, plus the named users and roles. Do not read other client slugs from user records.

## Procedure

1. **Resolve the slug.** If `clients/<slug>/` does not exist, stop and list the available slugs.
2. **Read the open list.** If `# Open` is `None`, stop and say there is nothing to review.
3. **Present one issue.** For the next `# Open` row, quote the issue and its `Next Step`. Recommend a resolution only from facts already in this client folder or from a user assigned to this client. Cite the heading or section used. If the folder does not support a recommendation, say so and ask the operator. Do not invent a fact to fill the gap.
4. **On accept or a revised answer.** Write the answer into the document named by `Area`. Apply the significance test in `formats/clients/decision-log.md`: record a decision only if it changes a document's structure or a rule, or would plausibly change how a future question is answered. Move the issue row to `# Closed` with today's date. If the answer is significant, the `Resolution` names the section written and the new decision-log row, and you append one `# Decisions` row with the same `Area`, the decision, and `Source` of `open-items #<id>`. If it is not, append no row and start the `Resolution` with `No decision recorded:` and a short reason. Update `updated` and `updated_by` on each file. Run `python3 scripts/check.py <slug>`.
5. **On defer.** Leave the row on `# Open`. Change `Next Step` only to the next step the operator stated.
6. **Continue** until the operator stops or no open rows remain. Then run `python3 scripts/check.py`.

## Writes

- `clients/<slug>/open-items.md` (its `# Open` and `# Closed` tables only).
- The client document named by `Area` when an issue is accepted.
- `clients/<slug>/decision-log.md` when an accepted issue passes the significance test.

## Stops when

The operator has accepted or deferred each presented issue, or `# Open` is `None`. Every accepted issue has its answer in the target document and at most one new decision-log source. `python3 scripts/check.py <slug>` passes with zero errors.

## Never

- Never guess the client slug.
- Never invent a client fact, metric, or commercial term.
- Never close an issue without the target write in the same change, and the decision-log row when the answer is significant, or a `No decision recorded:` resolution when it is not.
- Never delete or reword a closed issue or an existing decision.
- Never read or mention another client's assigned users or folder.
