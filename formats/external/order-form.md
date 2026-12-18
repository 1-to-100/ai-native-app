# Format: external/order-form (version 4)

## Purpose

The layout of an order form the organization sends a client for signature: a first sale, a renewal, or a change order. `setup-order-form` drafts it from the product catalog and the lines settled with the operator. An order form is the client's commitment to the products, quantities, prices, and dates on it, under the organization's Master Subscription Agreement, which it names as its governing agreement: signing the form accepts that agreement. Every product or service on a form falls under it. Once signed, the form is the source of the client's `contracted-products.md`. Version 2 made the governing agreement required, added the Agreement Version override and the overrides part, linked each line to its product terms page, and grouped lines by Contract Category. Version 3 added included lines at no charge and default discount lines. Version 4 added the flexibility line, or the pricing exception, that a convenience-exit override requires.

## Location

An order form lives outside this repository. It is drafted as a private Claude artifact, exported as a PDF to the client's Google Drive folder at `Order Forms/<YYYY-MM-DD>-<name>.pdf` (the form date and a short kebab-case name), and signed through Google Docs eSignature. An unsigned draft is never stored in this repository. Only the signed PDF is stored, by `update-contracted-products`, at `clients/<slug>/order-forms/` under its signed date, not the form date (`formats/clients/contracted-products.md`). The format identifier is `external/order-form`.

## Header

None. The document is external; no repository file declares this format.

## Body

The form has these parts, in this order:

1. **Title and summary.** `Order Form`, the form kind (`New Order`, `Renewal`, or `Change Order`), the form date, and the offer expiry date (`This offer expires on <YYYY-MM-DD> unless signed before then.`). A change order names the earlier signed form it changes by its date and name.
2. **Parties.** The provider: the Operating Entity Name, Operating Entity Type, and Formation Jurisdiction from `system/organization.md`, and its Legal Email for notices. The customer: its legal name, address, and notice email, as the operator gives them for this form. Each party's signatory: name and title. The customer's details and signatory go on the form only and are never stored in this repository.
3. **Order lines.** One table per Contract Category on the form, in the order Subscription Software, Subscription Services, One-Time Services, each headed by the category's Display Name:

   | Product | Specification | Quantity | Unit | Unit Price | Frequency | Start | End | Line Total |
   | --- | --- | --- | --- | --- | --- | --- | --- | --- |

   - **Product** is the exact Name of a product in `system/products/`, linked to its product terms page `https://<Public Domain>/trust/products/<slug>/`. That page is never pinned to a release: it shows the product's current terms. A retired product is never offered on a new form. A line's table is its product's `## Contract Category`.
   - **Specification** is that product's `## Specification` line.
   - **Unit** is the product's `## Pricing Unit`.
   - **Unit Price** is `<amount> <ISO 4217 code>`. It defaults to the product's Standard Price, or one of its Price Options. When the Standard Price is `None` or a `(placeholder)`, there is no default and the price is asked for.
   - **Frequency** is a Frequencies Display Name from `formats/system/product.md`.
   - **Start** and **End** are `YYYY-MM-DD`.
   - **Line Total** is Quantity times Unit Price, per Frequency.
   - **Included line.** A product whose Standard Price is `0.00` (an included product, `formats/system/product.md`) is proposed on every New Order and Renewal, and on a Change Order only when the client's `# Contracted Products` does not already hold it; the operator may drop it. Its line has Quantity 1, Unit Price `0.00 <ISO 4217 code>` in the form's currency, the product's Frequency, and the Start and End settled for it. The PDF prints `Included` in place of the zero amount in its Unit Price and Line Total cells. It adds nothing to the totals.
   - **Discount line.** When a product line is at the product's Standard Price and one of the product's `## Default Discounts` conditions holds for the line's Start and End, a discount line follows directly under it in the same table, for the qualifying discount with the highest percentage. Its Product is the same product, its Specification is `Default discount: <Condition>`, its Quantity, Unit, Frequency, Start, and End are the product line's, its Unit Price is `-<amount> <ISO 4217 code>`, where the amount is the Discount percentage of the Standard Price's amount rounded half up to two decimals, and its Line Total is Quantity times that negative Unit Price. When the term no longer meets the condition, the discount line is removed; when a higher-percentage condition is met, it changes to that one. A line at any other price carries no discount line.
   - **Flexibility line.** When the form carries a convenience-exit override (see Overrides), the product marked `Yes` in `## Convenience Exit Flexibility` (`formats/system/product.md`) is its own line in its Contract Category's table, proposed at its Standard Price for the Start and End of the lines the right covers, and priced through the price gate like any line. It is left out, or priced below that product's Price Floor, only under a pricing exception (Rules).
4. **Totals.** For each currency and Frequency on the form, the sum of its Line Totals, discount lines subtracting and included lines adding nothing, such as `Monthly total: 3000.00 USD`. For a fixed term, the total contract value over the term, net of discount lines. Every figure is worked out with the operator and played back before export.
5. **Renewal and notice.** For each line or for the whole form: whether it renews automatically or ends, and the notice period in days, as settled with the operator.
6. **Governing Agreement.** Required. It names the agreement's title, as the first heading of `system/legal/master-subscription-agreement.md` gives it with `[Operating Entity Name]` filled from `system/organization.md` (`<Operating Entity Name> Master Subscription Agreement`), its release number, and its URL, then carries this clause exactly, with the URL filled in:

   `By signing this Order Form, Customer accepts the Master Subscription Agreement at <URL>, which governs this Order Form.`

   - **Default.** The URL is the current one, `https://<Public Domain>/trust/master-subscription-agreement/`, and the release number is the last release in `system/legal/publications.md` when the form is drafted. The current published agreement and its appendices govern, as each is updated in the Trust Center.
   - **Agreement Version override.** When the form carries this override, the URL is the release URL `https://<Public Domain>/trust/v<N>/master-subscription-agreement/` and the release number is N, a release in `system/legal/publications.md`. Release N's agreement and appendices govern this form's services while its lines are in force, automatic renewals included. A later order form decides again for its own lines.
   - **Addresses.** `<Public Domain>` is the Public Domain in `system/organization.md`, never invented. Both URLs are the fixed Trust Center addresses of `formats/system/legal-publications.md` (`/trust/<slug>/` and `/trust/v<N>/<slug>/`), with the slug `master-subscription-agreement` from `system/legal/README.md`.
7. **Overrides.** The Permitted Overrides this form makes: each one names the section of the Master Subscription Agreement it varies, which must be a section that agreement's Section 3.4 lists, and gives the wording that applies in its place, or the Agreement Version override naming release N. `None` when the form makes no override. A **convenience-exit override** is an override of Section 9.2 or 9.3 whose wording lets the client end a Subscription Software or Subscription Services line, on this form or, for a change order, on the earlier form it changes, before the end of its Subscription Term for convenience. Nothing else on the form varies the agreement.
8. **Signatures.** One block per signatory, each with name, title, signature, and date, where the eSignature fields are placed.
9. **Appendix A: Services Description.** For each distinct product on the form: its Name, its `## Specification`, and its `## Deliverables` table, copied from the catalog as they stand on the form date.

## Rules

- Every price follows the price gate in `formats/system/product.md`:
  - a discount line for a catalog default discount is pre-approved: it writes no decision row and is not compared with the Price Floor; removing a qualifying one is recorded as one row in the client's `decision-log.md` with Area `Contracted Products`, naming the product, the condition, and that the discount was removed;
  - an included line is always `0.00`, and a line of a product that is not included is never `0.00`;
  - every price other than the Standard Price, a Price Option included, is recorded as one row in the client's `decision-log.md` with Area `Contracted Products`, naming the product, the price, and whether it is a Price Option or a concession;
  - a Price Option, or any price at or above the Price Floor (any price at all when the floor is `None`), needs no further approval;
  - a price below the Price Floor is refused until a user holding the Floor Approver role approves it in so many words, and that approval is recorded as one row in the client's `decision-log.md` with Area `Contracted Products` naming the approver, the product, the price, and the floor.
- A form that carries a convenience-exit override carries the flexibility line at or above its product's Price Floor, or a pricing exception: one row in the client's `decision-log.md` with Area `Contracted Products` and Source `operator`, opening `Pricing exception: convenience exit:`, naming the form, the override, and the approval in so many words of a user holding the flexibility product's Floor Approver role, with the reason. Without one or the other it is never exported, and while no active product is marked as the flexibility product no such override goes on a form. An override of Section 9.4 alone, for One-Time Services, needs neither.
- A form is drafted only while `system/legal/publications.md` records at least one release, so there is a published agreement to name.
- A form names one client only. It never cites, copies from, or compares with another client.
- A form never shows a product's Price Options, Price Floor, Floor Approver, Default Discounts table, Convenience Exit Flexibility mark, Internal Notes, or Onboarding (a discount line shows only the one discount applied), a payment card or bank number, a credential, or any internal note.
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
