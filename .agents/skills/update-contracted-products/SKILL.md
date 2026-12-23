---
name: update-contracted-products
description: Store one client's signed order form PDF as signed, read it, and update clients/<slug>/contracted-products.md with the product lines it adds, changes, or ends, and open the onboarding runs each newly bought product names, after the operator confirms; or, in notice mode, draft an unsent renewal or ending notice for one contracted line and track it as a Client Ask.
roles: sales, customer-success-manager, onboarding
summary: Record a signed order form PDF in contracted products, open a new product's onboarding runs, or draft a renewal notice for one line.
---

# update-contracted-products

## When to use

Use this skill when a client has signed an order form, whether a first sale, a renewal, or a change order, and the operator has the signed PDF. `setup-client` hands each signed PDF it is given to this skill. A signed order form exists in the repository only as its PDF; this skill stores it and translates it into the client's `contracted-products.md`. When the form adds a catalog product the client does not already hold, it also opens the runs that product's `## Onboarding` names in the client's `process-runs.md`, so a newly bought product is never set up ad hoc. Drafting an order form is `setup-order-form`'s work, and sending or negotiating one is out of scope; when the signed PDF of a form that skill drafted comes back, this skill closes the `Client Ask` that tracked its signature.

It has two modes. `record` (the default) stores and translates a signed PDF. `notice` drafts the notice for one line that `report-client-status` flags under Renewal Notices: a line whose notice deadline is near or passed, or a line about to end without renewing.

## Boundaries

- **Modes.** `record` follows steps 1 to 10 of the Procedure; `notice` follows steps N1 to N5. A `notice` run writes nothing to `contracted-products.md`: fees and terms change only through a newly signed order form.
- **Entry (`notice`).** The operator names the client and one line of its `# Contracted Products`, by Product and Specification (and Ends when that is not enough). `clients/<slug>/` exists and `system/work-layer.md` is `Enabled`. The line's Ends, Renewal, and Notice Days are not `None`; when one is, stop and point to a `Gap` for it. The line meets a Renewal Notices flag of `report-client-status` by the same arithmetic (notice deadline within today through today plus 30, or passed while Ends is today or later; or Ends within today through today plus 30 with Renewal `Manual Renewal` or `Does Not Renew`); when it meets neither, stop.
- **Graduation (`notice`).** The operator confirmed the draft, one unsent draft is in the client's Gmail thread under its label, and one open `Client Ask` tracks the notice. Nothing in the repository changed.
- **Notice already tracked (`notice`).** An open `Client Ask` with Area `Contracted Products` whose title begins `Renewal notice:` and names this line already covers it. Show it and stop; never open a second one. The signature ask `setup-order-form` opens (`Sign order form ...`) is not a notice ask.
- **No thread or label (`notice`).** The client has no Gmail label, or no existing thread under it. Stop and ask the operator where the client's thread is; never start a thread under another client's label or guess an address.
- **Entry.** In `record`, the operator names the client and gives the path of one signed order form PDF, or, for an `Internal` folder, states the lines. `clients/<slug>/` exists and `system/work-layer.md` is `Enabled`.
- **Internal folder (`record`).** The client's `client.md` `## Account Type` is `Internal`. There is no signed order form: skip steps 1, 2, and 9, take each line from the operator's word instead of a PDF, and record it with Unit Price `0.00 <ISO 4217 code>`, Source `Internal`, Agreement `None`, and Bills From `Starts`, with no default discount row, and with `Internal` in place of the order form file name in an onboarding run's Status Notes; a line the operator ends moves to `# Ended Products` with Ended By `Internal`. Every other step, including opening onboarding runs for a new purchase, works as for any client. A signed PDF given for an `Internal` folder is not stored: stop and ask whether the Account Type is wrong (changed only through a `decision-log.md` row, `formats/clients/client.md`).
- **Billing start (`record`).** The operator says billing for a line whose Bills From is `On Confirmation` has started, and gives the date the client confirmed. Store nothing and change no line: append one `decision-log.md` row with the next `#`, today's date, Area `Contracted Products`, Decision `Billing starts <YYYY-MM-DD>: <Product, or the Specification when Product is None>, order form <the line's Source>.`, and Source `operator` (`formats/clients/decision-log.md`), update the header, run `python3 scripts/check.py <slug>`, and stop. The next Billing Review lists the line as billable from that date.
- **Internal folder (`notice`).** No renewal notice is drafted for an `Internal` folder. Stop and say so.
- **Graduation (`record`).** The PDF is stored at `clients/<slug>/order-forms/<YYYY-MM-DD>-<name>.pdf` exactly as signed, the operator confirmed the changes, `contracted-products.md` holds them with that PDF as Source or Ended By, every confirmed onboarding run is open in `process-runs.md`, every gap is an open `Gap` client issue, and `python3 scripts/check.py <slug>` passes with zero errors.
- **Work layer disabled.** `system/work-layer.md` is `Disabled`. Stop before storing anything and point the operator to `setup-application`: gaps are GitHub client issues.
- **Not signed.** The PDF carries no signature or signed date. Stop and store nothing; unsigned drafts are never stored.
- **Already stored.** A PDF with the same signed date and name, or the same bytes, is already in `order-forms/`. Stop and name it; never overwrite a stored PDF.
- **Unreadable.** The PDF's text cannot be read. Stop and store nothing.
- **Missing product.** A line names something the catalog does not hold. Write the line with Product `None` and the signed wording in Specification, open a `Gap` client issue, and hand the product to a System Administrator, who adds it to the catalog through `update-product`.
- **New purchase (`record`).** A line this form adds whose Product is a catalog product that is not the Product of any row of `# Contracted Products` as it stood before this form. A renewal, or a change of price, quantity, or term, of a product in force is not a new purchase, even when the form ends the old line and adds a replacing one; a product found only in `# Ended Products` is a new purchase again; several lines of one product on one form count once, a default discount row with its product line. A line with Product `None`, or a product whose `## Onboarding` is `None`, opens nothing. Runs open when the form is recorded, whatever the line's Starts date.
- **Onboarding run already in flight (`record`).** A `# In Flight` row of the same process already exists for this client, or two Onboarding entries of this form's new purchases name one process. Open no second run: report it, and on the operator's word add the product and order form to that run's `Status Notes` (with `Updated` today) or leave it.
- **Onboarding entry does not resolve (`record`).** An Onboarding entry names no process or task in `process/`. Open nothing for it, report it, and hand the product to a System Administrator for `update-product`.
- One client per run. Never read, cite, or compare another client's folder or issues.

## Inputs

- The mode: `record` (the default) or `notice`.
- In `record`: the client slug and the path of the signed PDF.
- In `notice`: the client slug, the line (Product and Specification), and the operator's confirmation of the draft.
- In `record`: a short kebab-case name for the file, proposed from the form (such as its order number or `renewal`) and confirmed, and the operator's confirmation of the proposed changes, line by line, and of the onboarding runs to open.
- Operator email address, asked once if it is not known.

## Reads

- The signed PDF, read only to extract its text.
- `formats/clients/contracted-products.md`, `formats/clients/process-runs.md`, `formats/system/product.md`, and `formats/system/work-layer.md` (the Client Issue Shape).
- `clients/<slug>/contracted-products.md` when it exists, `clients/<slug>/order-forms/`, `clients/<slug>/client.md`, `clients/<slug>/process-runs.md`, and `clients/<slug>/decision-log.md`.
- `system/products/` (including each new purchase's `## Onboarding`) and the names in `archive/products/`, and the releases in `system/legal/publications.md`.
- The lifecycle stage files in `process/`, for each Onboarding entry's process, its entry task, and that task's `#### Type` and `#### Owner Role`.
- This client's open issues, through `python3 scripts/client-issues.py list --client <slug>`.
- In `notice`: the `gmail` record in `system/external-systems.md`, and this client's Gmail label and existing thread only.

## Procedure

1. **Check entry.** Confirm the client folder exists and the work layer is `Enabled`. Read the PDF's text. Stop if it is unsigned, unreadable, or already stored.
2. **Store the PDF.** Propose the file name `<signed date>-<name>.pdf` and copy the PDF byte for byte to `clients/<slug>/order-forms/`. Never edit, crop, re-save, or rename it later.
3. **Translate the form.** For each product line the form states, draft one row with the columns of `# Contracted Products`: the catalog Name the line names (exact, or `None` when missing), the form's wording as Specification, Quantity, Ceiling, Unit, Unit Price with currency, Frequency, Starts, Ends, Renewal, Notice Days, this PDF as Source, and the Agreement. Take the Agreement from the form's governing-agreement part: `Release N` when it names the current Master Subscription Agreement under release N, or `Release N Pinned` when it carries the Agreement Version override naming release N's URL; N must be a row of `system/legal/publications.md`. When the form names no agreement, Agreement is `None`. Split a bundled line into one row per product. Take every value from the PDF; a value it does not state is `None`. A retired product may not be added on a new line: treat it as missing.
   - **Bills From.** When the form states when billing for the line begins, take it: on the start date is `Starts`, a stated date is that `YYYY-MM-DD`, and a condition such as go-live or the client's confirmation is `On Confirmation`. When the form is silent, ask the operator at step 5, defaulting to `Starts`; the answer never contradicts the form. A default discount row takes its product line's Bills From.
   - **Included line.** A line whose Unit Price and Line Total print `Included` is recorded with Unit Price `0.00 <ISO 4217 code>` in the form's currency. Its Product must be an included product (Standard Price `0.00`); when the catalog product it names is not included, Unit Price is `None` and step 8 opens a `Gap` quoting the form.
   - **Discount line.** A line `Default discount: <Condition>` under a product line is its own row: the product's Name, Specification exactly as the form prints it, the product line's Quantity, Unit, Frequency, Starts, Ends, Renewal, and Notice Days as the form states them, and the negative Unit Price the form shows (`-<amount> <ISO 4217 code>`). Record the discount the signed form shows, even when the catalog's Default Discounts have changed since; never add one it does not show.
   - **No agreement named.** When the form names no agreement and `system/legal/publications.md` records a release published on or before the form's signed date, the form was signed after order forms began naming the agreement: Agreement is `None` and step 8 opens a `Gap`. A form signed before the first release is not flagged.
   - **Agreement unclear.** When the form names a release that is not a row of `system/legal/publications.md`, or its release number and URL disagree (a pinned URL `/trust/v<N>/` naming another N, or a release URL without the override), Agreement is `None` and step 8 opens a `Gap` quoting the form's wording.
4. **Reconcile with what is in force.** Compare the draft with `# Contracted Products`. A line this form replaces or cancels moves to `# Ended Products` with Ended set to the form's effective date (or signed date when it states none) and Ended By set to this PDF; it keeps its own Agreement unchanged. Lines this form does not touch stay as they are. A default discount row follows its product line: when that line ends, its discount row ends with the same Ended and Ended By. A line past its Ends date with Renewal `Does Not Renew` moves to `# Ended Products` with Ended By `Term End`. Mark each **New purchase** (see Boundaries), and for each one whose product's `## Onboarding` is not `None`, draft one onboarding run per entry: an entry naming a process enters at its Task 1, and an entry `<Process Name>: Task N: <Task Name>` enters at that task. Set aside any entry that meets **Onboarding run already in flight** or **Onboarding entry does not resolve**.
5. **Play back the changes.** Show a before and after table: each line added, changed (as an end plus an add), ended, and unchanged, with the PDF wording beside each value and each new line's Bills From with where it came from (the form, or the operator's word when the form is silent). Below it, list the onboarding runs to open (product, process, entry task and its Type, Responsible) and each entry set aside with its reason, or say that none open. Wait for the operator's confirmation. Revise on the operator's word, but never to a value the PDF does not state.
6. **Write.** Create or update `clients/<slug>/contracted-products.md` with the client header (`format: clients/contracted-products`, the format's current version) and the three sections in order. Set `updated` to today and `updated_by` to the operator email; on a new file also set `created` and `created_by`.
7. **Open onboarding runs.** For each confirmed onboarding run, add one row to `# In Flight` of `clients/<slug>/process-runs.md` (replacing `None`): `#` the next integer unused across `# In Flight` and `# Completed`, `Opened` and `Updated` today, `Process` the exact process heading, `Task` the entry task's `Task N: <Name>` heading, `Responsible` that task's first Owner Role slug when the task is `Manual` or `Agent Interactive`, or `Agent` for any other Type (`formats/clients/process-runs.md`), and `Status Notes` `Onboarding <product name>, order form <file name>`, with the stored PDF's file name. For an entry set aside as already in flight, make only the change the operator chose. Set the file header's `updated` to today and `updated_by` to the operator email. Opening a run writes no decision row. When no run opens and nothing changes, leave the file untouched.
8. **Open gaps.** For each `None` that the format requires a value for in practice (a missing product, price, quantity, or term, or a missing or unclear agreement on a form signed on or after the first release's date), open a `Gap` with `python3 scripts/client-issues.py open --client <slug> --kind Gap --area "Contracted Products" --role <owning role> --summary "<line and field>" --issue "<what the PDF does not state>" --next-step "<who does what>"`, unless an open issue already covers it. For a missing product, hand it to a System Administrator for `update-product`; only that role runs it.
9. **Close the signature ask.** List the client's open asks with `python3 scripts/client-issues.py list --client <slug> --kind "Client Ask"`. When one with Area `Contracted Products` tracks the signature of this form (its title names the form `setup-order-form` exported), show it and, on the operator's word, close it with `python3 scripts/client-issues.py close --client <slug> --number <n> --no-decision --resolution "Signed; stored as order-forms/<file> and recorded in contracted-products.md"`. The signature is recorded in `contracted-products.md`, not as a decision row. When no open ask tracks this form, as for a form made by hand, skip this step.
10. **Verify.** Run `python3 scripts/check.py <slug>` and fix every error. Report the stored file name, the lines added, changed, and ended, the onboarding runs opened and those set aside, the issue numbers opened, and the ask closed.

In `notice` mode:

N1. **Read the line.** Read the named row of `# Contracted Products`. Compute the notice deadline as Ends minus Notice Days, and what happens at Ends: `Auto-Renew` renews automatically for a further term, `Manual Renewal` ends unless a new order form is signed, and `Does Not Renew` ends. Stop unless the line meets a Renewal Notices flag (see **Entry (`notice`)**). Read `clients/<slug>/client.md` for the client's contact to address; the recipient comes from it only. List the client's open asks with `python3 scripts/client-issues.py list --client <slug> --kind "Client Ask" --state open` and stop as **Notice already tracked** when one covers the line.
N2. **Draft the notice.** Draft one email in the client's existing Gmail thread, filed under the client's own label (`gmail` record), as a draft and never sent. It names the line by Product and Specification, its Ends date, the notice deadline, and what happens next, and asks the client to say by the deadline if they want to change or end it (for `Auto-Renew`) or to renew (otherwise). It holds no price, no quantity times a price, no total, and no other client's data. It ends with the booking footer from the `gmail` record, with the sender's own links; when it offers a meeting, it follows that record's meeting-length rule and tells the user the length chosen.
N3. **Play back.** Show the draft and the ask to be opened, and wait for the operator's confirmation. Revise on the operator's word.
N4. **Track it.** Open a Client Ask: `python3 scripts/client-issues.py open --client <slug> --kind "Client Ask" --area "Contracted Products" --role <operator's role> --summary "Renewal notice: <Product, or a short form of the Specification when Product is None>, ends <Ends>" --issue "<what happens at Ends>; notice deadline <deadline>" --next-step "Client confirms, changes, or ends the line before the deadline" --due <notice deadline, or today when it has passed> --default "<the line renews automatically on <Ends>, for Auto-Renew | the line ends on <Ends>, for Manual Renewal or Does Not Renew>"`. The issue holds no amount, no email address or phone number, no quoted client message, and no draft body. When the script refuses a value as a contact detail (a digit run in the Specification can look like one), summarize the line in words instead.
N5. **Report.** Give the draft's location in Gmail and the ask's issue number. The user reviews and sends the draft; the agent never sends it. Nothing in `contracted-products.md` changes.

## Writes

- `clients/<slug>/order-forms/<YYYY-MM-DD>-<name>.pdf`, once, exactly as signed.
- `clients/<slug>/contracted-products.md`.
- `clients/<slug>/decision-log.md`, only for a `Billing starts` row (**Billing start**).
- `clients/<slug>/process-runs.md`, only to open the confirmed onboarding runs of new purchases (or the Status Notes change the operator chose for a run already in flight).
- `Gap` client issues in GitHub, and the closing of the order form's signature `Client Ask`, only through `scripts/client-issues.py`.
- In `notice`: one Gmail draft, never sent, and one `Client Ask`; nothing in the repository.

## Stops when

The PDF is stored, the confirmed changes are written, the confirmed onboarding runs are open, every gap is an open client issue, the order form's signature `Client Ask` is closed when one tracked it, and `python3 scripts/check.py <slug>` passes with zero errors. Or entry fails (work layer disabled, unsigned, unreadable, or already stored) with nothing written. In `notice`: the draft is in the client's Gmail thread and the ask is open, or the line is already tracked, has a `None` date or term, or the operator stops, with nothing drafted or opened.

## Never

- Never edit, redact, rename, overwrite, or delete a stored PDF.
- Never store an unsigned draft, and never draft, send, or negotiate an order form; drafting is `setup-order-form`'s.
- Never write a Markdown copy of an order form; only product lines go into `contracted-products.md`.
- Never invent a product, price, quantity, or term. Write `None` and open a `Gap` client issue.
- Never edit or remove a row of `# Ended Products`.
- Never change a fee except from a newly signed order form; a fee agreed outside one is a `Fee change:` decision row recording the client's written agreement, never an edit of a line.
- Never store a PDF in an `Internal` folder, and never draft a renewal notice for one.
- Never open an onboarding run for a renewal or a change to a product already in force, never open a second run of a process already in flight, never delete or move a row of `process-runs.md`, and never put `## Onboarding` on an order form.
- Never write a contact detail or a staff member's name into `contracted-products.md`, or a card or bank number into any Markdown file.
- Never send a notice, and never put an amount, price, or total in a notice or its client issue.
- Never use `# Client Handling Notes` from `client.md` in anything the client sees; the notes are internal only.
- Never change `contracted-products.md` in `notice` mode; fees and terms change only through a newly signed order form.
- Never read, cite, or compare another client's folder or issues.
