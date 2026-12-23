# Format: system/product (version 6)

## Purpose

One product the organization operating this application sells, in one file: the client-facing Description, the Specification wording an order form carries, how it is priced, how far that price may bend, the discounts it carries by default, and whether it is the price of a convenience-exit right, what the client receives, what the client must do, the limits and exclusions that make it enforceable, what its purchase starts, and the internal notes behind it. The catalog is optional; when the application sells nothing from a fixed catalog, `system/products/` holds no product. A client's `contracted-products.md` names a product by its exact Name. Version 1 replaced the retired single-file catalog. Version 2 added the approved price options, the price floor, and its approver. Version 3 added the Contract Category an order form groups its lines by. Version 4 added the Default Discounts an order form applies when their condition holds, and the included product, priced at `0.00`, that an order form carries at no charge. Version 5 added the Convenience Exit Flexibility mark on the one product whose price is the policy price of a right to end a subscription early for convenience. Version 6 names an Onboarding entry point by task (`<Process Name>: Task N: <Task Name>`).

## Location

`system/products/<slug>.md`, one product per file, listed in `system/products/README.md`. A retired product is moved unchanged to `archive/products/<slug>.md` and listed in `archive/README.md`. The format identifier is `system/product`.

## Header

The system header defined in `formats/README.md` with `format: system/product`, `format_version: 6`, and `title` equal to the product's Name. No `client` key.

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

## Contract Category
Subscription Services

## Pricing Unit
per month

## Standard Price
1500.00 USD Monthly

## Price Options
| Label | Price |
| --- | --- |
| Annual prepay | 1350.00 USD Monthly |

## Price Floor
1200.00 USD Monthly

## Floor Approver
sales

## Default Discounts
| Condition | Discount |
| --- | --- |
| Term of at least 24 months | 10% |

## Convenience Exit Flexibility
No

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
- The process, or the process task, a purchase of the product starts, or None.

## Internal Notes
Text never shown to a client, or None.
```

- **Name** is the `#` heading: unique across `system/products/` and `archive/products/` ignoring case, and equal to the header `title`.
- **Slug** is a lowercase kebab-case identifier equal to the filename without `.md`, unique across `system/products/` and `archive/products/`, and stable once any client references the product.
- **Description** is client-facing: no internal text and no price.
- **Specification** is a single line with no pipe character, so it fits a table cell.
- **Contract Category** is a Display Name from Contract Categories: the kind of offering the Master Subscription Agreement treats the product as. An order form groups its lines by it.
- **Pricing Model** is a Display Name from Pricing Models. **Pricing Unit** is what one unit is, such as `per month`, `per seat`, or `per report`.
- **Standard Price** is one line: `<amount> <ISO 4217 code> <Frequency>`, where `<amount>` is a number with two decimals and no thousands separator and `<Frequency>` is a Display Name from Frequencies, optionally followed by ` (placeholder)` while the price is not set; or `None` when the price is always negotiated. It is the list price, never a price negotiated for one client.
- **Price Options** is `None` or a table with one row per pre-approved price: `Label` names the option (unique within the product, no pipe character), and `Price` is a price line in the Standard Price syntax without ` (placeholder)`. An option is a list price any order form may use without further approval.
- **Price Floor** is `None` or one price line in the Standard Price syntax without ` (placeholder)`: the lowest price an order form may carry without the Floor Approver's approval. Every option, the floor, and a set Standard Price use one currency and one Frequency, and every option and a set Standard Price are at or above the floor.
- **Floor Approver** is the slug of an `Active` role in `system/user-roles.md` when there is a Price Floor, and `None` when there is none.
- **Default Discounts** is `None` or a table with one row per discount an order form applies without approval when its condition holds. `Condition` is a Display Name from Discount Conditions with its number filled in, such as `Term of at least 24 months`, unique within the product. `Discount` is a whole-number percentage of the Standard Price from `1%` to `99%`. It is `None` when the Standard Price is `None` and on an included product.
- **Convenience Exit Flexibility** is `Yes` or `No`. `Yes` marks the convenience-exit flexibility product: its Standard Price is the policy price of letting a client end a Subscription Software or Subscription Services line before the end of its Subscription Term for convenience, and its Price Options may hold a second tier (such as a dated opt-out against an exit at any time on notice). On it the Standard Price is a set amount (not `None`, a placeholder, or `0.00`), the Price Floor and the Floor Approver are set, and Default Discounts is `None`. At most one product in `system/products/` is `Yes`; a retired product in `archive/products/` is not counted.
- **Deliverables** is `None` or a table with one row per item the client receives. `Item` names the item or, when the item is another product, that product's slug in backticks (the product bundles it). `Frequency` is a Display Name from Frequencies. `Quantity` is a whole number of units at that frequency, or `—` when the frequency implies one. `Definition` says what one unit is.
- **Client Responsibilities**, **Service Limits**, and **Exclusions** are `None` or one bullet per entry.
- **Onboarding** is `None` or one bullet per entry, each the exact `# <Process Name>` heading of a process in `process/`, or `<Process Name>: Task N: <Task Name>` naming one of its tasks. When a signed order form first adds the product for a client, `update-contracted-products` opens one run in that client's `process-runs.md` per entry, at Task 1 or at the task the entry names, with `Responsible` set as `formats/clients/process-runs.md` says for that task's Type and Owner Role.
- **Internal Notes** is free text never shown to a client, or `None`.

## Rules

- **Included product.** A product whose Standard Price is exactly `0.00 <ISO 4217 code> <Frequency>`, with no ` (placeholder)`, is included at no charge: an order form proposes it on every new and renewal form, and on a change order when the client does not already hold it, at quantity 1 and `0.00`, printed as `Included`. Its Price Options, Price Floor, Floor Approver, and Default Discounts are `None`. No other price line in the catalog, a Price Option or a Price Floor, is ever `0.00`, and an order-form line of a product that is not included is never `0.00`. While any client's `# Contracted Products` names the product, it is never changed between included and priced; retire it and add a new product instead.
- **Default discount.** When an order-form line of the product is at the Standard Price and a Default Discounts condition holds for it, the form carries the discount as its own line directly under the product line, with a negative amount; when several hold, only the one with the highest percentage applies. A default discount is pre-approved: it writes no decision row and is not compared with the Price Floor. A line at a Price Option or any other price carries no default discount; that price goes through the price gate below. Removing a qualifying default discount from a form is recorded as one row in the client's `decision-log.md` with Area `Contracted Products`, naming the product, the condition, and that the discount was removed. `formats/external/order-form.md` lays the line out.
- **Convenience exit.** When an order form carries a Permitted Override of Section 9.2 or 9.3 of the Master Subscription Agreement whose wording lets the client end a Subscription Software or Subscription Services line before the end of its Subscription Term for convenience, the form carries the flexibility product (the one marked `Yes`) as its own line, priced through the price gate below, or a pricing exception: one row in the client's `decision-log.md` with Area `Contracted Products` and Source `operator`, opening `Pricing exception: convenience exit:`, naming the form, the override, and the approval in so many words of a user holding the flexibility product's Floor Approver role, with the reason. Only that exception lets the form leave the line out or price it below the flexibility product's Price Floor. A form with such an override and neither is never exported, and while no product is marked `Yes` no such override goes on a form. A signed form is never repriced. `formats/external/order-form.md` lays the line out.
- The Name is the product's reference key. A client's `contracted-products.md` cites it exactly.
- A product file holds no client name, no price negotiated for one client, and no other client fact.
- The catalog holds list prices only: Standard Price, Price Options, Price Floor, and Default Discounts are never a price or discount negotiated for one client.
- An order-form price other than the Standard Price is recorded as one row in the client's `decision-log.md` with Area `Contracted Products`, naming the product, the price, and whether it is a Price Option or a concession. A Price Option, or any price at or above the Price Floor (any price at all when the floor is `None`), needs no further approval. A price below the Price Floor is refused until a user holding the Floor Approver role approves it in so many words, and that approval is recorded as one row in the client's `decision-log.md` with Area `Contracted Products` naming the approver, the product, the price, and the floor. The order form skill applies this rule when it drafts a form.
- Editing a product's Description, Specification, or Standard Price never changes what a client contracted: the client's signed order form PDF and its `contracted-products.md` keep the wording that was signed.
- Retiring a product moves its file unchanged to `archive/products/<slug>.md`, removes its row from `system/products/README.md`, and adds a row to `archive/README.md`. A retired product cannot be added to a new contracted line, and an existing line naming it stays.
- Never delete a product file. `update-product`, run by a System Administrator, adds, edits, and retires products.
- The Name, Description, Deliverables, Client Responsibilities, Service Limits, and Exclusions are the product's public terms: `update-legal-documents` `publish` mode publishes them at `https://<Public Domain>/trust/products/<slug>/`, for a retired product too, marked as no longer sold. The other fields, including Standard Price, Price Options, Price Floor, Floor Approver, Default Discounts, and Convenience Exit Flexibility, are never published.

## Vocabularies

Contract Categories:

| Display Name | Meaning |
| --- | --- |
| Subscription Software | Access to the software, for a subscription term. |
| Subscription Services | Services delivered on a recurring basis for a subscription term. |
| One-Time Services | Services delivered once, such as implementation or training. |

Pricing Models:

| Display Name | Meaning |
| --- | --- |
| Fixed Fee | One price regardless of volume. |
| Per Unit | Price multiplied by the quantity of the Pricing Unit. |
| Tiered | Price per unit changes by volume band, described in Description. |
| Usage-Based | Price follows measured consumption of the Pricing Unit. |
| Time and Materials | Price follows time spent plus materials. |

Discount Conditions:

| Display Name | Meaning |
| --- | --- |
| Term of at least <N> months | The order-form line's term, from its Start to its End, is at least N calendar months: its End is on or after its Start plus N months minus one day. N is a whole number of at least 1. |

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

- System header with `format: system/product`, `format_version: 6`, and `title` equal to the `#` heading.
- One `#` heading, followed by `## Slug`, `## Description`, `## Specification`, `## Pricing Model`, `## Contract Category`, `## Pricing Unit`, `## Standard Price`, `## Price Options`, `## Price Floor`, `## Floor Approver`, `## Default Discounts`, `## Convenience Exit Flexibility`, `## Deliverables`, `## Client Responsibilities`, `## Service Limits`, `## Exclusions`, `## Onboarding`, and `## Internal Notes` in that order.
- `## Slug` equals the filename and is lowercase kebab-case. Names (ignoring case) and slugs are unique across `system/products/` and `archive/products/`.
- `## Description` and `## Specification` are not `None`; `## Specification` is one line with no pipe character.
- `## Pricing Model` is a Pricing Models Display Name. `## Contract Category` is a Contract Categories Display Name. `## Standard Price` is `None` or matches `<amount> <ISO 4217 code> <Frequency>` with an optional ` (placeholder)`. A placeholder or `None` Standard Price is a warning, not an error.
- `## Price Options` is `None` or a table with exactly the columns `Label` and `Price`; Labels are unique and pipe-free; each Price matches `<amount> <ISO 4217 code> <Frequency>` with no placeholder. `## Price Floor` is `None` or matches the same. Every option, the floor, and a Standard Price that is not `None` or a placeholder share one currency and one Frequency, and every option and that Standard Price are at or above the floor.
- `## Floor Approver` is the slug of an `Active` role in `system/user-roles.md` when `## Price Floor` is set, and `None` when it is `None`.
- A Standard Price of `0.00` has no placeholder, and then `## Price Options`, `## Price Floor`, `## Floor Approver`, and `## Default Discounts` are `None`. A Price Option or Price Floor is never `0.00`.
- `## Default Discounts` is `None` or a table with exactly the columns `Condition` and `Discount`; each Condition matches `Term of at least <N> months` with N a whole number of at least 1 and is unique; each Discount matches `<N>%` with N from 1 to 99. It is `None` when `## Standard Price` is `None`.
- `## Convenience Exit Flexibility` is `Yes` or `No`. When `Yes`, `## Standard Price` is a set amount that is not a placeholder or `0.00`, `## Price Floor` is not `None`, and `## Default Discounts` is `None`. At most one file in `system/products/` is `Yes`.
- `## Deliverables` is `None` or a table with exactly the columns `Item`, `Frequency`, `Quantity`, and `Definition`, each Frequency a Display Name and each backticked Item the slug of a product in `system/products/` or `archive/products/`.
- Each `## Onboarding` bullet names a process in `process/`, or one of its tasks.
- `system/products/README.md` lists exactly the product files in `system/products/`, by Slug and Name.
