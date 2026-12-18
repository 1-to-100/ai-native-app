---
name: review-source-backlog
description: Review another application's backlog row by row, give each row a verdict, hand each item worth adopting to add-to-backlog, and log every verdict in system/source-backlog-reviews.md.
roles: system-administrator
group: system-administrator
summary: Review another application's backlog, decide which items to adopt here, hand them to add-to-backlog, and log every verdict.
---

# review-source-backlog

## When to use

Use this skill when the operator wants to look at the backlog of another application built on the framework and pull into this repository the items worth having here. Run in the template application, an adopted item becomes a template backlog row and reaches every application through `upgrade-app` once it is implemented. Run in any other application, it adopts work from a sibling application. Use `add-to-backlog` for a single request in the operator's own words, and `upgrade-app` to bring the template's implemented changes into this repository.

## Boundaries

- **Entry.** The operator invokes this skill and can give the location of another application's backlog file: a local path or a GitHub URL. The location is asked for at the start, never guessed.
- **Graduation.** Every offered source row has a verdict, every `Adopt` is a `Proposed` row written by `add-to-backlog` or became `Already Covered` as a duplicate, the review and its dispositions are appended to `system/source-backlog-reviews.md`, and `python3 scripts/check.py` passes with zero errors.
- **Path unreadable.** The file does not exist, cannot be read, or has no `# APP-NNNN` row. For a GitHub URL, `gh api` still cannot fetch the file after one read-only attach of the source repository. Say so and stop with nothing written.
- **Same repository.** The path is this repository's own `system/application-backlog.md`, or the GitHub URL names the same `<owner>/<repo>` as this repository's `origin` remote. Say so and stop with nothing written.
- **Nothing to review.** Every parsed row is unchanged since its last verdict and none is deferred. Append a `# Reviews` row with `Rows Offered` `0`, run `check.py`, report, and stop.
- **Unparsed rows.** A source row without `## Title` or `## Status` is listed for the operator and skipped. It never stops the run.
- **Adopt.** The item goes to `add-to-backlog` as a handed-over request. That skill runs its interview and playback as usual and writes the row. When it stops as a duplicate, the verdict becomes `Already Covered` with the existing heading. When the operator abandons its interview, the verdict becomes `Defer`.
- **Stopped early.** The operator stops before every offered row has a verdict. Append the review with only the verdicts already given; rows without one are offered again next run.
- The source repository is read-only. Nothing in it is written, staged, or committed.

## Inputs

- The location of the source application's backlog file, asked for first: a local path, or a GitHub URL of the form `https://github.com/<owner>/<repo>/blob/<ref>/<path>` or `https://raw.githubusercontent.com/<owner>/<repo>/<ref>/<path>`.
- The short application name, proposed from the source repository's root `AGENTS.md` title or its folder name and confirmed by the operator. It holds no `/` and no email address.
- The operator's verdict for each offered row, and which adopted rows merge into one item.
- The operator's answers inside each `add-to-backlog` run.
- Operator email address, asked once if it is not known.

## Reads

- The source backlog file at the given path, read-only, and the source repository's root `AGENTS.md` for its name. For a GitHub URL, both are the copies downloaded into `tmp/review-source-backlog/<owner>-<repo>/`.
- `formats/system/source-backlog-reviews.md` and `system/source-backlog-reviews.md`.
- `formats/system/application-backlog.md` and `system/application-backlog.md`.
- The mechanisms a source row appears to touch in this repository: `AGENTS.md`, `process/`, `formats/`, `.agents/skills/`, and `scripts/`, so an `Already Covered` verdict can name what covers it.

## Procedure

1. **Ask for the location.** Ask the operator for the local path or GitHub URL of the source backlog file. A URL on any other host or in any other form stops as **Path unreadable**. For a GitHub URL, read `<owner>`, `<repo>`, `<ref>`, and `<path>` from it, stop as **Same repository** when `<owner>/<repo>` is this repository's `origin`, and download the backlog file and the root `AGENTS.md` at the same `<ref>` read-only with `gh api -H "Accept: application/vnd.github.raw" "repos/<owner>/<repo>/contents/<file>?ref=<ref>"` into `tmp/review-source-backlog/<owner>-<repo>/`, keeping the backlog's file name. When `gh` cannot reach the repository, attach it read-only once where the session offers that (in a Claude Code cloud session, `add_repo` with read access) and retry; a missing root `AGENTS.md` only means the name is proposed from `<repo>`. The downloaded backlog is the `<path>` from here on. Stop on an unreadable path or on this repository's own backlog. Propose the application name and have the operator confirm or replace it.
2. **Read the source.** Run `python3 scripts/source-backlog.py --source <path> --application "<name>"`. It reads the file without changing it and prints, for each row, the heading, title, status, fingerprint, and state against `system/source-backlog-reviews.md`: `New`, `Changed`, `Deferred`, or `Unchanged`, followed by any unparsed rows. Offer every row that is not `Unchanged`. Stop as **Nothing to review** when none is offered.
3. **Recommend a verdict per row.** For each offered row, read its request in the source file and the parts of this repository it touches. Write a short paragraph on what the row asks for and whether it would help every application built on this repository or only the source. Recommend `Adopt`, `Not Applicable`, `Already Covered` (naming the backlog heading or mechanism that covers it), or `Defer`, and suggest which adopted rows should merge into one item. Present every offered row together with its status and state, plus the unparsed rows, and write the same text to `tmp/review-source-backlog-<application-slug>.md`.
4. **Collect verdicts.** Stop and wait for the operator's verdict on each row, worded so that "yes" accepts the recommendation. Record the decisions in the `tmp/` file.
5. **Hand each adopted item to `add-to-backlog`.** Take the adopted items one at a time. For each, draft the request in this repository's terms: drop names, clients, and facts that belong only to the source application, and keep only what the source row and the operator support. The drafted `### Statement` ends with `Source: <application>'s APP-NNNN[, APP-NNNN]`, listing every merged heading. Invoke `add-to-backlog` with the draft as a handed-over request and let it run its interview, playback, and write. Note the heading it writes, or the existing heading when it stops as a duplicate.
6. **Log the review.** Append one `# Reviews` row with the next `#`, today's date, the application, `Rows Read`, `Rows Offered`, and `Rows Unparsed`. Then append one `# Dispositions` row for each row given a verdict, with the source status and fingerprint the script printed and the `Reference` the format requires: the backlog heading `add-to-backlog` wrote for an `Adopt` (the same heading for merged rows), the covering heading or mechanism for `Already Covered`, and `—` for `Not Applicable` or `Defer`. Replace a section's `None` with the table on its first row. Set `updated` to today and `updated_by` to the operator's email.
7. **Verify.** Run `python3 scripts/check.py` and fix every error. Report each verdict and the backlog headings written.

## Writes

- `system/source-backlog-reviews.md`.
- `system/application-backlog.md`, only through `add-to-backlog`.
- `tmp/review-source-backlog-<application-slug>.md`.
- For a GitHub URL, the downloaded copies in `tmp/review-source-backlog/<owner>-<repo>/`.

## Stops when

The path or URL is unreadable (for a GitHub URL, still not fetchable after one read-only attach) or is this repository's own backlog, with nothing written. Or the review and its dispositions are logged and `python3 scripts/check.py` passes with zero errors.

## Never

- Never write, stage, or commit anything in the source repository.
- Never write a backlog row directly; every adopted item goes through `add-to-backlog`.
- Never carry a client name, client fact, contact detail, or credential from the source into this repository.
- Never store the source file path or URL, an email address, or a credential in `system/source-backlog-reviews.md` or any other governed record.
- Never edit or delete a row of `system/source-backlog-reviews.md` or an existing backlog row.
- Never record a verdict the operator did not give.
