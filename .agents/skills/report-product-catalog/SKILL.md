---
name: report-product-catalog
description: Render the product catalog in system/products/ as one private, browsable Claude artifact (an overview, a catalog-at-a-glance list, and one page per product with every field), republished at the same stable URL on each run, without changing any product.
roles: system-administrator, sales, customer-success-manager, onboarding
summary: Publish the product catalog as one private, browsable internal page, republished at the same URL on each run.
---

# report-product-catalog

## When to use

Use this skill when someone needs to browse what the organization sells, compare products, or link a colleague to one product's page. It builds an internal page from `system/products/*.md` and republishes the same artifact each run, so its URL stays stable. `update-product` offers it after a product changes. It is internal: it is not the client-facing product terms. Those are published to the Trust Center by `update-legal-documents` `publish`. It is never a proposal or a client deliverable.

## Boundaries

- **Entry.** `system/products/` holds at least one product file. The operator is a user with one of this skill's roles.
- **Graduation.** The artifact is published or republished, private to its owner, with every current product. Its URL is on the `Browsable catalog:` line of `system/products/README.md`. `python3 scripts/check.py` passes.
- **Empty catalog.** `system/products/` holds no product. Say so and stop; nothing is published.
- **Cannot republish.** The URL on the README line names an artifact the operator cannot republish, such as one they do not own or one that was deleted. Ask the operator whether to publish a new artifact, and record its URL only on their word.
- **Invalid product.** `python3 scripts/check.py` reports an error in a product file. Report it and stop; a page is never built from a product that fails its format.
- Read-only on the catalog: the only repository change is the URL line.

## Inputs

- None beyond the operator's request, and the operator's word when the recorded artifact cannot be republished.

## Reads

- `formats/system/product.md`, for the fields, their order, and the vocabularies.
- Every `system/products/<slug>.md`, and `system/products/README.md` for the recorded URL. Retired products in `archive/products/` are left out.

## Procedure

1. **Check entry.** Run `python3 scripts/check.py` and stop on any error in `system/products/`. Read every product file.
2. **Build the page.** One self-contained HTML document with a left navigation listing every page and breadcrumbs on every page (`Catalog › <page>`):
   - **How the catalog works.** What a product file holds, where it lives, who changes it (a System Administrator, through `update-product`), how a retired product leaves the catalog, which fields are public product terms in the Trust Center and which stay internal, how the price gate works (Standard Price, Price Options, Price Floor, Floor Approver), how default discounts apply on an order form, what an included product (Standard Price `0.00`) is, and what the convenience exit flexibility product is and when an order form must carry it. Take this from `formats/system/product.md`, never from memory.
   - **Catalog At A Glance.** Every product in `system/products/`, grouped by Contract Category, each with its Name linked to its page, its Description's first sentence, its Pricing Model, and its Standard Price, marked `Included` for an included product and `Convenience exit flexibility` for the flexibility product.
   - **One page per product.** Every field of the format in the format's order, with the values exactly as the file holds them: `None` shown as `None`, tables as tables, a bundled Deliverables item linked to that product's page when the product is current, and shown as its slug, unlinked and marked retired, when it is in `archive/products/`. Price Options, Price Floor, Floor Approver, Default Discounts, Convenience Exit Flexibility, Onboarding, and Internal Notes are marked **Internal**. The page footer names the file path it came from.
   It holds no client name, no client price, and nothing from `clients/`.
3. **Publish.** When `system/products/README.md` records a URL, republish that same artifact with the new page; when it cannot be republished, follow **Cannot republish**. Otherwise, publish a new private artifact titled `Product Catalog`. It stays private to its owner; never share it from here.
4. **Record the URL.** When the URL is new, or the README has none, set the line `Browsable catalog: <URL>` directly under the README's first paragraph, replacing `Browsable catalog: None`. Leave the inventory table unchanged. Run `python3 scripts/check.py`.
5. **Report.** Give the URL, the number of products, and any product whose Standard Price is `None` or a placeholder.

## Writes

- The private `Product Catalog` artifact, published or republished.
- The `Browsable catalog:` line of `system/products/README.md`, only when its URL changes.

## Stops when

The artifact is published with every current product, the README line holds its URL, and `python3 scripts/check.py` passes. Or the catalog is empty or invalid, with nothing published.

## Never

- Never edit a product file or the inventory table; this skill only reads the catalog.
- Never include a retired product, a client name, a client's price, or anything from `clients/`.
- Never share the artifact or make it public; it stays private until a person shares it.
- Never invent a value. A field the file leaves `None` is shown as `None`.
- Never present this page to a client as product terms; those are the Trust Center pages.
