---
name: update-product
description: Add, edit, or retire one item in the optional products and services catalog by interviewing the operator for every field the format requires, then record it in system/products-and-services.md.
roles: system-administrator, sales
summary: Add, edit, or retire one catalog product or service by interviewing for every required field.
---

# update-product

## When to use

Use this skill when the operator wants to add a product or service to the catalog, change an existing one, or retire one. `setup-application` offers the catalog once and hands each item to this skill. A price negotiated for one client belongs in that client's order form, never here.

## Boundaries

- **Entry.** The operator names the action (add, edit, or retire) and the item. The catalog is optional: when `system/products-and-services.md` does not exist, adding the first item creates it.
- **Graduation.** The item's record is complete, the operator confirmed the playback, and `python3 scripts/check.py` passes with zero errors.
- **Retire.** Set `## Status` to `Retired`. The item stays in the file and cannot be added to a new order form.
- **Client fact.** The operator supplies a client name or a price negotiated for one client. Refuse to record it and point to that client's `order-form.md`.
- Never ask the operator for a fact the repository already holds.

## Inputs

- Action, item name, and the operator's answers to each field.
- Operator email address, asked once if it is not known.

## Reads

- `formats/system/products-and-services.md` and, when it exists, `system/products-and-services.md`.
- `formats/clients/order-form.md` and any `clients/*/order-form.md` line items that cite the item, to see what an edit or retirement affects.
- `system/README.md`.

## Procedure

1. **Resolve the action.** For an edit or retire, find the item by its exact `#` heading and show its current record. For an add, confirm the name is not already used.
2. **Interview field by field.** Ask for each field the format requires and propose a recommended answer wherever the repository or an earlier answer supports one: overview (client-facing, usable verbatim on an order form), specification (one paragraph, no line breaks or pipes), deliverables, client responsibilities, service limits, exclusions, pricing model, pricing unit, list price (a number and currency code, or `None` when always negotiated), and frequency. Use `None` only for client responsibilities, service limits, exclusions, and list price, and only after the operator confirms there is nothing to say. Keep asking while a required answer is missing.
3. **Warn about edits and retirements.** Changing the specification does not alter an existing order form. When a retired item appears in an existing order form, say so; the order form keeps it.
4. **Play back the record.** Show the complete record and wait for the operator's confirmation.
5. **Write the record.** Write or update the item with the format's sections in order. Set `updated` to today and `updated_by` to the operator email. When the file is new, write the system header, add its row to `system/README.md`, and set `created` and `created_by`.
6. **Verify.** Run `python3 scripts/check.py` and fix every error.

## Writes

- `system/products-and-services.md`, and `system/README.md` when the file is new.

## Stops when

The operator confirmed the record, it is written, and `python3 scripts/check.py` passes with zero errors, or the operator stops and nothing is written.

## Never

- Never write a client name, a price negotiated for one client, or any other client fact into the catalog.
- Never delete an item. Retire it.
- Never invent a deliverable, limit, exclusion, or price the operator did not state.
- Never store a credential or payment detail in the catalog.
