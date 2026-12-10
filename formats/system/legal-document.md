# Format: system/legal-document (version 3)

## Purpose

One document of the organization's standard legal set: the Master Subscription Agreement that governs every client's purchases, a policy the agreement incorporates, or the internal guide that explains them. The set is a generic standard for any B2B SaaS operator running an application on this repository; an operator tailors it through `update-legal-documents` and publishes it to its Trust Center. The documents are not legal advice.

## Location

`system/legal/<slug>.md`, one document per file, where `<slug>` is lowercase kebab-case and is also the document's address in the Trust Center (`https://[Public Domain]/trust/<slug>`). Every document is listed in the registry table in `system/legal/README.md`, which holds each document's role, publication flag, order, and status. The one other file in the folder is `system/legal/publications.md`, the Trust Center log (`formats/system/legal-publications.md`). The format identifier is `system/legal-document`.

## Header

The system header defined in `formats/README.md` with `format: system/legal-document`, `format_version: 3`, and `title` equal to the document's title without placeholders, such as `Master Subscription Agreement`. No `client` key and no `status` key: status lives in the registry.

## Body

The body is the document's own legal text in Markdown. Its first line is a `#` heading that ends with the header `title`, optionally preceded by `[Operating Entity Name] `:

```markdown
# [Operating Entity Name] Master Subscription Agreement

This Master Subscription Agreement ...

## 1. Definitions
...
```

Below the first heading, the document keeps its own structure: numbered `##` and `###` sections, and further `#` headings for exhibits. This is the one exception to the body rules in `formats/README.md`, because a legal document's sections are its own.

The registry in `system/legal/README.md` is one table:

```markdown
| Document | Title | Role | Publish | Sort Order | Status |
| --- | --- | --- | --- | --- | --- |
| [master-subscription-agreement.md](master-subscription-agreement.md) | Master Subscription Agreement | Agreement | yes | 0 | Draft |
```

- **Document** is a Markdown link to the file, whose text is the file name.
- **Title** equals the document's header `title`.
- **Role** is a Display Name from Legal Document Roles.
- **Publish** is `yes` when the document belongs in the Trust Center, `no` otherwise.
- **Sort Order** is a whole number, unique in the table, giving the document's place in the Trust Center.
- **Status** is a Display Name from Legal Document Statuses.

## Rules

- Exactly one document has Role `Agreement`. A `Guide` is never published.
- A placeholder is a field name of `system/organization` in square brackets, such as `[Public Domain]`. No other bracketed placeholder appears in a document; a Markdown link's text is not a placeholder.
- A Trust Center reference is written `https://[Public Domain]/trust/<slug>`. The bare `https://[Public Domain]/trust` is the Trust Center index. A `<slug>` names a document in the registry with Publish `yes`. A relative link to another file (`<slug>.md`) names a file in `system/legal/`.
- `update-legal-documents` is the only skill that changes a document, the registry, or `system/organization.md`'s values used by them. Any edit to a document's text sets it to `Draft`. Only the operator's explicit word sets a document to `Approved`.
- A document is never deleted. A document that leaves the set is set to Publish `no` and kept.
- No client name, client fact, contact, or negotiated term appears in a document. A document holds no credential and no card or bank number.
- Publishing, through `update-legal-documents` `publish` mode, makes every Publish `yes` document part of a numbered release in the organization's Trust Center when a published document, the Publish `yes` rows of the registry, or `system/organization.md` changed since the last release (or there is none yet); otherwise a run makes no release and refreshes only the current pages and the product terms pages. Release N lives at `https://[Public Domain]/trust/vN/<slug>/` with its index at `/trust/vN/`, the current release at `https://[Public Domain]/trust/<slug>/` with its index at `/trust/`, and every release listed at `/trust/releases/`. A Trust Center reference or relative link in a document is published pointing at the current address. Publishing refuses while any Publish `yes` document is `Draft`.
- The source templates a document was ported from are never edited by this application.
- A change to these rules or to this format's version also updates `scripts/check.py`.
- The documents are not legal advice. The Guide recommends counsel review before publication; `Approved` records the operator's approval only.

## Vocabularies

Legal Document Roles:

| Display Name | Meaning |
| --- | --- |
| Agreement | The Master Subscription Agreement: the one agreement that governs every client's purchases. |
| Policy | A document the Agreement incorporates by reference, such as the Data Processing Addendum or the Support Policy. |
| Guide | An internal explanation of the set for the operator. Never published. |

Legal Document Statuses:

| Display Name | Meaning |
| --- | --- |
| Draft | Changed since the operator last approved it, or never approved. Cannot be published. |
| Approved | The operator approved this text for publication. |

## Checks

- `system/legal/README.md` exists when `system/legal/` exists, and its table has exactly the columns above.
- Every `system/legal/*.md` file other than `README.md`, `AGENTS.md`, and `publications.md` has exactly one registry row, and every row's Document links an existing file.
- Role, Publish, and Status match their vocabularies. Exactly one row is an `Agreement`. A `Guide` has Publish `no`. Sort Order is a whole number, unique in the table.
- Each document has the system header with `format: system/legal-document` and `format_version: 3`; its `title` equals the registry Title; its first line is a `#` heading ending with the title, optionally preceded by `[Operating Entity Name] `.
- Every bracketed token not followed by `(` is one of the nine `system/organization` field names.
- Every `https://[Public Domain]/trust/<slug>` names a registry document with Publish `yes`, and every relative `.md` link names a file in `system/legal/`. A miss is a warning while the document is `Draft` and an error once it is `Approved`.
- No document holds a credential-like value or a card number.
