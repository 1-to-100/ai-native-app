# Format: system/product (version 1)

## Purpose

One product the organization operating this application sells, in one file: the client-facing Description, the Specification wording an order form carries, how it is priced, what the client receives, what the client must do, the limits and exclusions that make it enforceable, what its purchase starts, and the internal notes behind it. The catalog is optional; when the application sells nothing from a fixed catalog, `system/products/` holds no product. A client's `contracted-products.md` names a product by its exact Name. Version 1 replaced the retired single-file catalog.

## Location

`system/products/<slug>.md`, one product per file, listed in `system/products/README.md`. A retired product is moved unchanged to `archive/products/<slug>.md` and listed in `archive/README.md`. The format identifier is `system/product`.

## Header

The system header defined in `formats/README.md` with `format: system/product`, `format_version: 1`, and `title` equal to the product's Name. No `client` key.

## Body

```markdown
# Managed Onboarding

## Slug
managed-onboarding

## Description
One to three client-facing paragraphs: what the product is, what it delivers, and why a client buys it.

## Specification
The one-line wording an order form carries for this product.

## Pricing Model
Fixed Fee

## Pricing Unit
per month

## Standard Price
1500.00 USD Monthly

## Deliverables
| Item | Frequency | Quantity | Definition |
| --- | --- | --- | --- |

## Client Responsibilities
- What the client does, and by when, one bullet each, or None.

## Service Limits
- One limit per bullet, or None.

## Exclusions
- One excluded item per bullet, or None.

## Onboarding
- The process, or the process stage, a purchase of the product starts, or None.

## Internal Notes
Text never shown to a client, or None.
```

- **Name** is the `#` heading: unique across `system/products/` and `archive/products/` ignoring case, and equal to the header `title`.
- **Slug** is a lowercase kebab-case identifier equal to the filename without `.md`, unique across `system/products/` and `archive/products/`, and stable once any client references the product.
- **Description** is client-facing: no internal text and no price.
- **Specification** is a single line with no pipe character, so it fits a table cell.
- **Pricing Model** is a Display Name from Pricing Models. **Pricing Unit** is what one unit is, such as `per month`, `per seat`, or `per report`.
- **Standard Price** is one line: `<amount> <ISO 4217 code> <Frequency>`, where `<amount>` is a number with two decimals and no thousands separator and `<Frequency>` is a Display Name from Frequencies, optionally followed by ` (placeholder)` while the price is not set; or `None` when the price is always negotiated. It is the list price, never a price negotiated for one client.
- **Deliverables** is `None` or a table with one row per item the client receives. `Item` names the item or, when the item is another product, that product's slug in backticks (the product bundles it). `Frequency` is a Display Name from Frequencies. `Quantity` is a whole number of units at that frequency, or `—` when the frequency implies one. `Definition` says what one unit is.
- **Client Responsibilities**, **Service Limits**, and **Exclusions** are `None` or one bullet per entry.
- **Onboarding** is `None` or one bullet per entry, each the exact `# <Process Name>` heading of a process in `process/`, or `<Process Name>: Stage N: <Stage Name>` naming one of its stages.
- **Internal Notes** is free text never shown to a client, or `None`.

## Rules

- The Name is the product's reference key. A client's `contracted-products.md` cites it exactly.
- A product file holds no client name, no price negotiated for one client, and no other client fact.
- Editing a product's Description, Specification, or Standard Price never changes what a client contracted: the client's signed order form PDF and its `contracted-products.md` keep the wording that was signed.
- Retiring a product moves its file unchanged to `archive/products/<slug>.md`, removes its row from `system/products/README.md`, and adds a row to `archive/README.md`. A retired product cannot be added to a new contracted line, and an existing line naming it stays.
- Never delete a product file. `update-product`, run by a System Administrator, adds, edits, and retires products.
- The Name, Description, Deliverables, Client Responsibilities, Service Limits, and Exclusions are the product's public terms: `update-legal-documents` `publish` mode publishes them at `https://<Public Domain>/trust/products/<slug>/`, for a retired product too, marked as no longer sold. The other fields are never published.

## Vocabularies

Pricing Models:

| Display Name | Meaning |
| --- | --- |
| Fixed Fee | One price regardless of volume. |
| Per Unit | Price multiplied by the quantity of the Pricing Unit. |
| Tiered | Price per unit changes by volume band, described in Description. |
| Usage-Based | Price follows measured consumption of the Pricing Unit. |
| Time and Materials | Price follows time spent plus materials. |

Frequencies:

| Display Name | Meaning |
| --- | --- |
| Daily | Recurs every day. |
| Weekly | Recurs every week. |
| Monthly | Recurs every month. |
| Quarterly | Recurs every quarter. |
| Annual | Recurs every year. |
| One Time | Occurs once. |

## Checks

- System header with `format: system/product`, `format_version: 1`, and `title` equal to the `#` heading.
- One `#` heading, followed by `## Slug`, `## Description`, `## Specification`, `## Pricing Model`, `## Pricing Unit`, `## Standard Price`, `## Deliverables`, `## Client Responsibilities`, `## Service Limits`, `## Exclusions`, `## Onboarding`, and `## Internal Notes` in that order.
- `## Slug` equals the filename and is lowercase kebab-case. Names (ignoring case) and slugs are unique across `system/products/` and `archive/products/`.
- `## Description` and `## Specification` are not `None`; `## Specification` is one line with no pipe character.
- `## Pricing Model` is a Pricing Models Display Name. `## Standard Price` is `None` or matches `<amount> <ISO 4217 code> <Frequency>` with an optional ` (placeholder)`. A placeholder or `None` Standard Price is a warning, not an error.
- `## Deliverables` is `None` or a table with exactly the columns `Item`, `Frequency`, `Quantity`, and `Definition`, each Frequency a Display Name and each backticked Item the slug of a product in `system/products/` or `archive/products/`.
- Each `## Onboarding` bullet names a process in `process/`, or one of its stages.
- `system/products/README.md` lists exactly the product files in `system/products/`, by Slug and Name.
