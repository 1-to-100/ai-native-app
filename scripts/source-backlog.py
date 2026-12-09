#!/usr/bin/env python3
"""Read another application's backlog and report each row's state against system/source-backlog-reviews.md.

For every `# APP-NNNN` row that has `## Title` and `## Status`, prints the heading, status, fingerprint,
state, and title. The fingerprint is the first 12 hex characters of the SHA-256 of the row's text, from its
heading line up to the next `#` heading line outside a code fence, with surrounding whitespace stripped. The
state is New (never reviewed for this application), Deferred (latest verdict Defer), Changed (status or
fingerprint differ from the latest verdict), or Unchanged. Rows that cannot be parsed are listed after the table.
Never edits a file, including the source. Uses only the standard library.

Usage: python3 scripts/source-backlog.py --source <path> --application "<name>" [--root <repo>]
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402

HEADING_RE = re.compile(r"^# (?!#)(.*)$")
APP_RE = re.compile(r"APP-\d{4}")


def fingerprint(text: str) -> str:
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()[:12]


def split_rows(text: str) -> list[tuple[str, str]]:
    """Return (heading, row text) for every top-level `#` heading outside a code fence, after any front matter."""
    lines = text.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for index in range(1, len(lines)):
            if lines[index].strip() == "---":
                start = index + 1
                break
    rows: list[tuple[str, list[str]]] = []
    fenced = False
    for line in lines[start:]:
        if line.lstrip().startswith("```"):
            fenced = not fenced
        match = None if fenced else HEADING_RE.match(line)
        if match:
            rows.append((match.group(1).strip(), [line]))
        elif rows:
            rows[-1][1].append(line)
    return [(heading, "\n".join(body)) for heading, body in rows]


def field(row_text: str, name: str) -> str:
    lines = row_text.splitlines()
    for index, line in enumerate(lines):
        if line.strip() == f"## {name}":
            for value in lines[index + 1:]:
                if value.startswith("#"):
                    return ""
                if value.strip():
                    return value.strip()
            return ""
    return ""


def parse_source(text: str) -> tuple[list[dict[str, str]], list[str]]:
    parsed: list[dict[str, str]] = []
    unparsed: list[str] = []
    for heading, row_text in split_rows(text):
        title, status = field(row_text, "Title"), field(row_text, "Status")
        if not APP_RE.fullmatch(heading):
            unparsed.append(f"{heading}: heading is not APP-NNNN")
        elif not title or not status:
            unparsed.append(f"{heading}: missing ## Title or ## Status")
        else:
            parsed.append({"heading": heading, "title": title, "status": status, "fingerprint": fingerprint(row_text)})
    return parsed, unparsed


def latest_dispositions(application: str) -> dict[str, list[str]]:
    body = check.read_system_body("source-backlog-reviews.md")
    if body is None:
        return {}
    sections = dict(check.parse_sections(body, 1))
    rows = check.parse_table(sections.get("Dispositions", "None"), check.SOURCE_DISPOSITION_COLUMNS, [], "") or []
    latest: dict[str, tuple[int, list[str]]] = {}
    for row in rows:
        review, row_application, heading = row[0], row[1], row[2]
        if row_application != application or not review.isdigit():
            continue
        if heading not in latest or int(review) >= latest[heading][0]:
            latest[heading] = (int(review), row)
    return {heading: row for heading, (_, row) in latest.items()}


def state_of(item: dict[str, str], latest: dict[str, list[str]]) -> str:
    row = latest.get(item["heading"])
    if row is None:
        return "New"
    _, _, _, status, prints, verdict, _ = row
    if verdict == "Defer":
        return "Deferred"
    if status != item["status"] or prints != item["fingerprint"]:
        return "Changed"
    return "Unchanged"


def main(argv: list[str]) -> int:
    if "--help" in argv or "-h" in argv:
        print(__doc__.strip())
        return 0
    root = Path(__file__).resolve().parent.parent
    source = application = ""
    index = 0
    while index < len(argv):
        if argv[index] in {"--root", "--source", "--application"} and index + 1 < len(argv):
            value = argv[index + 1]
            if argv[index] == "--root":
                root = Path(value).resolve()
            elif argv[index] == "--source":
                source = value
            else:
                application = value
            index += 2
        else:
            index += 1
    if not source or not application:
        print("ERROR --source <path> and --application <name> are required")
        return 1
    check.configure(root)
    path = Path(source).expanduser().resolve()
    if path == (root / "system" / "application-backlog.md").resolve():
        print("ERROR the source is this repository's own backlog")
        return 1
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR cannot read the source backlog: {exc.__class__.__name__}")
        return 1
    parsed, unparsed = parse_source(text)
    if not parsed and not unparsed:
        print("ERROR the source has no # APP-NNNN rows")
        return 1
    latest = latest_dispositions(application)
    offered = 0
    print(f"Source backlog for {application}: {len(parsed)} row(s) read, {len(unparsed)} unparsed")
    print("| Heading | Status | Fingerprint | State | Title |")
    print("| --- | --- | --- | --- | --- |")
    for item in parsed:
        state = state_of(item, latest)
        offered += state != "Unchanged"
        print(f"| {item['heading']} | {item['status']} | {item['fingerprint']} | {state} | {item['title']} |")
    print(f"Rows Read: {len(parsed)}  Rows Offered: {offered}  Rows Unparsed: {len(unparsed)}")
    for line in unparsed:
        print(f"UNPARSED {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
