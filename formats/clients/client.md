# Format: clients/client (version 7)

## Purpose

The authoritative record for one client or primary business entity: who they are, and the business context every workflow for them is grounded in. It is the first file an agent reads in `clients/<slug>/`, and no other document in the folder restates its values.

## Location

`clients/<slug>/client.md`. The format identifier is `clients/client`.

## Header

The client header defined in `formats/README.md` with `format: clients/client`, `format_version: 7`, and `client` equal to the folder slug.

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
One Active role slug from `system/user-roles.md`: the role that owns this client account. `setup-client` proposes `customer-success-manager` by default; that role is not required to exist (the application may rename or retire it).

# Business Overview
Who the client is, what they do, who they serve, and the goals of this engagement, grounded in their own words. Write `None` when not yet captured (with a matching open client issue in GitHub, `system/work-layer.md`).

# Business Problem
The core problem this client is solving or hired us to address, in their own terms. Write `None` when not yet captured.

# Solution
How the client or engagement addresses that problem. Write `None` when not yet captured.

# Notes
Approval rules, exclusions, and anything negotiated for this client that does not belong in another section, or in `contracted-products.md`. Write `None` when there is nothing to record.
```

## Rules

- `client.md` is the single authority for client identity inside `clients/<slug>/`. What the client is owed, and when, lives in `contracted-products.md`, translated from the signed order form PDFs in `order-forms/`.
- Contact details appear only here, never in other documents.
- `## Owner Role` holds a role slug, never a person's name or email, so no staff member is named in the client folder. The account owner is derived, never written: the one `Active` user in `system/users.md` whose `## Assigned Clients` names this client and whose `## Primary Role` equals the Owner Role. The owner is the client's one point of ownership inside the organization, and the Owner Role is the default owning role of its client issues.
- Changing the Owner Role after onboarding is an edit to this field plus a `decision-log.md` row with Area `Client` and Source `operator`.
- Payment card or bank numbers must never appear in `client.md`.
- Any section left `None` during onboarding must have a matching open client issue in GitHub, opened through `scripts/client-issues.py` with Kind `Gap` and Area `Client`. `check.py` cannot see GitHub, so `setup-client` enforces this rule.
- `setup-application` and `improve-process` may extend this format with domain-specific sections by bumping `format_version` and updating `scripts/check.py`.

## Vocabularies

None in the base format. Domain-specific vocabularies are added when `setup-application` customizes the repository.

## Checks

- Client header with `format: clients/client`, `format_version: 7`, and `client` matching the parent folder name.
- All five `#` sections (`# General Information`, `# Business Overview`, `# Business Problem`, `# Solution`, `# Notes`) and their `##` subsections are present in exact order.
- `## Contact` holds two bullets (`- Name: ...` and `- Email: ...`) with a valid email address, or `None` when tracked as an open issue.
- `## Engagement Started` is `YYYY-MM-DD` or `None`.
- `## Owner Role` is the slug of an `Active` role in `system/user-roles.md`. Exactly one `Active` user whose `## Assigned Clients` names this client has that primary role: two or more is an error, and none is a warning naming the client. The check reads only this client's slug in users' Assigned Clients.
