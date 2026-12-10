# Format: external/order-form (version 1)

## Purpose

The layout of an order form the organization sends a client for signature: a first sale, a renewal, or a change order. `setup-order-form` drafts it from the product catalog and the lines settled with the operator. An order form is the client's commitment to the products, quantities, prices, and dates on it; once signed it is the source of the client's `contracted-products.md`.

## Location

An order form lives outside this repository. It is drafted as a private Claude artifact, exported as a PDF to the client's Google Drive folder at `Order Forms/<YYYY-MM-DD>-<name>.pdf` (the form date and a short kebab-case name), and signed through Google Docs eSignature. An unsigned draft is never stored in this repository. Only the signed PDF is stored, by `update-contracted-products`, at `clients/<slug>/order-forms/` under its signed date, not the form date (`formats/clients/contracted-products.md`). The format identifier is `external/order-form`.

## Header

None. The document is external; no repository file declares this format.

## Body

The form has these parts, in this order:

1. **Title and summary.** `Order Form`, the form kind (`New Order`, `Renewal`, or `Change Order`), the form date, and the offer expiry date (`This offer expires on <YYYY-MM-DD> unless signed before then.`). A change order names the earlier signed form it changes by its date and name.
2. **Parties.** The provider: the Operating Entity Name, Operating Entity Type, and Formation Jurisdiction from `system/organization.md`, and its Legal Email for notices. The customer: its legal name, address, and notice email, as the operator gives them for this form. Each party's signatory: name and title. The customer's details and signatory go on the form only and are never stored in this repository.
3. **Order lines.** One table:

   | Product | Specification | Quantity | Unit | Unit Price | Frequency | Start | End | Line Total |
   | --- | --- | --- | --- | --- | --- | --- | --- | --- |

   - **Product** is the exact Name of a product in `system/products/`. A retired product is never offered on a new form.
   - **Specification** is that product's `## Specification` line.
   - **Unit** is the product's `## Pricing Unit`.
   - **Unit Price** is `<amount> <ISO 4217 code>`. It defaults to the product's Standard Price, or one of its Price Options. When the Standard Price is `None` or a `(placeholder)`, there is no default and the price is asked for.
   - **Frequency** is a Frequencies Display Name from `formats/system/product.md`.
   - **Start** and **End** are `YYYY-MM-DD`.
   - **Line Total** is Quantity times Unit Price, per Frequency.
4. **Totals.** For each currency and Frequency on the form, the sum of its Line Totals, such as `Monthly total: 3000.00 USD`. For a fixed term, the total contract value over the term. Every figure is worked out with the operator and played back before export.
5. **Renewal and notice.** For each line or for the whole form: whether it renews automatically or ends, and the notice period in days, as settled with the operator.
6. **Terms.** Optional. When `system/legal/publications.md` records a Trust Center release, one sentence: `This Order Form is governed by the <Operating Entity Name> Master Subscription Agreement at https://<Public Domain>/trust/master-subscription-agreement/.` Otherwise the part is left out.
7. **Signatures.** One block per signatory, each with name, title, signature, and date, where the eSignature fields are placed.
8. **Appendix A: Services Description.** For each distinct product on the form: its Name, its `## Specification`, and its `## Deliverables` table, copied from the catalog as they stand on the form date.

## Rules

- Every price follows the price gate in `formats/system/product.md`:
  - every price other than the Standard Price, a Price Option included, is recorded as one row in the client's `decision-log.md` with Area `Contracted Products`, naming the product, the price, and whether it is a Price Option or a concession;
  - a Price Option, or any price at or above the Price Floor (any price at all when the floor is `None`), needs no further approval;
  - a price below the Price Floor is refused until a user holding the Floor Approver role approves it in so many words, and that approval is recorded as one row in the client's `decision-log.md` with Area `Contracted Products` naming the approver, the product, the price, and the floor.
- A form names one client only. It never cites, copies from, or compares with another client.
- A form never shows a product's Price Options, Price Floor, Floor Approver, Internal Notes, or Onboarding, a payment card or bank number, a credential, or any internal note.
- A figure is never invented. A value the operator has not given is asked for before the form is drafted.
- The agent never sends a form, a signature request, or an email. The user sends the signature request from Google Docs eSignature, and the cover email from their own Gmail.

## Vocabularies

Form Kinds:

| Display Name | Meaning |
| --- | --- |
| New Order | The client's first order, or new products added under a new form. |
| Renewal | The same or changed lines for a further term. |
| Change Order | A change to lines on an earlier signed form, which the form names. |

## Checks

None. The form lives outside the repository. `scripts/check.py` checks only that this contract is listed in `formats/README.md`. `update-contracted-products` checks the signed PDF when it is stored.
