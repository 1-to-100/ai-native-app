---
name: update-product
description: Add, edit, or retire one product in the optional product catalog by interviewing the operator for every field the format requires, then record it as system/products/<slug>.md.
roles: system-administrator
group: system-administrator
summary: Add, edit, or retire one catalog product by interviewing for every required field.
---

# update-product

## When to use

Use this skill when the operator wants to add a product to the catalog, change an existing one, or retire one. `setup-application` offers the catalog once and hands each product to this skill, and `update-contracted-products` hands over a product a signed order form names that the catalog does not hold. A price negotiated for one client belongs in that client's signed order form and `contracted-products.md`, never here. Only a System Administrator runs this skill: the catalog's client-facing fields are the product terms the organization publishes.

## Boundaries

- **Entry.** The operator names the action (add, edit, or retire) and the product. The catalog is optional: adding the first product writes the first file in `system/products/`.
- **Graduation.** The product file is complete, the operator confirmed the playback, `system/products/README.md` matches the files, and `python3 scripts/check.py` passes with zero errors.
- **Retire.** Move `system/products/<slug>.md` unchanged to `archive/products/<slug>.md`, remove its row from `system/products/README.md`, and add a row to `archive/README.md` with today's date and the operator's reason. A retired product cannot be named on a new contracted line; an existing line naming it stays.
- **Public terms.** The Name, Description, Deliverables, Client Responsibilities, Service Limits, and Exclusions are published at `https://<Public Domain>/trust/products/<slug>/` the next time `update-legal-documents` runs `publish`, and a retired product's page stays up, marked as no longer sold. Write them for a client to read. The price, price options, price floor, floor approver, default discounts, convenience exit flexibility mark, pricing model and unit, specification, onboarding, and internal notes are never published.
- **Included or priced.** A product whose Standard Price is `0.00 <currency> <Frequency>` is an included product, which every new and renewal order form proposes at no charge. While any client's `# Contracted Products` names the product, refuse an edit that turns it from included to priced or from priced to included, and propose retiring it and adding a new product instead, so a signed line keeps naming what was signed.
- **Flexibility product.** At most one product in `system/products/` has `## Convenience Exit Flexibility` `Yes`: its Standard Price is the policy price of a client's right to end a subscription early for convenience, and `setup-order-form` proposes it whenever a form lets a client do so. When the operator marks a second product `Yes`, say which product holds the mark and ask which one keeps it; moving the mark is an edit to both files.
- **Published-terms review.** On an add, and on an edit that changes any of the five published sections (Description, Deliverables, Client Responsibilities, Service Limits, Exclusions), a fresh-context subagent reviews those sections before the playback. The subagent proposes and the operator decides: no suggestion is applied without the operator's acceptance. An edit that changes none of the five sections, and a retirement, skip the review. No record of the findings is kept.
- **Client fact.** The operator supplies a client name or a price negotiated for one client. Refuse to record it and point to `update-contracted-products` for that client.
- Never ask the operator for a fact the repository already holds.

## Inputs

- Action, product name, and the operator's answers to each field.
- Operator email address, asked once if it is not known.

## Reads

- `formats/system/product.md`, `system/products/README.md`, the files in `system/products/`, and the names in `archive/products/`.
- The `# Contracted Products` rows of `clients/*/contracted-products.md` that name the product, only to say whether an edit or retirement affects a contracted line. No client fact is copied out of them.
- The process headings in `process/`, so `## Onboarding` resolves.
- `system/user-roles.md`, so `## Floor Approver` names an `Active` role.
- The defined terms under `## 1. Definitions` of `system/legal/master-subscription-agreement.md`, and the five published sections of the other files in `system/products/`, only to give them to the published-terms review.

## Procedure

1. **Resolve the action.** For an edit or retire, find the product by its exact Name and show its file. For an add, propose a slug from the Name and confirm that neither the Name (ignoring case) nor the slug is used in `system/products/` or `archive/products/`.
2. **Interview field by field.** Ask for each section the format requires and propose a recommended answer wherever the repository or an earlier answer supports one: description (client-facing), specification (one line, no pipes), pricing model, contract category (Subscription Software, Subscription Services, or One-Time Services: how the Master Subscription Agreement treats the product, and the group its order-form lines fall in), pricing unit, standard price (`<amount> <currency> <Frequency>`, marked ` (placeholder)` while not set, or `None` when always negotiated), price options (pre-approved list prices any order form may use, each a label and a price in the same syntax, or `None`), price floor (the lowest price an order form may carry without approval, or `None`), floor approver (the role whose approval a price below the floor needs: propose only an `Active` role from `system/user-roles.md`, required when there is a floor and `None` when there is none), default discounts (each a condition from the format's Discount Conditions, today only `Term of at least <N> months`, and a whole-number percentage of the Standard Price from 1% to 99%, or `None`), convenience exit flexibility (`Yes` only for the one product whose price is the policy price of letting a client end a Subscription Software or Subscription Services line before the end of its term for convenience, otherwise `No`; propose `No`), deliverables, client responsibilities, service limits, exclusions, onboarding (a process in `process/`, which opens at Task 1, or a process task written `<Process Name>: Task N: <Task Name>`, or `None`), and internal notes. For a product included at no charge in every order (such as a planning meeting or a quarterly review), the standard price is `0.00 <currency> <Frequency>` and price options, price floor, floor approver, and default discounts are `None`; ask whether the product is included before asking for its prices. Use `None` only where the format allows it, and only after the operator confirms there is nothing to say. Keep asking while a required answer is missing.
3. **Check the price gate.** The options, the floor, and a set Standard Price use one currency and one Frequency, and no option and no Standard Price is below the floor. No option and no floor is `0.00`; only an included product's Standard Price is. Each default discount's condition is unique, and default discounts are `None` when the Standard Price is `None` or the product is included. A product marked convenience exit flexibility `Yes` has a set Standard Price (not `None`, a placeholder, or `0.00`), a Price Floor and Floor Approver, and default discounts `None`, and no other active product is marked `Yes`. Say so and ask again when an answer breaks this. Tell the operator that a price below the floor on an order form waits for a user holding the Floor Approver role, and that any price other than the Standard Price, a Price Option included, is recorded as a decision row in the client's `decision-log.md`. Tell them that a default discount is applied automatically, as its own line under a product line at the Standard Price whose term meets the condition (the highest qualifying percentage only), needs no approval and is not compared with the floor, and that removing it from a form needs a decision row. For the flexibility product, tell them that `setup-order-form` proposes it as its own line on any form that lets the client end a subscription early for convenience, and that leaving it out or pricing it below its floor needs the Floor Approver role's approval recorded as a `Pricing exception: convenience exit:` decision row.
4. **Warn about edits and retirements.** Editing a product never changes what a client contracted: the signed PDF and the client's `contracted-products.md` keep the signed wording, and a changed default discount applies only to forms drafted after it. When a contracted line names a product being retired, say so; the line keeps it. When the edit would change the product between included and priced while a contracted line names it, stop as **Included or priced**.
5. **Review the published sections.** On an add, or on an edit that changed any of the five published sections, give a fresh-context subagent only: the product's Description, Deliverables, Client Responsibilities, Service Limits, and Exclusions as drafted (all five, even when the edit changed one); the defined terms under `## 1. Definitions` of `system/legal/master-subscription-agreement.md`; and the same five sections of every other product in `system/products/`, each under its Name. Never give it a client folder, a price, or any unpublished field. It returns a list of suggestions, each naming the section, quoting the text, giving one reason (Clarity, Defined term not used by name, Deliverable not measurable, or Inconsistent with <the other product's Name>), and proposing a rewrite. A rewrite only rewords: it never adds a deliverable, limit, exclusion, or fact the operator did not state, never adds a price or internal text, and where a fix would need such a fact it flags the gap and asks the operator a question in place of a rewrite. Walk the suggestions one at a time; the operator accepts or rejects each, and an answered gap question is an operator answer. Apply each accepted rewrite to the draft and leave rejected text unchanged. When no subagent can be started, run the review yourself from only those inputs and say so. An empty list ends the review. Skip this step for an edit that changed none of the five sections and for a retirement.
6. **Play back the file.** Show the complete product file, or for a retirement the move and the inventory rows, and wait for the operator's confirmation.
7. **Write.** For an add or edit, write `system/products/<slug>.md` with the system header (`title` equal to the Name, `format: system/product`, the format's current version) and the format's sections in order, and add or update its row in `system/products/README.md`. For an add or edit, set `updated` to today and `updated_by` to the operator email; on a new file also set `created` and `created_by`. For a retirement, move the file unchanged with `git mv` and update both inventories.
8. **Verify.** Run `python3 scripts/check.py` and fix every error. When a published field changed or the product was added or retired, tell the operator the Trust Center shows the change only after the next `update-legal-documents` `publish` run, and offer it. Then offer to republish the internal browsable catalog with `report-product-catalog`, so its pages match the files.

## Writes

- `system/products/<slug>.md` and `system/products/README.md`.
- On retirement: `archive/products/<slug>.md` (moved unchanged) and `archive/README.md`.

## Stops when

The operator decided every published-terms suggestion (on an add or a published-section edit), confirmed the file or the retirement, it is written, and `python3 scripts/check.py` passes with zero errors, or the operator stops and nothing is written.

## Never

- Never write a client name, a price negotiated for one client, or any other client fact into the catalog.
- Never delete a product file. Retire it by moving it to `archive/products/`.
- Never reuse a retired product's Name or slug.
- Never invent a deliverable, limit, exclusion, price, price option, price floor, floor approver, default discount, or convenience exit flexibility mark the operator did not state, and never mark a second active product as the flexibility product.
- Never store a credential or payment detail in the catalog.
- Never apply a published-terms suggestion the operator did not accept, and never write the file before the review is finished.
- Never give the published-terms reviewer a client folder, a price, or an unpublished field.
