# Format: clients/contracted-products (version 5)

## Purpose

The client's contracted products: every product line in force under the client's signed order forms, and every line that has ended, each traced to the signed order form PDF it came from. It is the single authority in the client folder for what the client is owed and when. A signed order form exists in the repository only as its PDF; this file is the translation of those PDFs into product lines, and it never restates a form as a whole. Skills that check delivery read this file directly. Version 1 replaced the retired one-record order form format. Version 4 added default discount rows with a negative Unit Price and tied a `0.00` Unit Price to an included product. Version 5 added `Bills From` and the lines of an `Internal` folder.

## Location

`clients/<slug>/contracted-products.md`. Optional: it exists once the client's first signed order form, or an `Internal` folder's first line, is recorded by `update-contracted-products`. The signed PDFs sit beside it at `clients/<slug>/order-forms/<YYYY-MM-DD>-<kebab-name>.pdf`, where the date is the signed date. The format identifier is `clients/contracted-products`.

## Header

The client header defined in `formats/README.md` with `format: clients/contracted-products`, `format_version: 5`, and `client` equal to the folder slug.

## Body

```markdown
# Contracted Products
| Product | Specification | Quantity | Ceiling | Unit | Unit Price | Frequency | Starts | Bills From | Ends | Renewal | Notice Days | Source | Agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

# Ended Products
| Product | Specification | Quantity | Ceiling | Unit | Unit Price | Frequency | Starts | Bills From | Ends | Renewal | Notice Days | Source | Agreement | Ended | Ended By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

# Notes
Anything the signed order forms state about the client's products that fits no column, or `None`.
```

`# Contracted Products` holds one row per product line in force, or the single line `None`. `# Ended Products` holds one row per line that has ended, or the single line `None`.

- **Product** is the exact Name of a product in `system/products/`, or of one in `archive/products/` that a signed form named before it was retired; or `None` while the product is missing from the catalog, with an open `Gap` client issue.
- **Specification** is the signed form's wording for the line, on one line with no pipe character. A form line that bundles several products is split into one row per product.
- **Default discount row.** A discount line on the signed form (`formats/external/order-form.md`) is its own row: Product is the discounted product's Name (never `None`), Specification is `Default discount: <Condition>` with the Condition in the Discount Conditions syntax of `formats/system/product.md`, and Unit Price is negative. The row follows its product line: it ends when that line ends, with the same Ended and Ended By.
- **Quantity** is a positive number per Frequency, or `None`. **Ceiling** is the contractual maximum per Frequency when the form sets one above Quantity, `—` when it equals Quantity, or `None`.
- **Unit** is what one unit is, or `None`. **Unit Price** is `<amount> <ISO 4217 code>`, or `None`. It is negative, `-<amount> <ISO 4217 code>`, only on a default discount row. It is `0.00` on the line of an included product (a product whose Standard Price is `0.00`), which the signed form prints as `Included`, and on no other product's line in `# Contracted Products`.
- **Frequency** is a Display Name from Frequencies in `formats/system/product.md`, or `None`.
- **Starts** and **Ends** are `YYYY-MM-DD`, or `None`; Ends is the term end for the line.
- **Bills From** is when billing for the line begins: `Starts` (the default: billing begins on the Starts date), a `YYYY-MM-DD` date, or `On Confirmation` (billing begins only once a `Billing starts` row in `decision-log.md` records the date, `formats/clients/decision-log.md`). `update-contracted-products` captures it at signature: from the signed form when the form states when billing begins, otherwise from the operator's word, defaulting to `Starts`; a captured value never contradicts the form. A default discount row takes its product line's Bills From.
- **Renewal** is a Display Name from Renewal Terms, or `None`. **Notice Days** is a whole number, or `None`.
- **Source** is the file name of the signed PDF in `order-forms/` that put the line in its current form, such as `2026-11-03-first-order.pdf`, or `Internal` in an `Internal` folder.
- **Agreement** is the Trust Center release of the Master Subscription Agreement the line's Source form was signed under: `Release N` when the form names the current agreement and the release number it states is N (the release current when it was drafted), or `Release N Pinned` when the form carries the Agreement Version override naming release N, so release N's agreement and appendices govern the line while it is in force, automatic renewals included. `None` for a form signed before any release was published, or, with an open `Gap` client issue, while a form signed after one names no agreement, names a release not in `system/legal/publications.md`, or states a release number its URL contradicts. Release N is a row of `system/legal/publications.md`. A row moved to `# Ended Products` keeps the Agreement of its Source form unchanged, never that of its Ended By form.
- **Ended** is the `YYYY-MM-DD` date the line ended. **Ended By** is the file name of the signed PDF that replaced or cancelled the line, `Term End` when the line lapsed, or `Internal` when the operator ended a line of an `Internal` folder.

## Rules

- A signed order form is stored only as its PDF, at `clients/<slug>/order-forms/<YYYY-MM-DD>-<name>.pdf`, where the date is the signed date and `<name>` is lowercase kebab-case. It is stored exactly as signed, and it is never edited, renamed, or deleted. Unsigned drafts are not stored.
- Fees and terms change only through a newly signed order form, recorded by `update-contracted-products`, or, for a fee alone, a `Fee change:` row in `decision-log.md` recording the client's written agreement to a change, reduction, waiver, or credit. Such a row never edits a line here; the monthly Billing Review lists it beside the line. A renewal notice, an email, a report, or a conversation never changes a line or a fee; `update-contracted-products` `notice` mode drafts a notice from these columns and writes nothing here.
- The signed PDF wins over any other source. `update-contracted-products` is the only skill that changes this file, and only from a signed PDF the operator gave it, or, in an `Internal` folder, from the operator's word.
- When a later signed form changes or cancels a line, the line moves to `# Ended Products` with `Ended` set and `Ended By` naming that PDF, and any replacing line is added to `# Contracted Products` with that PDF as its Source and that PDF's Agreement. The moved line keeps its own Agreement. When a line lapses at its Ends date without renewal, it moves with `Ended By` set to `Term End`. A row in `# Ended Products` is never edited or removed.
- Never invent a product, price, term, or quantity. A value the PDF does not state, or a product the catalog does not hold, is `None`, and `update-contracted-products` opens a client issue in GitHub through `scripts/client-issues.py` with Kind `Gap` and Area `Contracted Products`. A missing product becomes a catalog product through `update-product`.
- This file names no contact and no staff member. Contact details appear only in `client.md`.
- Payment card or bank numbers never appear in this file.
- Every PDF in `order-forms/` is the Source or Ended By of at least one row.
- A default discount row records only the discount the signed form shows. A discount the form does not show is never added, and one it shows is never dropped.
- **Internal folder.** In a folder whose `client.md` Account Type is `Internal` there is no signed order form: `update-contracted-products` records each line from the operator's word, every line's Unit Price is `0.00 <ISO 4217 code>` whatever its product, Source is `Internal`, Agreement is `None`, there is no default discount row, and `order-forms/` holds no PDF. This is the one exception to the rule that `0.00` belongs only to an included product. `Internal` is never a Source or Ended By in a `Client` folder.

## Vocabularies

Renewal Terms:

| Display Name | Meaning |
| --- | --- |
| Auto-Renew | Renews at term end unless cancelled. |
| Manual Renewal | Renews only by a new agreement. |
| Does Not Renew | Ends at term end. |

Frequencies are defined in `formats/system/product.md`.

## Checks

- Client header with `format: clients/contracted-products`, `format_version: 5`, and `client` matching the folder name.
- The `#` sections are exactly `# Contracted Products`, `# Ended Products`, and `# Notes`, in that order, each once.
- Each table is `None` or has exactly the columns above.
- Product is `None` or the Name of a product in `system/products/` or `archive/products/`. A product in `archive/products/` is allowed only on a row whose Source is not newer than the product's retirement, which `check.py` cannot see; `update-contracted-products` refuses a retired product on a new line.
- Quantity is a positive number or `None`. Ceiling is `—`, `None`, or a number not below Quantity.
- Bills From is `Starts`, `On Confirmation`, or a `YYYY-MM-DD` date.
- Unit Price is `None` or `<amount> <ISO 4217 code>`, or `-<amount> <ISO 4217 code>` on a row whose Specification is `Default discount: Term of at least <N> months`; a row with such a Specification names a product and has a negative Unit Price or `None`, and no other row has a negative one. In a `Client` folder, a row of `# Contracted Products` with a Unit Price of `0.00` names a product in `system/products/` or `archive/products/` whose Standard Price is `0.00`. In an `Internal` folder, every row's Unit Price is `0.00 <ISO 4217 code>`, Source is `Internal`, Ended By is `Internal` or `Term End`, Agreement is `None`, and no row is a default discount row. Frequency and Renewal are `None` or Display Names. Starts, Ends, and Ended are `YYYY-MM-DD` (Ends may be `None`). Notice Days is `None` or a whole number.
- Agreement is `None`, `Release N`, or `Release N Pinned`, in both tables, where N is a release recorded in `system/legal/publications.md`. `check.py` cannot read the PDF, so it cannot tell whether `Pinned` matches the form or whether a `None` belongs to a form signed after a release; `update-contracted-products` settles both from the PDF and opens the `Gap`.
- In a `Client` folder, Source names a PDF that exists in `order-forms/`, and Ended By is `Term End` or names a PDF that exists in `order-forms/`.
- Every file in `order-forms/` is a PDF named `<YYYY-MM-DD>-<name>.pdf` and is the Source or Ended By of at least one row, so an `Internal` folder holds none.
- With `--staged`, a PDF in `order-forms/` that is modified, renamed, or deleted is an error.
- No cell or section contains a card or bank number.
