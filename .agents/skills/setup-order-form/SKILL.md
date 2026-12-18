---
name: setup-order-form
description: Draft one client's order form (new order, renewal, or change order) from the product catalog with the price gate, included no-charge products, default discounts, and the convenience-exit flexibility line applied, export it as a PDF to the client's Drive, walk the user through Google Docs eSignature, draft the cover email, and track the signature as a Client Ask.
roles: sales, customer-success-manager
summary: Draft a client's order form from the catalog, export it to Drive for eSignature, and track the signature as a Client Ask.
---

# setup-order-form

## When to use

Use this skill when a user wants to send an existing client an order form for signature: a first sale, a renewal, or a change order. It is the application's standard route for drafting an order form. A prospect without a client folder runs `setup-client` first. When the signed PDF comes back, `update-contracted-products` stores and records it and closes the Client Ask this skill opened.

## Boundaries

- **Entry.** The operator names the client and the form kind (`New Order`, `Renewal`, or `Change Order`). `clients/<slug>/` exists, the operator's `## Assigned Clients` in `system/users.md` lists the slug, `system/work-layer.md` is `Enabled`, and `system/products/` holds at least one product.
- **Graduation.** The operator confirmed the form, the PDF is in the client's Drive `Order Forms/` folder, the user has the eSignature and cover-email steps, every price decision is a row in `clients/<slug>/decision-log.md`, an open `Client Ask` tracks the signature, and `python3 scripts/check.py <slug>` passes with zero errors.
- **No client folder.** Stop and point to `setup-client`.
- **Not assigned.** The client is not in the operator's assigned clients. Stop.
- **Work layer disabled.** Stop before drafting: the signature is tracked as a GitHub client issue. Point to `setup-application`.
- **Empty catalog or missing product.** The operator wants something the catalog does not hold, or a retired product. Stop that line and hand it to a System Administrator for `update-product`; a form never carries an uncatalogued or retired product.
- **Zero price.** The operator wants a line at `0.00` for a product that is not included (its Standard Price is not `0.00`), or another price for an included product. Refuse it: only an included product is `0.00`, and it is always `0.00`, whatever approval is given.
- **Below the floor.** A price is below the product's Price Floor. Stop that line until a user holding the Floor Approver role approves the price in so many words, then record that approval as a decision row. Without the approval, the line keeps a price at or above the floor or leaves the form.
- **No product terms page.** A product on the form has no row in the `# Product Pages` of `system/legal/publications.md`, so its `/trust/products/<slug>/` link would not resolve. Stop that line and ask a System Administrator to run `update-legal-documents` `publish`, which publishes it.
- **No release.** `system/legal/publications.md` records no Trust Center release, so there is no published Master Subscription Agreement for the form to name. Stop and point to `update-legal-documents` `publish` mode, run by a System Administrator.
- **No flexibility product.** The form would carry a convenience-exit override (an override of Section 9.2 or 9.3 that lets the client end a Subscription Software or Subscription Services line early for convenience) and no product in `system/products/` has `## Convenience Exit Flexibility` `Yes`. Stop: the override stays off the form until a System Administrator marks one through `update-product`, or the operator drops it.
- **Convenience exit unpriced.** The form carries a convenience-exit override with neither the flexibility line at or above that product's Price Floor nor a `Pricing exception: convenience exit:` row in `clients/<slug>/decision-log.md`. Refuse to export it.
- **Override outside Section 3.4.** The operator wants the form to vary a section of the Master Subscription Agreement that its Section 3.4 does not list as a Permitted Override. Refuse it on the form: that needs a written amendment signed by both parties, outside this skill.
- **Organization not set.** `system/organization.md` has `None` for Operating Entity Name, Operating Entity Type, Formation Jurisdiction, Legal Email, or Public Domain. Stop and point to `update-legal-documents` `edit` mode, run by a System Administrator.
- **Stopped.** The operator does not confirm the form or does not give the word to export. No decision row is written when the form was not confirmed, no PDF is exported, no cover email is drafted, and no ask is opened.
- One client and one form per run. Never read, cite, or compare another client's folder or issues.

## Inputs

- The client slug, the form kind, the form date, and the offer expiry date. For a change order, the earlier signed form it changes.
- The customer's legal name, address, notice email, and signatory name and title, given for this form. They go on the form only, never into the repository.
- The provider's signatory name and title.
- For each line: the product, quantity, frequency, start and end dates, renewal and notice days, and the unit price.
- Which proposed included products to drop, and, for any qualifying default discount the operator wants removed, the reason for the decision row.
- Whether the form carries the Agreement Version override, and if so the release N it pins.
- Any other Permitted Overrides: for each, the section of the Master Subscription Agreement it varies and the wording that applies in its place.
- The Floor Approver's approval in so many words, for any price below a floor.
- For each override of Section 9.2 or 9.3, whether its wording lets the client end a subscription line early for convenience; and, to leave the flexibility line out or price it below its floor, the approval in so many words of a user holding the flexibility product's Floor Approver role, naming that user, and the reason.
- The operator's confirmation of the playback, and the operator's word to export.
- Operator email address, asked once if it is not known.

## Reads

- `formats/external/order-form.md`, `formats/system/product.md`, `formats/clients/decision-log.md`, and `formats/clients/contracted-products.md`.
- `clients/<slug>/client.md`, `clients/<slug>/contracted-products.md` (for a renewal or change order), and `clients/<slug>/decision-log.md`.
- The product files in `system/products/` and the names in `archive/products/`, `system/organization.md`, `system/legal/publications.md`, Section 3.4 and the first heading of `system/legal/master-subscription-agreement.md`, `system/users.md`, and `system/user-roles.md`.
- The `google-drive`, `google-docs-esignature`, and `gmail` records in `system/external-systems.md`.

## Procedure

1. **Check entry.** Confirm each Entry condition and the organization fields the form needs. Read the releases in `system/legal/publications.md` and stop as **No release** when there is none. For a renewal or change order, show the client's current `# Contracted Products` lines, with their Agreement, since the form starts from them.
2. **Settle the lines.** For each line, propose the product from the catalog by its exact Name, with its Specification and Pricing Unit, and ask for quantity, frequency, start and end dates, and renewal and notice days. Propose the Standard Price, and name any Price Options. When the Standard Price is `None` or a `(placeholder)`, there is no default: ask for the price, never invent one, and treat it as a price other than the Standard Price. Then apply the price gate:
   - the Standard Price is accepted as is;
   - a Price Option, or any other price at or above the Price Floor (any price at all when the floor is `None`), is accepted and recorded in step 7, an option as an option and any other price as a concession;
   - a price below the floor stops as **Below the floor** until the Floor Approver role approves it.
   Never offer a retired product (one named in `archive/products/`).
   - **Included products.** Propose every active included product (Standard Price `0.00`) on a New Order or Renewal, and on a Change Order only those the client's `# Contracted Products` does not hold. Each is one line at Quantity 1 and Unit Price `0.00` in the form's currency, with the product's Frequency; ask for its Start and End, renewal, and notice days. The operator may drop one; dropping writes no decision row. It needs no price decision, since `0.00` is its Standard Price.
   - **Default discounts.** For each line at the Standard Price whose product has `## Default Discounts`, test each condition against the line's Start and End (`Term of at least N months` holds when End is on or after Start plus N calendar months minus one day). When one or more hold, add one discount line directly under the product line for the qualifying discount with the highest percentage: the product's Name, Specification `Default discount: <Condition>`, the product line's Quantity, Unit, Frequency, Start, and End, and Unit Price minus the percentage of the Standard Price's amount, rounded half up to two decimals. It is pre-approved: no decision row and no Price Floor check. Whenever a line's price or dates change, test again: drop the discount line when no condition holds or the line leaves the Standard Price, and change it when another condition is now the best. A line at a Price Option or any other price carries no default discount; a cut deeper than the discount is such a price and goes through the gate above. When the operator wants a qualifying discount removed, remove it and record it in step 7.
3. **Settle the governing agreement and overrides.** By default the form names the current agreement: the URL `https://<Public Domain>/trust/master-subscription-agreement/` and the last release number in `system/legal/publications.md`, so the current published agreement and its appendices govern. Ask whether the form carries the Agreement Version override. If it does, take the release N the operator names, confirm it is a row of `system/legal/publications.md`, and use `https://<Public Domain>/trust/v<N>/master-subscription-agreement/`: release N then governs this form's services while its lines are in force, automatic renewals included. Ask for any other Permitted Override, check that the section it varies is one that Section 3.4 of `system/legal/master-subscription-agreement.md` lists when the form is drafted, and refuse any other as **Override outside Section 3.4**.
   - **Convenience exit.** For each override of Section 9.2 or 9.3 (alone or within Sections 9.2 through 9.4), on any form kind, ask whether its wording lets the client end a line of Contract Category `Subscription Software` or `Subscription Services` (on this form, or for a Change Order on the earlier signed form it changes) before the end of its Subscription Term for convenience. An override of Section 9.4 alone, for One-Time Services, is not asked about. When the answer is yes, it is a convenience-exit override: find the one active product whose `## Convenience Exit Flexibility` is `Yes`, and stop as **No flexibility product** when there is none. Otherwise propose that product as its own line in its Contract Category table, at its Standard Price, with Start and End proposed from the lines the right covers, and name its Price Options. Settle its quantity, dates, renewal, and notice days and run it through the price gate of step 2 like any line; a price below its floor is not approved by the gate here but only as the exception below.
   - **Pricing exception.** The operator may leave the flexibility line out, or price it below the flexibility product's Price Floor, only as a pricing exception: ask for the approval in so many words of a user whose role in `system/users.md` is the flexibility product's Floor Approver role, the user's email, and the reason. Without that approval, the line stays at or above its floor or the override leaves the form. Revisit this whenever an override or the flexibility line changes.
4. **Work out the totals.** Compute each Line Total and the totals per currency and Frequency, and the total contract value for a fixed term. A discount line's negative Line Total subtracts from its currency and Frequency's total and from the contract value; an included line adds nothing. Show the arithmetic, the discount lines included, and have the operator confirm each figure.
5. **Draft the form.** Build the form exactly as `formats/external/order-form.md` lays it out:
   - the lines grouped by each product's `## Contract Category`, each Product linked to `https://<Public Domain>/trust/products/<slug>/`, each discount line directly under its product line, and each included line printing `Included` in its Unit Price and Line Total cells in place of the zero amount;
   - the Governing Agreement part with the agreement's title, release number, and URL, and this clause word for word with the URL filled in: `By signing this Order Form, Customer accepts the Master Subscription Agreement at <URL>, which governs this Order Form.`
   - the Overrides part, or `None`;
   - Appendix A from each product's Specification and Deliverables.
   Publish it as a private Claude artifact for the operator to review. It is never written into the repository, not even under `tmp/`, and never shared from here.
6. **Play back.** Show the whole form, every figure, the governing agreement URL and whether it is pinned, and the decision rows step 7 will write. Ask the operator to confirm the form and to say when to export it. Revise and play back again until they do.
7. **Record the decisions.** Once the operator confirms the form, and before it is exported, append rows to `clients/<slug>/decision-log.md` as `formats/clients/decision-log.md` requires: `#` the next unused number, `Date` today as `YYYY-MM-DD`, Area `Contracted Products`, and Source `operator`.
   - For each line priced other than at the Standard Price, one row naming the product, the price, and whether it is a Price Option or a concession.
   - For each below-floor price the Floor Approver approved, one further row recording that approval and naming the approver, the product, the price, and the floor.
   - For each qualifying default discount the operator removed, one row naming the product, the condition, and that the discount was removed. An applied default discount, and a dropped included product, write no row.
   - For each convenience-exit override that leaves the flexibility line out or prices it below its floor, one row whose Decision opens `Pricing exception: convenience exit:` and names the form (`<YYYY-MM-DD>-<name>`), the override (the section it varies and that it lets the client end a subscription early for convenience), the approval in so many words, naming the approving user's email and the Floor Approver role, the price and the floor when the line is priced below it, and the reason. For a below-floor flexibility line this row is the floor approval row; the price row above is still written.
   - When the form carries the Agreement Version override, one row naming the pinned release N and that release N's agreement and appendices govern the form's services while its lines are in force; and one row per other Permitted Override, naming the section it varies.
   A row never holds a customer contact detail. Set `updated` to today and `updated_by` to the operator email. Run `python3 scripts/check.py <slug>`.
8. **Export.** Before exporting, check every convenience-exit override on the form: refuse the export as **Convenience exit unpriced** when it has neither the flexibility line at or above its floor nor its `Pricing exception: convenience exit:` row in `clients/<slug>/decision-log.md`, and go back to step 3. On the operator's word, save the form as `Order Forms/<YYYY-MM-DD>-<name>.pdf` in the client's own Drive folder, following the `google-drive` record, including its Refused upload rule: when the upload is refused, give the user the hand-off it names (the PDF, its local path, and that exact folder and file name) and have them save it there before step 9. Confirm the path.
9. **Walk through eSignature.** Tell the user, step by step, how to:
   - open the PDF in Google Docs;
   - request eSignature;
   - place a signature, name, and date field for each signatory;
   - add the customer signatory's email and send the request.
   The user sends; the agent never does.
10. **Draft the cover email.** Draft a short cover email in the user's Gmail as a draft, addressed to the customer signatory, naming the form, its total, and the offer expiry. It holds no payment card or bank number and no other client's data. It follows the `gmail` record's Attached wording and Refused attachment rules, so it never says the form is attached unless it is. The user reviews and sends it; the agent never sends. It ends with the booking footer from the `gmail` record, with the sender's own links; when it offers a meeting, it follows that record's meeting-length rule and tells the user the length chosen.
11. **Track the signature.** List the client's open asks with `python3 scripts/client-issues.py list --client <slug> --kind "Client Ask" --state open`. Unless one already tracks this form, open a Client Ask:
    `python3 scripts/client-issues.py open --client <slug> --kind "Client Ask" --area "Contracted Products" --role <operator's role> --summary "Sign order form <YYYY-MM-DD>-<name>" --issue "<form kind> sent for eSignature" --next-step "Customer signs; then run update-contracted-products with the signed PDF" --due <offer expiry> --default "the offer lapses"`
    Report the issue number.
12. **Verify.** Run `python3 scripts/check.py <slug>` and fix every error. Report the PDF path, the decision rows written, and the ask's issue number.

## Writes

- `clients/<slug>/decision-log.md`: one row per line priced other than at the Standard Price, one per below-floor price the Floor Approver approved, one per qualifying default discount removed, one `Pricing exception: convenience exit:` row per convenience-exit override without a flexibility line at or above its floor, and one per override.
- A private Claude artifact holding the draft form, never stored in the repository.
- `Order Forms/<YYYY-MM-DD>-<name>.pdf` in the client's Drive folder.
- A Gmail draft of the cover email.
- One open `Client Ask` GitHub client issue.

## Stops when

The form is confirmed and exported (by the agent, or by the user from the `google-drive` record's hand-off), the user has the eSignature steps and the cover-email draft, the Client Ask is open, and `python3 scripts/check.py <slug>` passes with zero errors. Or the run stops at an Entry condition, a missing product, a refused zero price, an unapproved below-floor price, a convenience-exit override with no flexibility product or with neither its line nor a pricing exception, or the operator's refusal, with no form exported.

## Never

- Never send an order form, a signature request, or an email, and never share the artifact.
- Never store an unsigned order form, or any draft of one, in the repository.
- Never put a payment card or bank number, a credential, a product's Price Options, Price Floor, Floor Approver, Default Discounts table, Convenience Exit Flexibility mark, Internal Notes, or Onboarding, or another client's data on a form; a discount line shows only the one discount applied.
- Never put a product that is not included on a form at `0.00`, never price an included product above `0.00`, never stack two default discounts or add one to a line not at the Standard Price, and never remove a qualifying default discount without a decision row.
- Never export a form whose convenience-exit override carries neither the flexibility line at or above its floor nor a `Pricing exception: convenience exit:` decision row, never put such an override on a form while no active product is the flexibility product, and never reprice a signed form.
- Never accept a price below a product's Price Floor without the Floor Approver role's approval in so many words, and never leave a price other than the Standard Price out of the decision log.
- Never invent a figure, a date, a party detail, or a term the operator did not give.
- Never offer a retired or uncatalogued product.
- Never draft a form while no Trust Center release is recorded, never change the governing-agreement clause, and never put an override on a form that varies a section the Master Subscription Agreement's Section 3.4 does not list.
- Never pin a product terms page to a release; only the agreement and its appendices are pinned, by the Agreement Version override.
- Never write the customer's address, signatory, or email into the repository.
- Never use `# Client Handling Notes` from `client.md` in anything the client sees; the notes are internal only.
- Never read, cite, or compare another client's folder, issues, or Drive folder.
