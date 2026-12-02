# Format: clients/decision-log (version 4)

## Purpose

The single log of decisions made for one client. It replaces any file-specific decisions table. Before an agent asks the operator a question during client work, it reads this log: if an existing decision answers the question, the agent proceeds on that decision and cites it.

## Location

`clients/<slug>/decision-log.md`. One per client folder. The format identifier is `clients/decision-log`.

## Header

The client header defined in `formats/README.md` with `format: clients/decision-log`, `format_version: 4`, and `client` equal to the folder slug.

## Body

```markdown
# Decisions
| # | Date | Area | Decision | Source |
| --- | --- | --- | --- | --- |

One row per decision, or the single line `None` when no decision has been recorded. `#` is a positive integer and is never reused. `Date` is `YYYY-MM-DD`. `Area` is a Display Name from the Areas vocabulary in `formats/clients/open-items.md`, naming the document the decision changed. `Decision` states what was decided. `Source` is `open-items #<id>` when the decision closes a client issue, or `operator` when the operator decided it outside an issue row.
```

## Rules

- The log is the one place decisions live, and `# Decisions` appears exactly once.
- Rows are numbered exactly 1 through the row count, in file order. A row is never removed or renumbered, so a gap or a repeated number is a defect.
- Rows are append-only. A reversal is a new dated row. No row is deleted or reworded.
- Closing an issue in `open-items.md` appends at most one decision row, whose `Source` is `open-items #<id>` and whose `Area` matches that issue. An issue whose answer does not pass the significance test closes with no row, and its `Resolution` starts with `No decision recorded:` and a short reason.
- Significance test: record a decision only if it changes a document's structure or a rule, or would plausibly change how a future question is answered. Record: choosing between two service scopes, adopting a rule such as "invoices go to finance", and reversing an earlier decision. Do not record: typo or wording fixes, a value that only confirms what a source already states, and an answer that settles nothing a later question needs.
- A review (such as the independent review in `improve-process`) records the substantive decisions it reaches, not one row per finding.
- An in-flight process row completing in `open-items.md` does not require a decision row. A decision cites an issue, never an in-flight item.
- No other document in the client folder keeps its own decisions table.
- The log records the decision for this client only. It does not compare the client with another client.

## Vocabularies

Uses Areas from `formats/clients/open-items.md`.

## Checks

- Client header with `format: clients/decision-log`, `format_version: 4`, and `client` matching the folder name.
- The only `#` section is `# Decisions`, containing either `None` or a Markdown table with columns `#`, `Date`, `Area`, `Decision`, and `Source`.
- The `#` column runs exactly 1 through the row count in file order, with no gap and no repeat, and `# Decisions` appears once. A defect in the log is always an error and is never reported as a warning.
- `Date` is `YYYY-MM-DD`. `Area` is a valid Areas Display Name.
- `Source` is `operator` or `open-items #<id>`, and that id is a `# Closed` issue in the client's `open-items.md`.
- Every closed issue id in `open-items.md` is cited by at most one `Source` cell, and a closed issue cited by none has a `Resolution` starting `No decision recorded:`.
