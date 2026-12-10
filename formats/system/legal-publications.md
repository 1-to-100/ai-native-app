# Format: system/legal-publications (version 2)

## Purpose

The log of what the organization has published to its Trust Center: every release of the standard legal documents and every published product terms page. A release is a full, never-edited snapshot of every legal document with Publish `yes`; the log says when each release went live, where its index is, and which commit of this repository it was built from. An order form that pins a release cites one of these rows. It holds no client fact and no credential.

## Location

`system/legal/publications.md`. One repository-wide log, the one file in `system/legal/` that is not a legal document. The format identifier is `system/legal-publications`.

## Header

The system header defined in `formats/README.md` with `format: system/legal-publications` and `format_version: 2`. No `client` key.

## Body

```markdown
# Releases
| Release | Published | Index URL | Commit |
| --- | --- | --- | --- |

# Product Pages
| Product | URL | Published | Commit |
| --- | --- | --- | --- |
```

Each section is the table shown, or the single line `None`.

- **Release** is a whole number. Releases are numbered 1, 2, 3, and so on, with no gap, in the order they were published.
- **Published** is the `YYYY-MM-DD` date the release went live. New terms take effect on release, so this is also the release's effective date.
- **Index URL** is the release's index page, `https://<Public Domain>/trust/v<Release>/`.
- **Commit** is the short hash of the repository commit the release was built from.
- **Product** is the exact Name of a product in `system/products/` or `archive/products/`. **URL** is its terms page, `https://<Public Domain>/trust/products/<slug>/`. **Published** is the date the page's content last changed on the site, and **Commit** is the short hash of the repository commit it was built from. Product pages are not versioned and belong to no release.

## Rules

- `scripts/publish-trust-center.py` writes this log after a successful live publish, run by `update-legal-documents` in `publish` mode.
- `# Releases` is append-only. A run appends a row only when it makes a new release: when a published legal document, its row in `system/legal/README.md` (any column but Status), or `system/organization.md` changed since the last release's Commit, or there is no release yet. The Guide, a registry Status, this log, and the product files never make a release. A row is never edited or removed, and a published release is never changed on the site.
- `# Product Pages` is current state: one row per product ever published, current or retired. A run adds a row the first time it publishes a product, and changes a row's Product, Published, and Commit only when its published content (its Name, the five public fields, or its retirement) changed since the row's Commit; a change to any other field of the product file leaves the row alone, and a retired product's row is refreshed when its page is marked as no longer sold. A row is never removed, and a retired product's page stays published. A run that changes only products makes no release. A run that changes nothing still rewrites the current pages and the product pages with the same content, and leaves this log unchanged.
- The Trust Center addresses are fixed: `/trust/` and `/trust/<slug>/` always show the current release, `/trust/v<N>/` and `/trust/v<N>/<slug>/` show release N, and `/trust/releases/` lists every release.
- No credential, password, or token is written here.

## Vocabularies

None

## Checks

- System header with `format: system/legal-publications` and `format_version: 2`.
- The `#` sections are exactly `# Releases` and `# Product Pages`, in that order, each the table above or `None`.
- Release numbers run 1, 2, 3, … in order. Published dates are `YYYY-MM-DD` and never decrease.
- Index URL is `https://<host>/trust/v<Release>/`, and when `system/organization.md` names a Public Domain, `<host>` equals it.
- Commit is 7 to 40 lowercase hexadecimal characters.
- A Product row names a product in `system/products/` or `archive/products/`; its URL is `https://<host>/trust/products/<slug>/` with that product's slug, and when `system/organization.md` names a Public Domain, `<host>` equals it; Published is `YYYY-MM-DD`; Commit is 7 to 40 lowercase hexadecimal characters; no product or URL has two rows.
- No section holds a credential-like value.
