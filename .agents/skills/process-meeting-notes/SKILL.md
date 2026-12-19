---
name: process-meeting-notes
description: After a client or external call, find the meeting on the user's Google Calendar, read its Meet transcript (or the Meet notes, or a pasted transcript), draft an organized follow-up in the existing Gmail thread, and route what was decided or asked to the client's issues and decision log.
roles: system-administrator, sales, customer-success-manager, onboarding
summary: Turn a finished call's transcript into an unsent Gmail follow-up and route its decisions and asks to the client's records.
---

# process-meeting-notes

## When to use

Use this skill after any call with someone outside the organization, whether with an assigned client, a prospect, a partner, or a vendor. It drafts the follow-up and makes sure what was decided or asked does not live only in the transcript: Google Meet guidance says a decision that exists only in a transcript does not exist. It runs on demand. For a call with an assigned client, it hands the asks, gaps, and client issues to `review-open-issues` in `log` mode and proposes decision rows. A call with no client gets only the follow-up draft.

## Boundaries

- **Entry.** The user names a meeting, or asks for their latest completed call with an external attendee. The meeting is on the user's own Google Calendar.
- **Graduation.** The user confirmed the meeting, a follow-up draft is in Gmail, never sent, and for an assigned client every routed item is handed to `review-open-issues` `log` or recorded as a decision row the user confirmed. `python3 scripts/check.py <slug>` passes when a client file changed.
- **No transcript.** The meeting has no Meet transcript. Use the Meet (Gemini) notes and mark every point drawn from them as notes, not the attendees' words. When there are neither, ask the user to paste a transcript or their notes. Without one, stop.
- **No client.** None of the user's assigned clients matches the call (a prospect, partner, vendor, or a client the user is not assigned). Draft the follow-up only, and route nothing. Client folders outside the user's `## Assigned Clients` are never searched.
- **Not a Customer Success Manager or Onboarding Specialist.** `review-open-issues` belongs to the `customer-success-manager` and `onboarding` roles. When the user holds neither, list the routed asks, gaps, and issues in the report with the transcript link, and name the `Active` Customer Success Manager assigned to the client in `system/users.md` (the account owner when that is their role) to run `review-open-issues` `log` with them. Open nothing yourself. Decision rows the user confirms are still written.
- **Work layer disabled.** `system/work-layer.md` is `Disabled`. Draft the follow-up and propose decision rows, but hand nothing to `review-open-issues`; say why.
- **Stopped.** The user does not confirm the meeting or the draft text. Nothing is drafted in Gmail or routed.
- One meeting per run.

## Inputs

- The meeting: named by the user, or the latest completed call with an external attendee on the user's calendar.
- A pasted transcript or notes, only when the meeting has neither a transcript nor Meet notes.
- The user's confirmation of the meeting, the follow-up draft, and each routed item.
- Operator email address, asked once if it is not known.

## Reads

- The user's own Google Calendar, for the meeting and its attendees.
- The meeting's Meet transcript Google Doc, or its Meet (Gemini) notes, read in place and never copied into the repository.
- The existing Gmail thread with the external attendees, to reply in it.
- `system/users.md` for the user's `## Assigned Clients`, and `clients/<slug>/client.md` and `clients/<slug>/decision-log.md` for an assigned client the call matches.
- `formats/clients/decision-log.md` (the significance test and the Areas) and the `google-calendar`, `google-meet`, and `gmail` records in `system/external-systems.md`.

## Procedure

1. **Find the meeting.** Read the user's calendar for the meeting they named, or the latest completed event with an attendee outside the organization's domain. Show it in one line: title, date and time, and external attendees. Wait for the user's confirmation.
2. **Match the client.** Match the external attendees' domain or names against `clients/<slug>/client.md` for each slug in the user's `## Assigned Clients` only. One match is the call's client. More than one match: ask the user which one; one run serves one client. No match is **No client**. A match outside the user's assigned clients is never searched for.
3. **Read the record of the call.** Open the Meet transcript linked from the event or its Drive folder. Without one, open the Meet notes and mark the points drawn from them as notes. Without either, ask for a paste. Never copy the transcript or notes into the repository; keep the link.
4. **Draft the follow-up.** Compose one reply for the existing Gmail thread with the external attendees, or a new message to them when there is none. File it under the client's own Gmail label when the call has a client. It is a draft, never sent. Its parts, in order:
   - a one-line opener thanking them for the call;
   - **What we heard**: the attendees' points, in their own terms;
   - **Where we landed**: what was agreed;
   - **Next steps**: each with an owner and a date, from the call or proposed and marked as proposed;
   - the close and the user's sign-off, then the booking footer from the `gmail` record with the user's own links. When Next steps proposes a meeting, follow that record's meeting-length rule and tell the user the length chosen.
   It holds no other client's data and no payment card or bank number. Show the text and revise until the user confirms it, then save it as a Gmail draft.
5. **Route the outcomes (assigned client only).** List each ask the client made of us, each thing we need from them, each gap in the client's records, each issue raised, and each warning sign that the client may leave (a missed meeting, a remark about cost, a request for the contract or a data export, a change of people on their side). Hand them together to `review-open-issues` in `log` mode, with the client slug and the transcript or notes link (never their text). That mode proposes each as a `Gap`, `Client Issue`, `Client Ask`, or `Risk` (with its Signal) and opens it on the user's confirmation. Ask, gap, and issue text never holds a contact detail. For each decision the call made, apply the significance test in `formats/clients/decision-log.md`. Propose a row for those that pass, in the format's columns: the next `#`, `Date` the call's date, `Area` a Display Name from its Areas, `Decision` what was decided, and `Source` `operator` (a decision made on a call closes no client issue). Append each row the user confirms, setting `updated` and `updated_by`. Then run `python3 scripts/check.py <slug>`.
6. **Report.** Give the draft's location in Gmail, the issues `review-open-issues` opened, the decision rows written, and the transcript or notes link. Say whether the record came from a transcript, notes, or a paste.

## Writes

- One Gmail draft, never sent.
- For an assigned client: rows in `clients/<slug>/decision-log.md` the user confirmed, and client issues (with any unsent `Client Ask` drafts) through `review-open-issues` `log`.

## Stops when

The follow-up draft is in Gmail and, for an assigned client, every outcome is routed or declined and `python3 scripts/check.py <slug>` passes. Or the user does not confirm the meeting or draft, or there is no record of the call, with nothing drafted or routed.

## Never

- Never send the follow-up or any email.
- Never use `# Client Handling Notes` from `client.md` in anything the client sees; the notes are internal only.
- Never copy a transcript, notes, or recording into the repository; link them.
- Never read another user's calendar, or a client folder outside the user's `## Assigned Clients`.
- Never write a decision row that fails the significance test, and never open a client issue except through `review-open-issues` `log`.
- Never put a contact detail into a client issue, and never mix two clients in one draft or one run.
- Never present Meet notes as the attendees' own words.
