# Format: clients/decision-log (version 7)

## Purpose

The single log of decisions made for one client. It replaces any file-specific decisions table. Before an agent asks the operator a question during client work, it reads this log: if an existing decision answers the question, the agent proceeds on that decision and cites it.

## Location

`clients/<slug>/decision-log.md`. One per client folder. The format identifier is `clients/decision-log`.

## Header

The client header defined in `formats/README.md` with `format: clients/decision-log`, `format_version: 7`, and `client` equal to the folder slug.

## Body

```markdown
# Decisions
| # | Date | Area | Decision | Source |
| --- | --- | --- | --- | --- |

One row per decision, or the single line `None` when no decision has been recorded. `#` is a positive integer and is never reused. `Date` is `YYYY-MM-DD`. `Area` is a Display Name from Areas below, naming the document the decision changed. `Decision` states what was decided. `Source` is `issue #<n>` when the decision closes a client issue in GitHub (`<n>` is the issue number in this application's repository, `system/work-layer.md`), or `operator` when the operator decided it outside a client issue.
```

## Rules

- The log is the one place decisions live, and `# Decisions` appears exactly once.
- Rows are numbered exactly 1 through the row count, in file order. A row is never removed or renumbered, so a gap or a repeated number is a defect.
- Rows are append-only. A reversal is a new dated row. No row is deleted or reworded.
- Closing a client issue appends at most one decision row, whose `Source` is `issue #<n>` and whose `Area` matches the issue's `area:` label. An issue whose answer does not pass the significance test closes with no row, and its Resolution comment starts with `No decision recorded:` and a short reason.
- Significance test: record a decision only if it changes a document's structure or a rule, or would plausibly change how a future question is answered. Record: choosing between two service scopes, adopting a rule such as "invoices go to finance", and reversing an earlier decision. Do not record: typo or wording fixes, a value that only confirms what a source already states, and an answer that settles nothing a later question needs.
- Every concession offered to keep a client (a discount, credit, free period, or changed scope offered to prevent an exit) is one row with Area `Contracted Products` and Source `operator` or the issue it answered, whether or not the client accepted it. A pause, an extension of a pause, and an exit are each one row with Area `Client`.
- A review (such as the independent review in `improve-process`) records the substantive decisions it reaches, not one row per finding.
- An in-flight process row completing in `process-runs.md` does not require a decision row. A decision cites a client issue, never an in-flight item.
- No other document in the client folder keeps its own decisions table.
- The log records the decision for this client only. It does not compare the client with another client.

## Vocabularies

Areas:

| Display Name | Target Document |
| --- | --- |
| Client | `clients/<slug>/client.md` |
| Contracted Products | `clients/<slug>/contracted-products.md` and the signed PDFs in `clients/<slug>/order-forms/` |
| Access | `clients/<slug>/client.md` (`# Notes` or connected services) |
| Process | `clients/<slug>/` operational files |

A client issue's `area:` label is the slug of one of these Display Names (`system/work-layer.md`). `setup-application` and `improve-process` add domain-specific Areas here as new client document formats are added.

## Checks

- Client header with `format: clients/decision-log`, `format_version: 7`, and `client` matching the folder name.
- The only `#` section is `# Decisions`, containing either `None` or a Markdown table with columns `#`, `Date`, `Area`, `Decision`, and `Source`.
- The `#` column runs exactly 1 through the row count in file order, with no gap and no repeat, and `# Decisions` appears once. A defect in the log is always an error and is never reported as a warning.
- `Date` is `YYYY-MM-DD`. `Area` is a valid Areas Display Name.
- `Source` is `operator` or `issue #<n>` with `<n>` a positive integer. `check.py` runs offline and does not read GitHub, so it does not confirm the issue exists or is closed; `review-open-issues` and `setup-client` cite an issue only when they close it.
- No issue number is cited by more than one `Source` cell.
