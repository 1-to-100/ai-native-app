# Format: clients/client (version 12)

## Purpose

The authoritative record for one client or primary business entity: who they are, and the business context every workflow for them is grounded in. It is the first file an agent reads in `clients/<slug>/`, and no other document in the folder restates its values.

## Location

`clients/<slug>/client.md`. The format identifier is `clients/client`.

## Header

The client header defined in `formats/README.md` with `format: clients/client`, `format_version: 12`, and `client` equal to the folder slug.

## Body

```markdown
# General Information
## Name
The client's public name, written as they use it.

## Organization
The company or organization name, or `None` when not applicable.

## Website
The client's primary website as a full `https://` URL, or `None` when they do not have one.

## Time Zone
The IANA time zone the client operates in, such as `America/New_York` or `America/Los_Angeles`.

## Engagement Started
The date the engagement began, written `YYYY-MM-DD`, or `None` if not yet started.

## Contact
The primary point of contact as exactly two bullets in this order: `- Name: ...` and `- Email: ...`.

## Owner Role
One Active role slug from `system/user-roles.md`: the role that owns this client account. It must be a role that can run the owner skills: one named in the `roles` front matter of both `.agents/skills/update-client-owner/SKILL.md` and `.agents/skills/update-client-engagement/SKILL.md`. `setup-client` proposes `customer-success-manager` by default; that role is not required to exist (the application may rename or retire it).

## Team
`None`, or a table `| Role | User |` naming who serves this client in a role: at most one row per role, each Role an `Active` role slug from `system/user-roles.md` and each User the `#` heading (email address) of an `Active` user in `system/users.md` who holds that role and whose `## Assigned Clients` names this client. Optional: no role requires a row. A practice client's Team is always `None`.

## Engagement Status
A Display Name from Engagement Statuses: `Active`, or `Paused` while a recorded pause is in force. `setup-client` writes `Active`.

## Account Type
A Display Name from Account Types: `Client` for a client the organization bills, or `Internal` for the organization's own internal work run as a client folder. `setup-client` writes `Client` unless the operator says the folder is internal.

# Business Overview
Who the client is, what they do, who they serve, and the goals of this engagement, grounded in their own words. Write `None` when not yet captured (with a matching open client issue in GitHub, `system/work-layer.md`).

# Business Problem
The core problem this client is solving or hired us to address, in their own terms. Write `None` when not yet captured.

# Solution
How the client or engagement addresses that problem. Write `None` when not yet captured.

# Pause
`None` unless the client is paused. While paused:

## Started
The `YYYY-MM-DD` date the pause began.

## Resumes
The `YYYY-MM-DD` date the pause ends, when the owner must decide to resume, extend, or exit.

## Stops
What stops during the pause, in plain words.

## Continues
What continues during the pause, in plain words, or `None`.

## Continuing Processes
One bullet per process in `process/` whose In Flight steps keep going during the pause, by its exact `# <Process Name>`, or `None`.

## Billing
A Display Name from Billing Positions. Never an amount.

## Stated Reason
The reason in the client's own words, or `No Reason Given`. Never an inferred reason.

## Decision
`decision #<n>`: the `decision-log.md` row that recorded the pause or its latest extension.

# Exit
`None` unless the client is exiting. When exiting:

## Initiated By
A Display Name from Exit Initiators.

## Stated Reason
A Display Name from Exit Reasons, as the client stated it. Never an inferred reason.

## Reason Detail
The client's own words when the Stated Reason is `Other (as stated)`, otherwise `None`.

## Contract End
The `YYYY-MM-DD` date the contract ends, or `None`.

## Last Day of Service
The `YYYY-MM-DD` real last day work was delivered.

## Decision
`decision #<n>`: the `decision-log.md` row that recorded the exit.

# Notes
Approval rules, exclusions, and anything negotiated for this client that does not belong in another section, or in `contracted-products.md`. Write `None` when there is nothing to record.

# Client Handling Notes
Internal notes on how to work with this client, such as when they answer or who really approves. `None`, or one bullet per note: `- <Role Display Name>, YYYY-MM-DD: <note>`, optionally ending ` (Source: <where it was learned>)`, such as `- Customer Success Manager, 2026-12-18: Replies fastest early in the week. (Source: onboarding call)`.
```

## Rules

- `client.md` is the single authority for client identity inside `clients/<slug>/`. What the client is owed, and when, lives in `contracted-products.md`, translated from the signed order form PDFs in `order-forms/`.
- Contact details appear only here, never in other documents.
- `## Owner Role` holds a role slug, never a person's name or email. No staff member is named in the client folder except in `## Team`, which names users only by their `system/users.md` email heading and nothing else about them.
- The account owner is the user in the `## Team` row for the Owner Role when there is one; otherwise it is derived: the one `Active` user in `system/users.md` whose `## Assigned Clients` names this client and who holds the Owner Role anywhere in their `## Roles`. Two or more such users with no Team row is an error, resolved by naming one of them in `## Team`. The owner is the client's one point of ownership inside the organization, and the Owner Role is the default owning role of its client issues. The order of a user's roles never decides ownership.
- `## Team` complements, and never replaces, users' `## Assigned Clients` (the one source of client access) and `## Owner Role`. It is written by `setup-client` (none is allowed), `setup-user` when it assigns or unassigns a client, `update-client-owner` (the Owner Role row on a handover), and `remove-user` (the user's rows when their assigned clients are cleared). A Team change writes no `decision-log.md` row.
- `## Owner Role` is limited to the roles that can run the owner skills: an `Active` role in `system/user-roles.md` that appears in the `roles` front matter of both `update-client-owner` and `update-client-engagement` (`.agents/skills/<name>/SKILL.md`). The allowed set is derived from those two skills, never a fixed list, so a change to either skill's roles changes the allowed Owner Roles with it.
- Changing the Owner Role after onboarding is an edit to this field, to another allowed role, plus a `decision-log.md` row with Area `Client` and Source `operator`.
- Payment card or bank numbers must never appear in `client.md`.
- A pause or exit is recorded only through `update-client-engagement`. A pause never starts automatically. `# Pause` and `# Exit` never hold an amount, payment detail, or invoice number, and never a reason the client did not state.
- While `## Engagement Status` is `Paused`, `# Pause` is complete; while it is `Active`, `# Pause` is `None`. On resume, `# Pause` returns to `None`; the pause stays on record in its decision row and in Git history. A pause never moves the folder.
- An exit fills `# Exit`, then the folder is archived to `archive/<slug>/` with an `ARCHIVED.md` giving the date, the operator email, and the stated reason. Every concession offered to keep the client is a `decision-log.md` row before the exit is written.
- Any section left `None` during onboarding, other than `# Pause` and `# Exit` (which are `None` by design until a pause or exit), `# Client Handling Notes` (which is `None` until someone records a note), and `## Team` (which is optional), must have a matching open client issue in GitHub, opened through `scripts/client-issues.py` with Kind `Gap` and Area `Client`. `check.py` cannot see GitHub, so `setup-client` enforces this rule.
- `# Client Handling Notes` is internal only. A note is never used in anything the client sees (an email, a notice, an order form, a report export, or any other client deliverable), and it is never a client fact: anything factual learned is still written to the section or record it belongs in, and no other section is filled from a note. A GitHub client issue cites a note only in our own words.
- Each note opens with the writer's role Display Name from `system/user-roles.md` (an `Active` or `Retired` role) and the date it was written, never a person's name. A source is optional and kept when known. A note never holds a person's name, a contact detail, a credential, a payment detail, an amount, a pause or exit reason the client did not state, or anything about another client. Contact details still appear only in `## Contact`.
- The notes are carried into the handover brief when the account owner changes (`update-client-owner`). `setup-client` writes the section `None` and adds a note only from what the operator supplies.
- An `Internal` folder is treated as any client by every process, with these exceptions: it needs no signed order form; its lines in `contracted-products.md` carry Unit Price `0.00`, Source `Internal`, and Agreement `None` (`formats/clients/contracted-products.md`); the monthly Billing Review lists it only as "Internal, not billed"; and no renewal notice or billing note to finance is drafted for it. Changing the Account Type is an edit to this field plus a `decision-log.md` row with Area `Client` and Source `operator`.
- `setup-application` and `improve-process` may extend this format with domain-specific sections by bumping `format_version` and updating `scripts/check.py`.

## Vocabularies

Engagement Statuses:

| Display Name | Meaning |
| --- | --- |
| Active | The engagement is running. |
| Paused | A recorded pause is in force; see `# Pause`. |

Account Types:

| Display Name | Meaning |
| --- | --- |
| Client | A client the organization bills under its signed order forms. |
| Internal | The organization's own internal work run as a client folder; never billed. |

Billing Positions:

| Display Name | Meaning |
| --- | --- |
| Billing Paused | Billing stops for the pause. |
| Billing Continues | Billing continues through the pause. |
| Per Order Form | The signed order form governs billing during the pause. |

Exit Initiators:

| Display Name | Meaning |
| --- | --- |
| Client | The client ended the engagement. |
| Us | We ended the engagement. |

Exit Reasons:

| Display Name | Meaning |
| --- | --- |
| Budget | The client cited budget. |
| Results | The client cited results. |
| Changed Needs | The client's needs changed. |
| Moved In-House | The client moved the work in-house. |
| Service Concerns | The client cited concerns about the service. |
| Other (as stated) | Another reason, recorded in the client's words in `## Reason Detail`. |
| No Reason Given | The client gave no reason. |

Domain-specific vocabularies are added when `setup-application` customizes the repository.

## Checks

- Client header with `format: clients/client`, `format_version: 12`, and `client` matching the parent folder name.
- All eight `#` sections (`# General Information`, `# Business Overview`, `# Business Problem`, `# Solution`, `# Pause`, `# Exit`, `# Notes`, `# Client Handling Notes`) and their `##` subsections are present in exact order.
- `## Contact` holds two bullets (`- Name: ...` and `- Email: ...`) with a valid email address, or `None` when tracked as an open issue.
- `## Engagement Started` is `YYYY-MM-DD` or `None`.
- `## Owner Role` is the slug of an `Active` role in `system/user-roles.md` that appears in the `roles` front matter of both `update-client-owner` and `update-client-engagement`; otherwise an error names the allowed roles. When `## Team` has no row for it, exactly one `Active` user whose `## Assigned Clients` names this client holds that role: two or more is an error, and none is a warning naming the client (not for a practice client). The check reads only this client's slug in users' Assigned Clients.
- `## Team` is `None` or a `| Role | User |` table with at most one row per role; each Role is an `Active` role, and each User is a user heading in `system/users.md` that is `Active`, holds that role, and has this client in its `## Assigned Clients`. A practice client's Team is `None`.
- `## Account Type` is an Account Types Display Name.
- `## Engagement Status` is an Engagement Statuses Display Name. A `Paused` client has a `# Pause` with every field in order; an `Active` client has `# Pause` of `None`.
- In `# Pause`: `Started` and `Resumes` are dates with `Resumes` after `Started`, `Billing` is a Billing Positions Display Name, each `Continuing Processes` bullet names a process in `process/`, and `Decision` names an existing `decision-log.md` row.
- `# Exit` is `None` or has every field in order: `Initiated By` and `Stated Reason` are Display Names from their vocabularies, `Reason Detail` is not `None` exactly when the reason is `Other (as stated)`, `Contract End` is a date or `None`, `Last Day of Service` is a date, and `Decision` names an existing `decision-log.md` row.
- No card or bank number, and no currency amount, appears in `# Pause` or `# Exit`.
- `# Client Handling Notes` is `None` or a bullet list. Each bullet opens with the Display Name of a role in `system/user-roles.md`, a comma, a `YYYY-MM-DD` date not after today, a colon, and the note. No bullet holds an email address, a credential, a card or bank number, or a currency amount.
