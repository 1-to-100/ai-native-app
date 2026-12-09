# Format: system/source-backlog-reviews (version 1)

## Purpose

The log of reviews of another application's backlog. `review-source-backlog` reads the backlog of another application built on the framework, gives each of its rows a verdict, and hands each item worth adopting to `add-to-backlog`. This record holds every review and every verdict, so a later run offers only rows that are new, changed, or deferred. It holds no client facts, file paths, credentials, or contact details.

## Location

`system/source-backlog-reviews.md`. One repository-wide registry, written only by `review-source-backlog`. The source backlog itself is never copied here or written to.

## Header

The system header defined in `formats/README.md` with `format: system/source-backlog-reviews` and `format_version: 1`. No `client` key.

## Body

```markdown
# Reviews
| # | Date | Application | Rows Read | Rows Offered | Rows Unparsed |
| --- | --- | --- | --- | --- | --- |

One row per run of `review-source-backlog`, or the single line `None`. `#` is a positive integer, unique and never reused. `Date` is the `YYYY-MM-DD` date of the run. `Application` is the short name of the source application the operator confirmed. `Rows Read` counts the source rows parsed, `Rows Offered` the rows put to the operator, and `Rows Unparsed` the rows the run could not parse; each is a non-negative integer.

# Dispositions
| Review | Application | Source Heading | Source Status | Fingerprint | Verdict | Reference |
| --- | --- | --- | --- | --- | --- | --- |

One row per source row given a verdict in a review, or the single line `None`. `Review` is the `#` of the `# Reviews` row the verdict was given in, and `Application` repeats that row's application. `Source Heading` is the source row's `APP-NNNN` heading and `Source Status` its `## Status` as read. `Fingerprint` is the first 12 lowercase hexadecimal characters of the SHA-256 of the source row's text, from its `# APP-NNNN` heading line up to the next `#` heading line outside a code fence (front matter excluded), with surrounding whitespace stripped, as `scripts/source-backlog.py` computes it. `Verdict` is a Display Name from Source Verdicts. `Reference` is the `APP-NNNN` heading in this repository's `system/application-backlog.md` for an `Adopt`, the heading or mechanism that already covers the row for `Already Covered`, and `—` for `Not Applicable` or `Defer`.
```

## Rules

- The record is append-only. A row is never edited or deleted. A new verdict on a source row that was reviewed before is a new row in a later review.
- The latest disposition for an `Application` and `Source Heading` pair, the one with the highest `Review`, governs the next run. The row is skipped when its `Source Status` and `Fingerprint` still match the source and its verdict is not `Defer`. A `Defer` row is always offered again as deferred, whether or not it changed, and any other row whose status or text changed is offered as changed.
- An `Adopt` row is written only after `add-to-backlog` has written the backlog row it names. Several source rows merged into one backlog row each get their own `Adopt` row with the same `Reference`. When `add-to-backlog` stops because the item is a duplicate, the verdict is `Already Covered` and names the existing heading.
- The record never holds the source file path, a credential, a token, an email address, a client name, or a client fact.

## Vocabularies

Source Verdicts:

| Display Name | Meaning |
| --- | --- |
| Adopt | The row is useful here and became a `Proposed` row in this repository's backlog. |
| Not Applicable | The row is specific to the source application and is not adopted. |
| Already Covered | This repository already has the change, in a backlog row or a mechanism, named in `Reference`. |
| Defer | The operator will decide later; the row is offered again on the next run. |

## Checks

- System header with `format: system/source-backlog-reviews` and `format_version: 1`.
- The `#` sections are exactly `# Reviews` then `# Dispositions`, each containing `None` or a table with the exact columns above.
- Every Reviews `#` is a unique positive integer. `Date` is `YYYY-MM-DD`. `Application` is not empty, and holds no `/` and no email address. `Rows Read`, `Rows Offered`, and `Rows Unparsed` are non-negative integers.
- Every Dispositions `Review` names a Reviews row with the same `Application`. `Source Heading` matches `APP-` plus four digits and appears at most once per review. `Source Status` is not empty. `Fingerprint` is 12 lowercase hexadecimal characters. `Verdict` is a Source Verdicts Display Name.
- An `Adopt` `Reference` is a heading in `system/application-backlog.md`. An `Already Covered` `Reference` is not `—`. A `Not Applicable` or `Defer` `Reference` is `—`.
- No cell holds a credential or an email address.
