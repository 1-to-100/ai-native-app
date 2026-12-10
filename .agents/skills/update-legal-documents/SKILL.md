---
name: update-legal-documents
description: Maintain the organization's standard legal document set in system/legal/ and its identity in system/organization.md: fill the organization details, make an operator-confirmed change to one or more documents, and approve documents on the operator's word.
roles: system-administrator
summary: Maintain the standard legal documents and the organization record: fill identity details, make confirmed changes, and approve documents.
---

# update-legal-documents

## When to use

Use this skill when the System Administrator wants to change anything in the standard legal document set (`system/legal/`, governed by `formats/system/legal-document.md`) or the organization record it draws on (`system/organization.md`, governed by `formats/system/organization.md`). This covers filling or correcting the operating entity's details, tailoring the wording of the Master Subscription Agreement or one of its policies, and approving documents for publication. The skill has one mode today, `edit`; publishing the set to the Trust Center arrives as its own mode with backlog item APP-0031.

The documents are a generic standard for any B2B SaaS operator, with bracketed placeholders that publishing fills from `system/organization.md`. They are not legal advice. The Guide recommends counsel review before publication; this skill never says a document is legally sufficient.

## Boundaries

- **Entry.** The operator is a System Administrator and names what to do: set organization details, change a document, or approve documents. `system/legal/README.md` and `system/organization.md` exist.
- **Graduation.** The confirmed change is written, every document whose text changed is `Draft`, every document the operator approved in so many words is `Approved`, and `python3 scripts/check.py` passes with zero errors.
- **Organization details.** Interview for each of the nine fields the operator wants to set, play back the record, and write it on confirmation. A field the operator does not know stays `None`.
- **Document change.** The operator states the change in their own words. Draft the exact edit, play back the before and after text of every changed passage, and write it on confirmation. Each changed document becomes `Draft`, even if it was `Approved`.
- **Approve.** The operator names the documents and says they are approved. Set each to `Approved`. Before approving, list any warning `check.py` reports for those documents; a document with an unresolved Trust Center reference or link cannot be approved, because the check then fails.
- **New placeholder.** A change needs an organization value that is not one of the nine fields. Stop: adding a field changes `formats/system/organization.md` and goes through `improve-process`.
- **Client fact.** The operator supplies a client name, a client's negotiated term, or a contact. Refuse to write it into `system/`: a client-specific term belongs on that client's order form.
- **Stopped.** The operator does not confirm a playback. Nothing is written for that change.
- One change set per run. Never edit the source templates the documents were ported from.

## Inputs

- The mode (`edit`) and what to do: organization details, a document change, or an approval.
- For organization details, the value of each field to set.
- For a document change, the change in the operator's words and the document or documents it applies to.
- For an approval, the documents to approve and the operator's explicit word.
- The operator's confirmation of each playback.
- Operator email address, asked once if it is not known.

## Reads

- `formats/system/legal-document.md` and `formats/system/organization.md`.
- `system/legal/README.md`, the documents in `system/legal/`, and `system/organization.md`.
- The output of `python3 scripts/check.py` for the legal documents.

## Procedure

1. **Check entry.** Confirm the operator's role is `system-administrator` in `system/users.md` (or that `system/users.md` holds no users yet). Read both formats, the registry, and `system/organization.md`.
2. **Organization details.** For each field the operator wants to set, ask for the value and propose a recommended one only when the repository already holds it. Check its shape against the format: Public Domain is a bare host, the four addresses are emails, Support Time Zone is an IANA name. Play back the whole `# Operating Entity` section and write it on confirmation.
3. **Document change.** Read every document the change touches, including the documents that cite the changed section, because the set cross-references itself by section number and by Trust Center address. Draft the edit so that every cross-reference still resolves. Use only the nine placeholders. Play back each changed passage before and after, name each document that becomes `Draft`, and write on confirmation. Set the registry Status of each changed document to `Draft`.
4. **Approve.** Run `python3 scripts/check.py` and show every finding for the named documents. Name each document to be approved, and set it to `Approved` only on the operator's explicit word. Approval records the operator's decision; it is not counsel review.
5. **Write and verify.** Set `updated` to today and `updated_by` to the operator email on every changed document and on `system/organization.md` when it changed. Run `python3 scripts/check.py` and fix every error. Report the documents changed, their statuses, and any warning left.

## Writes

- `system/organization.md`.
- The documents in `system/legal/` and their rows in `system/legal/README.md`.

## Stops when

The confirmed change is written, each changed document is `Draft`, each document the operator approved is `Approved`, and `python3 scripts/check.py` passes with zero errors. Or the operator stops, or the change needs a new placeholder, with nothing written for it.

## Never

- Never present a document, a change, or an approval as legal advice or as reviewed by counsel.
- Never approve a document without the operator's explicit word, and never leave an edited document `Approved`.
- Never delete a legal document. One that leaves the set is set to Publish `no` and kept.
- Never write a client name, client fact, contact, or negotiated term into `system/`.
- Never invent an organization value. A field the operator does not know stays `None`.
- Never use a bracketed placeholder other than the nine `system/organization` fields.
- Never edit the source templates the set was ported from.
- Never store a credential, password, or token.
