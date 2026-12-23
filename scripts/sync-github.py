#!/usr/bin/env python3
"""Keep GitHub issues equal to the repository's work items, one way, from files to issues.

Reads system/work-layer.md. When its Status is Disabled it does nothing. When Enabled it builds one
mirrored issue per process run (clients/<slug>/process-runs.md) of a process with at least one Manual or Agent
Interactive task (the mirror rule), and one per backlog item, then creates, edits, closes, and reopens
issues through the `gh` CLI (your own login, or GH_TOKEN in a workflow). A run issue is titled
`[<slug> #<id>] <Process>: Task N: <Name>` and labelled with the current task's first Owner Role; a stale role label
is removed, and an open run issue whose process is no longer mirrored is closed with a comment. A Completed row never
creates an issue. It never deletes an issue and never writes to a repository file. An issue holds only a title, a
status or task, an area or process, the row's file path and id, and role and type labels, never a credential or a
personal contact detail.
Client issues are native to GitHub and written only by scripts/client-issues.py; this sync never touches them.
Practice clients (clients/practice-*, used by train-me practice) are skipped: nothing of theirs reaches GitHub.

Options: --dry-run (print the actions, change nothing), --repo owner/name (only while Enabled), --root PATH.
The GH_BIN variable names the gh executable (default `gh`). Uses only the standard library.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402

MARKER_RE = re.compile(r"<!-- ainative-key: (\S+) -->")
CONTACT_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+|\+?\d[\d\s().-]{8,}\d")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
BASE_LABEL = "ai-native"
OPEN_BACKLOG = {"Proposed", "Ready", "In Progress"}
UNMIRRORED_COMMENT = "Its process needs no person, so its run is no longer mirrored. Closed by sync-github.py; never deleted."


def contact_detail(text: str) -> bool:
    # An ISO date (2026-12-02) has the shape of a phone number; strip dates before the phone test.
    return bool(CONTACT_RE.search(DATE_RE.sub("", text)) or check.has_secret(text) or check.CARD_RE.search(text))


def primary_roles() -> dict[str, str]:
    """Each user's primary role: the first of their `## Roles`, the one role a backlog owner's label names."""
    body = check.read_system_body("users.md")
    roles: dict[str, str] = {}
    for email, subs in (check.records(body, [], "") or {}).items() if body else []:
        held = check.user_roles(dict(subs).get("Roles", ""))
        if held:
            roles[email] = held[0]
    return roles


def work_items() -> tuple[list[dict], list[str], set[str]]:
    """Return (items, skipped, unmirrored). Each item: key, title, body, labels, open (bool).

    unmirrored holds the keys of In Flight rows whose process has no person task, so they get no issue.
    """
    items: list[dict] = []
    skipped: list[str] = []
    unmirrored: set[str] = set()
    processes = check.process_map()
    roles = primary_roles()

    def add(key: str, title: str, lines: list[str], labels: list[str], is_open: bool) -> None:
        body = f"<!-- ainative-key: {key} -->\n" + "\n".join(lines)
        if contact_detail(title + "\n" + body.split("\n", 1)[1]):
            skipped.append(f"SKIP {key}: its text contains a credential or personal contact detail")
            return
        items.append({"key": key, "title": title, "body": body, "labels": [BASE_LABEL, *labels], "open": is_open})

    if check.CLIENTS_DIR.is_dir():
        for folder in sorted(path for path in check.CLIENTS_DIR.iterdir() if path.is_dir()):
            if folder.name.startswith(check.PRACTICE_PREFIX):
                continue  # practice clients (train-me practice) never reach GitHub
            path = folder / "process-runs.md"
            text = path.read_text(encoding="utf-8") if path.is_file() else ""
            match = check.FRONT_MATTER_RE.match(text)
            if not match:
                continue
            tables = dict(check.parse_sections(match.group(2), 1))
            columns = {
                "In Flight": check.IN_FLIGHT_COLUMNS,
                "Completed": check.COMPLETED_COLUMNS,
            }
            rel_path = f"clients/{folder.name}/process-runs.md"
            for name, cols in columns.items():
                for row in check.parse_table(tables.get(name, "None"), cols, [], "") or []:
                    number = row[0]
                    key = f"run:{folder.name}:{number}"
                    if name == "In Flight":
                        process, task_name = row[2], row[3]
                        tasks = processes.get(process, {})
                        if tasks and not check.mirrored(tasks):
                            unmirrored.add(key)
                            continue
                        task = tasks.get(task_name)
                        label = f"role:{task.roles[0]}" if task and task.roles else ""
                        add(key, f"[{folder.name} #{number}] {process}: {task_name}",
                            ["Type: In Flight Run", f"Task: {task_name}", f"Process: {process}", f"File: {rel_path} (# {name}, row {number})"],
                            ["type:in-flight-run"] + ([label] if label else []), True)
                    else:
                        process = row[3]
                        add(key, f"[{folder.name} #{number}] {process}",
                            ["Type: In Flight Run", f"Completed: {row[4]}", f"Process: {process}", f"File: {rel_path} (# {name}, row {number})"],
                            ["type:in-flight-run"], False)

    backlog = check.read_system_body("application-backlog.md")
    for heading, subs in (check.records(backlog, [], "") or {}).items() if backlog else []:
        fields = dict(subs)
        status = fields.get("Status", "").strip()
        title = f"[{heading}] {fields.get('Title', '').strip()}"
        labels = ["type:backlog-item"]
        if fields.get("Kind", "").strip():
            labels.append(f"kind:{fields['Kind'].strip().lower()}")
        owner_role = roles.get(fields.get("Owner", "").strip())
        if owner_role:
            labels.append(f"role:{owner_role}")
        add(f"backlog:{heading}", title,
            ["Type: Backlog Item", f"Status: {status}", f"File: system/application-backlog.md ({heading})"],
            labels, status in OPEN_BACKLOG)
    return items, skipped, unmirrored


class Gh:
    def __init__(self, repo: str, dry_run: bool) -> None:
        self.repo = repo
        self.dry_run = dry_run
        self.binary = os.environ.get("GH_BIN", "gh")

    def run(self, *args: str, mutate: bool = False) -> str:
        if mutate and self.dry_run:
            print("DRY-RUN gh " + " ".join(args))
            return ""
        completed = subprocess.run([self.binary, *args], capture_output=True, text=True, check=False)
        if completed.returncode != 0:
            raise RuntimeError(f"gh {' '.join(args[:3])} failed: {completed.stderr.strip()}")
        return completed.stdout

    def existing(self) -> dict[str, dict]:
        out = self.run("issue", "list", "--repo", self.repo, "--label", BASE_LABEL, "--state", "all", "--limit", "1000",
                       "--json", "number,title,body,state,labels")
        found: dict[str, dict] = {}
        for issue in json.loads(out or "[]"):
            marker = MARKER_RE.search(issue.get("body") or "")
            if marker:
                found[marker.group(1)] = issue
        return found


def sync(items: list[dict], gh: Gh, skipped_keys: frozenset[str] = frozenset(), unmirrored: frozenset[str] = frozenset()) -> list[str]:
    log: list[str] = []
    existing = gh.existing()
    made_labels: set[str] = set()

    def ensure_labels(labels: list[str]) -> None:
        for label in labels:
            if label not in made_labels:
                gh.run("label", "create", label, "--repo", gh.repo, "--force", mutate=True)
                made_labels.add(label)

    for item in items:
        issue = existing.get(item["key"])
        if issue is None:
            if not item["open"]:
                continue
            ensure_labels(item["labels"])
            args = ["issue", "create", "--repo", gh.repo, "--title", item["title"], "--body", item["body"]]
            for label in item["labels"]:
                args += ["--label", label]
            gh.run(*args, mutate=True)
            log.append(f"created  {item['key']}")
            continue
        number = str(issue["number"])
        have = {label["name"] for label in issue.get("labels", [])}
        missing = [label for label in item["labels"] if label not in have]
        stale = sorted(
            label for label in have
            if item["key"].startswith("run:") and label.startswith("role:") and label not in item["labels"]
        )
        if issue["title"] != item["title"] or (issue.get("body") or "") != item["body"] or missing or stale:
            ensure_labels(missing)
            args = ["issue", "edit", number, "--repo", gh.repo, "--title", item["title"], "--body", item["body"]]
            for label in missing:
                args += ["--add-label", label]
            for label in stale:
                args += ["--remove-label", label]
            gh.run(*args, mutate=True)
            log.append(f"updated  {item['key']}")
        is_open = issue["state"].upper() == "OPEN"
        if item["open"] and not is_open:
            gh.run("issue", "reopen", number, "--repo", gh.repo, mutate=True)
            log.append(f"reopened {item['key']}")
        elif not item["open"] and is_open:
            gh.run("issue", "close", number, "--repo", gh.repo, mutate=True)
            log.append(f"closed   {item['key']}")
    wanted = {item["key"] for item in items} | set(skipped_keys)
    for key, issue in sorted(existing.items()):
        if key in wanted or issue.get("state", "").upper() != "OPEN":
            continue
        number = str(issue["number"])
        if key in unmirrored:
            gh.run("issue", "comment", number, "--repo", gh.repo, "--body", UNMIRRORED_COMMENT, mutate=True)
            gh.run("issue", "close", number, "--repo", gh.repo, mutate=True)
            log.append(f"closed   {key} (process no longer mirrored)")
            continue
        gh.run("issue", "comment", number, "--repo", gh.repo, "--body",
               "Its source row is no longer in the repository (for example, its client was archived). Closed by sync-github.py; never deleted.",
               mutate=True)
        gh.run("issue", "close", number, "--repo", gh.repo, mutate=True)
        log.append(f"closed   {key} (source gone)")
    return log


def main(argv: list[str]) -> int:
    root = Path(__file__).resolve().parent.parent
    repo_override = ""
    dry_run = "--dry-run" in argv
    for index, arg in enumerate(argv):
        if arg == "--root" and index + 1 < len(argv):
            root = Path(argv[index + 1]).resolve()
        if arg == "--repo" and index + 1 < len(argv):
            repo_override = argv[index + 1]
    check.configure(root)
    body = check.read_system_body("work-layer.md")
    if body is None:
        print("ERROR system/work-layer.md is missing")
        return 1
    fields: dict[str, str] = {}
    for _, text in check.parse_sections(body, 1):
        fields.update({name: value.strip() for name, value in check.parse_sections(text, 2)})
    if fields.get("Status") != "Enabled":
        print("The work layer is Disabled in system/work-layer.md; nothing to sync.")
        return 0
    repo = repo_override or fields.get("Repository", "None")
    if not check.REPO_RE.match(repo):
        print("ERROR system/work-layer.md must name the repository as owner/name")
        return 1
    items, skipped, unmirrored = work_items()
    try:
        skipped_keys = frozenset(line.split()[1].rstrip(":") for line in skipped if line.startswith("SKIP "))
        log = sync(items, Gh(repo, dry_run), skipped_keys, frozenset(unmirrored))
    except (RuntimeError, OSError, json.JSONDecodeError) as exc:
        print(f"ERROR {exc}")
        return 1
    for line in skipped + log:
        print(line)
    print(f"{len(items)} work item(s) considered, {len(log)} change(s), {len(skipped)} skipped")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
