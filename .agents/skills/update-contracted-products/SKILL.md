---
name: update-contracted-products
description: Store one client's signed order form PDF as signed, read it, and update clients/<slug>/contracted-products.md with the product lines it adds, changes, or ends, after the operator confirms.
roles: sales, customer-success-manager
summary: Store a signed order form PDF and translate it into the client's contracted products.
---

# update-contracted-products

## When to use

Use this skill when a client has signed an order form, whether a first sale, a renewal, or a change order, and the operator has the signed PDF. `setup-client` hands each signed PDF it is given to this skill. A signed order form exists in the repository only as its PDF; this skill stores it and translates it into the client's `contracted-products.md`. Drafting an order form is `setup-order-form`'s work, and sending or negotiating one is out of scope; when the signed PDF of a form that skill drafted comes back, this skill closes the `Client Ask` that tracked its signature.

## Boundaries

- **Entry.** The operator names the client and gives the path of one signed order form PDF. `clients/<slug>/` exists and `system/work-layer.md` is `Enabled`.
- **Graduation.** The PDF is stored at `clients/<slug>/order-forms/<YYYY-MM-DD>-<name>.pdf` exactly as signed, the operator confirmed the changes, `contracted-products.md` holds them with that PDF as Source or Ended By, every gap is an open `Gap` client issue, and `python3 scripts/check.py <slug>` passes with zero errors.
- **Work layer disabled.** `system/work-layer.md` is `Disabled`. Stop before storing anything and point the operator to `setup-application`: gaps are GitHub client issues.
- **Not signed.** The PDF carries no signature or signed date. Stop and store nothing; unsigned drafts are never stored.
- **Already stored.** A PDF with the same signed date and name, or the same bytes, is already in `order-forms/`. Stop and name it; never overwrite a stored PDF.
- **Unreadable.** The PDF's text cannot be read. Stop and store nothing.
- **Missing product.** A line names something the catalog does not hold. Write the line with Product `None` and the signed wording in Specification, open a `Gap` client issue, and hand the product to a System Administrator, who adds it to the catalog through `update-product`.
- One client per run. Never read, cite, or compare another client's folder or issues.

## Inputs

- The client slug and the path of the signed PDF.
- A short kebab-case name for the file, proposed from the form (such as its order number or `renewal`) and confirmed.
- The operator's confirmation of the proposed changes, line by line.
- Operator email address, asked once if it is not known.

## Reads

- The signed PDF, read only to extract its text.
- `formats/clients/contracted-products.md`, `formats/system/product.md`, and `formats/system/work-layer.md` (the Client Issue Shape).
- `clients/<slug>/contracted-products.md` when it exists, `clients/<slug>/order-forms/`, `clients/<slug>/client.md`, and `clients/<slug>/decision-log.md`.
- `system/products/` and the names in `archive/products/`, and the releases in `system/legal/publications.md`.
- This client's open issues, through `python3 scripts/client-issues.py list --client <slug>`.

## Procedure

1. **Check entry.** Confirm the client folder exists and the work layer is `Enabled`. Read the PDF's text. Stop if it is unsigned, unreadable, or already stored.
2. **Store the PDF.** Propose the file name `<signed date>-<name>.pdf` and copy the PDF byte for byte to `clients/<slug>/order-forms/`. Never edit, crop, re-save, or rename it later.
3. **Translate the form.** For each product line the form states, draft one row with the columns of `# Contracted Products`: the catalog Name the line names (exact, or `None` when missing), the form's wording as Specification, Quantity, Ceiling, Unit, Unit Price with currency, Frequency, Starts, Ends, Renewal, Notice Days, this PDF as Source, and the Agreement. Take the Agreement from the form's governing-agreement part: `Release N` when it names the current Master Subscription Agreement under release N, or `Release N Pinned` when it carries the Agreement Version override naming release N's URL; N must be a row of `system/legal/publications.md`. When the form names no agreement, Agreement is `None`. Split a bundled line into one row per product. Take every value from the PDF; a value it does not state is `None`. A retired product may not be added on a new line: treat it as missing.
   - **No agreement named.** When the form names no agreement and `system/legal/publications.md` records a release published on or before the form's signed date, the form was signed after order forms began naming the agreement: Agreement is `None` and step 7 opens a `Gap`. A form signed before the first release is not flagged.
   - **Agreement unclear.** When the form names a release that is not a row of `system/legal/publications.md`, or its release number and URL disagree (a pinned URL `/trust/v<N>/` naming another N, or a release URL without the override), Agreement is `None` and step 7 opens a `Gap` quoting the form's wording.
4. **Reconcile with what is in force.** Compare the draft with `# Contracted Products`. A line this form replaces or cancels moves to `# Ended Products` with Ended set to the form's effective date (or signed date when it states none) and Ended By set to this PDF; it keeps its own Agreement unchanged. Lines this form does not touch stay as they are. A line past its Ends date with Renewal `Does Not Renew` moves to `# Ended Products` with Ended By `Term End`.
5. **Play back the changes.** Show a before and after table: each line added, changed (as an end plus an add), ended, and unchanged, with the PDF wording beside each value. Wait for the operator's confirmation. Revise on the operator's word, but never to a value the PDF does not state.
6. **Write.** Create or update `clients/<slug>/contracted-products.md` with the client header (`format: clients/contracted-products`, the format's current version) and the three sections in order. Set `updated` to today and `updated_by` to the operator email; on a new file also set `created` and `created_by`.
7. **Open gaps.** For each `None` that the format requires a value for in practice (a missing product, price, quantity, or term, or a missing or unclear agreement on a form signed on or after the first release's date), open a `Gap` with `python3 scripts/client-issues.py open --client <slug> --kind Gap --area "Contracted Products" --role <owning role> --summary "<line and field>" --issue "<what the PDF does not state>" --next-step "<who does what>"`, unless an open issue already covers it. For a missing product, hand it to a System Administrator for `update-product`; only that role runs it.
8. **Close the signature ask.** List the client's open asks with `python3 scripts/client-issues.py list --client <slug> --kind "Client Ask"`. When one with Area `Contracted Products` tracks the signature of this form (its title names the form `setup-order-form` exported), show it and, on the operator's word, close it with `python3 scripts/client-issues.py close --client <slug> --number <n> --no-decision --resolution "Signed; stored as order-forms/<file> and recorded in contracted-products.md"`. The signature is recorded in `contracted-products.md`, not as a decision row. When no open ask tracks this form, as for a form made by hand, skip this step.
9. **Verify.** Run `python3 scripts/check.py <slug>` and fix every error. Report the stored file name, the lines added, changed, and ended, the issue numbers opened, and the ask closed.

## Writes

- `clients/<slug>/order-forms/<YYYY-MM-DD>-<name>.pdf`, once, exactly as signed.
- `clients/<slug>/contracted-products.md`.
- `Gap` client issues in GitHub, and the closing of the order form's signature `Client Ask`, only through `scripts/client-issues.py`.

## Stops when

The PDF is stored, the confirmed changes are written, every gap is an open client issue, the order form's signature `Client Ask` is closed when one tracked it, and `python3 scripts/check.py <slug>` passes with zero errors. Or entry fails (work layer disabled, unsigned, unreadable, or already stored) with nothing written.

## Never

- Never edit, redact, rename, overwrite, or delete a stored PDF.
- Never store an unsigned draft, and never draft, send, or negotiate an order form; drafting is `setup-order-form`'s.
- Never write a Markdown copy of an order form; only product lines go into `contracted-products.md`.
- Never invent a product, price, quantity, or term. Write `None` and open a `Gap` client issue.
- Never edit or remove a row of `# Ended Products`.
- Never write a contact detail or a staff member's name into `contracted-products.md`, or a card or bank number into any Markdown file.
- Never read, cite, or compare another client's folder or issues.
