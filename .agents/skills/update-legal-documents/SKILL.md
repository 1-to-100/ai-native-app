---
name: update-legal-documents
description: Maintain the organization's standard legal document set in system/legal/ and its identity in system/organization.md, and publish the set and the product terms pages to the Trust Center on the organization's WordPress site. It fills the organization details, makes an operator-confirmed change, approves documents on the operator's word, or publishes a numbered release after the operator's explicit yes.
roles: system-administrator
group: system-administrator
summary: Maintain the legal documents and organization record, approve documents, and publish them and product terms to the WordPress Trust Center.
---

# update-legal-documents

## When to use

Use this skill when the System Administrator wants to change anything in the standard legal document set (`system/legal/`, governed by `formats/system/legal-document.md`) or the organization record it draws on (`system/organization.md`, governed by `formats/system/organization.md`). This covers filling or correcting the operating entity's details, tailoring the wording of the Master Subscription Agreement or one of its policies, and approving documents for publication. The skill has two modes: `edit` changes the repository, and `publish` publishes every `Approved` document with Publish `yes` as a numbered Trust Center release on the organization's WordPress site (the `# wordpress` record in `system/external-systems.md`).

The documents are a generic standard for any B2B SaaS operator, with bracketed placeholders that publishing fills from `system/organization.md`. They are not legal advice. The Guide recommends counsel review before publication; this skill never says a document is legally sufficient.

## Boundaries

- **Entry.** The operator is a System Administrator and names the mode. In `edit` the operator names what to do: set organization details, change a document, or approve documents. `system/legal/README.md` and `system/organization.md` exist. `publish` also needs `system/legal/publications.md` and, for the live run, the WordPress shared setup in `system/external-systems.md` done.
- **Graduation.** In `edit`: the confirmed change is written, every document whose text changed is `Draft`, every document the operator approved in so many words is `Approved`, and `python3 scripts/check.py` passes with zero errors. In `publish`: the Trust Center shows the current release and every product's terms page, `system/legal/publications.md` holds the new release row (when the run made one) and a current row for every published product, that file is committed, and `python3 scripts/check.py` passes.
- **Organization details.** Interview for each of the nine fields the operator wants to set, play back the record, and write it on confirmation. A field the operator does not know stays `None`.
- **Document change.** The operator states the change in their own words. Draft the exact edit, play back the before and after text of every changed passage, and write it on confirmation. Each changed document becomes `Draft`, even if it was `Approved`.
- **Approve.** The operator names the documents and says they are approved. Set each to `Approved`. Before approving, list any warning `check.py` reports for those documents; a document with an unresolved Trust Center reference or link cannot be approved, because the check then fails.
- **New placeholder.** A change needs an organization value that is not one of the nine fields. Stop: adding a field changes `formats/system/organization.md` and goes through `improve-process`.
- **Client fact.** The operator supplies a client name, a client's negotiated term, or a contact. Refuse to write it into `system/`: a client-specific term belongs on that client's order form.
- **Release or not.** The script decides and names the reason: a run makes release N+1 only when a published document, its row in `system/legal/README.md` (any column but Status), or `system/organization.md` changed since the last release's commit, or when there is no release yet. Otherwise it makes no release and updates only the current pages and the product pages. The Guide and product terms are not versioned and never make a release. A run where nothing changed rewrites the current pages with the same content and leaves `system/legal/publications.md` unchanged, so there is nothing to commit.
- **Publish refused.** The dry run reports a `Draft` document with Publish `yes`, a `None` organization value a document needs, or (live run) uncommitted changes in `system/legal/`, `system/organization.md`, `system/products/`, or `archive/products/`. Stop, say what is missing, and offer `edit` mode (or a commit) to fix it.
- **No yes.** The operator does not say yes to the publish playback in so many words. A yes given before the playback, for another run, or in an ambiguous reply does not count. Publish nothing and write no log row.
- **Partial failure.** The live run fails after creating some pages. Stop and report the pages the script lists as written. Never delete or edit a release page to clean up, and write no row: the run is incomplete and not logged. A rerun refuses while the `vN` page exists, so the System Administrator decides on the site what to do with the incomplete release before anyone publishes again.
- **Release exists.** The site already has the release number the run would create. Stop: a published release is never changed. Report the mismatch between the site and `system/legal/publications.md` to the operator.
- **No credentials.** `WORDPRESS_SITE`, `WORDPRESS_USER`, or `WORDPRESS_APP_PASSWORD` is not set in the operator's environment. Stop and point to the `# wordpress` System Administration steps. Never ask the operator to paste the Application Password into the chat.
- **Stopped.** The operator does not confirm a playback. Nothing is written for that change.
- One change set per run. Never edit the source templates the documents were ported from.

## Inputs

- The mode (`edit` or `publish`). In `edit`, what to do: organization details, a document change, or an approval.
- For organization details, the value of each field to set.
- For a document change, the change in the operator's words and the document or documents it applies to.
- For an approval, the documents to approve and the operator's explicit word.
- In `publish`, the operator's explicit yes to the playback of that run, and the WordPress site and credentials already set in the operator's own environment.
- The operator's confirmation of each playback.
- Operator email address, asked once if it is not known.

## Reads

- `formats/system/legal-document.md` and `formats/system/organization.md`.
- `system/legal/README.md`, the documents in `system/legal/`, and `system/organization.md`.
- The output of `python3 scripts/check.py` for the legal documents.
- In `publish`: `formats/system/legal-publications.md`, `system/legal/publications.md`, the product files in `system/products/` and `archive/products/` (only their Name, Description, Deliverables, Client Responsibilities, Service Limits, and Exclusions are published), the `# wordpress` record in `system/external-systems.md`, and the output of `scripts/publish-trust-center.py --dry-run`.

## Procedure

1. **Check entry.** Confirm the operator's role is `system-administrator` in `system/users.md` (or that `system/users.md` holds no users yet). Read both formats, the registry, and `system/organization.md`.
2. **Organization details.** For each field the operator wants to set, ask for the value and propose a recommended one only when the repository already holds it. Check its shape against the format: Public Domain is a bare host, the four addresses are emails, Support Time Zone is an IANA name. Play back the whole `# Operating Entity` section and write it on confirmation.
3. **Document change.** Read every document the change touches, including the documents that cite the changed section, because the set cross-references itself by section number and by Trust Center address. Draft the edit so that every cross-reference still resolves. Use only the nine placeholders. Play back each changed passage before and after, name each document that becomes `Draft`, and write on confirmation. Set the registry Status of each changed document to `Draft`.
4. **Approve.** Run `python3 scripts/check.py` and show every finding for the named documents. Name each document to be approved, and set it to `Approved` only on the operator's explicit word. Approval records the operator's decision; it is not counsel review.
5. **Write and verify (`edit`).** Set `updated` to today and `updated_by` to the operator email on every changed document and on `system/organization.md` when it changed. Run `python3 scripts/check.py` and fix every error. Report the documents changed, their statuses, and any warning left.

6. **Publish: dry run.** Confirm `system/external-systems.md` has a `# wordpress` record and that `WORDPRESS_SITE`, `WORDPRESS_USER`, and `WORDPRESS_APP_PASSWORD` are set in the operator's environment, checking only that each is non-empty and never printing a value; if either is missing, stop as **No credentials**. Run `python3 scripts/check.py` and stop on any error. Run `python3 scripts/publish-trust-center.py --dry-run --out tmp/trust-center-preview`. It refuses while a document with Publish `yes` is `Draft`, while an organization value a published document needs is `None`, or while a placeholder or link does not resolve; on a refusal, stop as **Publish refused**.
7. **Publish: playback.** Say whether this run makes a new release and why, naming the changed files the dry run reports, or that it makes no new release. For a new release, show its number, its effective date (the publish date: new terms take effect on release), each document in it with its release URL and current URL, the `/trust/` and `/trust/releases/` pages, and every document that changed since the last release (compare with the commit in the last `# Releases` row). For the products, show each product page added, changed, or retired since it was last published (only a change to a published field counts), with its `/trust/products/<slug>/` URL; a retired product's page stays up, marked "No longer sold; governs existing orders." Offer the preview folder for the operator to open. Ask for an explicit yes to publish this run. Publishing is public and a release can never be changed afterwards.
8. **Publish: live run.** Only after that yes, have the operator run, or run in the operator's environment, `python3 scripts/publish-trust-center.py --operator <operator email>`. The script reads the site and credentials from the environment only, refuses on uncommitted changes or when the release already exists, creates a new release's pages once, updates the current pages and the product pages, and records the run in `system/legal/publications.md`: a new `# Releases` row when it made a release, and a `# Product Pages` row added for a product published for the first time or refreshed for one whose published content changed.
9. **Publish: record.** On a failure, stop as **Partial failure** or the matching refusal. On success, confirm `system/legal/publications.md` holds exactly one new `# Releases` row when the run made release N and none otherwise, a `# Product Pages` row for every product published, and, when the file changed, `updated` set to today and `updated_by` to the operator email. Run `python3 scripts/check.py`, then commit `system/legal/publications.md` alone with a message naming the release or the product pages published; when the run changed nothing, the file is unchanged and there is nothing to commit. Report the release number, its index URL, and the URL an order form cites for the Master Subscription Agreement (`https://<Public Domain>/trust/master-subscription-agreement/`, or the release URL when the order form pins a release).

## Writes

- `system/organization.md`.
- The documents in `system/legal/` and their rows in `system/legal/README.md`.
- In `publish`: the Trust Center pages on the WordPress site (a new release's pages, the current pages, and the product pages), `system/legal/publications.md` (through the script), one commit of that file, and `tmp/trust-center-preview/`.

## Stops when

In `edit`: the confirmed change is written, each changed document is `Draft`, each document the operator approved is `Approved`, and `python3 scripts/check.py` passes with zero errors. In `publish`: the current release and every product page are live, `system/legal/publications.md` records the run and is committed, and `python3 scripts/check.py` passes. Or the operator stops, the change needs a new placeholder, or the publish is refused, with nothing written for it.

## Never

- Never present a document, a change, or an approval as legal advice or as reviewed by counsel.
- Never approve a document without the operator's explicit word, and never leave an edited document `Approved`.
- Never delete a legal document. One that leaves the set is set to Publish `no` and kept.
- Never write a client name, client fact, contact, or negotiated term into `system/`.
- Never invent an organization value. A field the operator does not know stays `None`.
- Never use a bracketed placeholder other than the nine `system/organization` fields.
- Never edit the source templates the set was ported from.
- Never store a credential, password, or token, and never ask for, type, print, or log the WordPress Application Password.
- Never publish without the operator's explicit yes to that run's playback, and never publish a `Draft` document.
- Never change, delete, or republish a release that is already on the site, and never edit a Trust Center page by hand or by any route but `scripts/publish-trust-center.py`.
- Never publish a product's price, price options, price floor, floor approver, pricing model, pricing unit, specification, onboarding, or internal notes, and never take down a retired product's page.
- Never edit or remove a `# Releases` row of `system/legal/publications.md`, never remove a `# Product Pages` row, and never write that file except through the script.
