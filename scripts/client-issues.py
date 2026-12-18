#!/usr/bin/env python3
"""Open, list, update, close, and remind on client issues, which live only in GitHub.

Client issues (Gap, Client Issue, Client Ask, Risk) are native GitHub issues in the repository that
system/work-layer.md names, and every one is added to its Client Issues project. Skills touch them only
through this script, which keeps their shape (system/work-layer.md -> Client Issue Shape):

  list   --client SLUG [--kind KIND] [--state open|closed|all]
  open   --client SLUG --kind KIND --area AREA [--role ROLE] --summary TEXT --issue TEXT --next-step TEXT
         [--due YYYY-MM-DD --default TEXT]                 (Due and Default only, and always, on a Client Ask)
         [--signal SIGNAL]                                 (only, and always, on a Risk: a Risk Signals Display Name)
  update --client SLUG --number N [--issue TEXT] [--next-step TEXT] [--due YYYY-MM-DD] [--default TEXT]
         [--reminded YYYY-MM-DD]                           (records the one reminder of a Client Ask)
         [--role ROLE]                                     (relabels the owning role, an Active role slug)
         [--signal SIGNAL]                                 (changes a Risk's Signal)
  close  --client SLUG --number N --resolution TEXT [--no-decision | --default-applied]
  remind --client SLUG [--today YYYY-MM-DD]                (open asks due within two business days and not yet
                                                           reminded, due today or earlier, or more than ten
                                                           business days overdue: a dated notice is due)

Common options: --dry-run (print the gh calls that would change GitHub, change nothing), --root PATH.
It refuses when the work layer is Disabled, when a value breaks the shape, when text holds a credential or a
personal contact detail, and when an issue does not carry the named client's label. It never deletes an
issue and never writes a repository file. The GH_BIN variable names the gh executable (default `gh`).

A practice client (slug `practice-*`, used by `train-me practice`) never reaches GitHub: its issues live in a
local store, tmp/practice-issues/<slug>.json (git-ignored), seeded from scripts/practice-issues/<slug>.json and
reseeded by scripts/reset-practice-clients.py. The work layer need not be Enabled for a practice client.
Uses only the standard library.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402

KINDS = {"Gap": "gap", "Client Issue": "client-issue", "Client Ask": "client-ask", "Risk": "risk"}
RISK_SIGNALS = ["Silence", "Missed Meeting", "Cost Remark", "Contract or Export Request", "Staffing Change", "Other"]
STATES = {"open", "closed", "all"}
PROJECT_RE = re.compile(r"^([A-Za-z0-9_.-]+)/(\d+)$")
CONTACT_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+|\+?\d[\d\s().-]{8,}\d")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
URL_NUMBER_RE = re.compile(r"/issues/(\d+)\s*$")
BODY_FIELDS = ["Issue", "Next Step", "Signal", "Due", "Default", "Reminded"]


class Refused(Exception):
    """A request this script will not carry out."""


def slug_of(display_name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", display_name.lower()).strip("-")


def contact_detail(text: str) -> bool:
    return bool(CONTACT_RE.search(DATE_RE.sub("", text)) or check.has_secret(text) or check.CARD_RE.search(text))


def parse_args(argv: list[str]) -> tuple[str, dict[str, str], set[str]]:
    if not argv or argv[0] in {"-h", "--help"}:
        raise Refused(__doc__ or "")
    command, values, flags = argv[0], {}, set()
    index = 1
    while index < len(argv):
        arg = argv[index]
        if arg in {"--dry-run", "--no-decision", "--default-applied"}:
            flags.add(arg[2:])
            index += 1
        elif arg.startswith("--") and index + 1 < len(argv):
            values[arg[2:]] = argv[index + 1]
            index += 2
        else:
            raise Refused(f"unexpected argument {arg!r}")
    return command, values, flags


def work_layer() -> tuple[str, str, str]:
    body = check.read_system_body("work-layer.md")
    if body is None:
        raise Refused("system/work-layer.md is missing")
    fields: dict[str, str] = {}
    for _, text in check.parse_sections(body, 1):
        fields.update({name: value.strip() for name, value in check.parse_sections(text, 2)})
    if fields.get("Status") != "Enabled":
        raise Refused("the work layer is Disabled in system/work-layer.md; client issues need it Enabled (run setup-application)")
    repo, project = fields.get("Repository", "None"), fields.get("Client Issues Project", "None")
    if not check.REPO_RE.match(repo):
        raise Refused("system/work-layer.md must name the repository as owner/name")
    if not PROJECT_RE.match(project):
        raise Refused("system/work-layer.md must name the Client Issues Project as owner/number")
    return repo, *PROJECT_RE.match(project).groups()


def require(values: dict[str, str], *names: str) -> None:
    missing = [f"--{name}" for name in names if not values.get(name, "").strip()]
    if missing:
        raise Refused("missing " + ", ".join(missing))


def check_client(slug: str) -> None:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or not (check.CLIENTS_DIR / slug).is_dir():
        raise Refused(f"unknown client {slug!r}: not a folder under clients/")


def check_text(values: dict[str, str]) -> None:
    for name in ("summary", "issue", "next-step", "default", "resolution"):
        text = values.get(name, "")
        if "\n" in text:
            raise Refused(f"--{name} must be one line")
        if contact_detail(text):
            raise Refused(f"--{name} holds a credential or a personal contact detail; state it without one")


def check_due(kind: str, due: str, default: str) -> None:
    if kind == "Client Ask":
        if not due or not default:
            raise Refused("a Client Ask needs --due and --default")
        try:
            dt.date.fromisoformat(due)
        except ValueError:
            raise Refused("--due must be YYYY-MM-DD") from None
    elif due or default:
        raise Refused(f"a {kind} has no Due or Default")


def check_signal(kind: str, signal: str) -> None:
    if kind == "Risk":
        if not signal:
            raise Refused(f"a Risk needs --signal, one of {RISK_SIGNALS}")
        if signal not in RISK_SIGNALS:
            raise Refused(f"--signal must be one of {RISK_SIGNALS} (formats/system/work-layer.md -> Risk Signals), got {signal!r}")
    elif signal:
        raise Refused(f"a {kind} has no Signal; only a Risk does")


def parse_body(body: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for line in (body or "").splitlines():
        name, _, value = line.partition(":")
        if name in BODY_FIELDS and value:
            found[name] = value.strip()
    return found


def make_body(fields: dict[str, str]) -> str:
    return "\n".join(f"{name}: {fields[name]}" for name in BODY_FIELDS if fields.get(name))


def label_value(issue: dict, prefix: str) -> str:
    for label in issue.get("labels", []):
        name = label.get("name", "")
        if name.startswith(prefix):
            return name[len(prefix):]
    return ""


def kind_of(issue: dict) -> str:
    slug = label_value(issue, "kind:")
    return next((name for name, value in KINDS.items() if value == slug), "")


def business_days_until(today: dt.date, due: dt.date) -> int:
    days, current = 0, today
    while current < due:
        current += dt.timedelta(days=1)
        if current.weekday() < 5:
            days += 1
    return days


class Gh:
    def __init__(self, repo: str, owner: str, project: str, dry_run: bool) -> None:
        self.repo, self.owner, self.project, self.dry_run = repo, owner, project, dry_run
        self.binary = os.environ.get("GH_BIN", "gh")
        self._fields: list[dict] | None = None
        self._project_id = ""

    def run(self, *args: str, mutate: bool = False) -> str:
        if mutate and self.dry_run:
            print("DRY-RUN gh " + " ".join(args))
            return ""
        completed = subprocess.run([self.binary, *args], capture_output=True, text=True, check=False)
        if completed.returncode != 0:
            raise RuntimeError(f"gh {' '.join(args[:3])} failed: {completed.stderr.strip()}")
        return completed.stdout

    def issues(self, slug: str, state: str) -> list[dict]:
        out = self.run("issue", "list", "--repo", self.repo, "--label", f"client:{slug}", "--state", state,
                       "--limit", "1000", "--json", "number,title,body,state,labels,url")
        return json.loads(out or "[]")

    def issue(self, number: str, slug: str) -> dict:
        issue = json.loads(self.run("issue", "view", number, "--repo", self.repo,
                                    "--json", "number,title,body,state,labels,url") or "{}")
        if label_value(issue, "client:") != slug:
            raise Refused(f"issue #{number} is not an issue of client {slug!r}")
        return issue

    def ensure_labels(self, labels: list[str]) -> None:
        for label in labels:
            self.run("label", "create", label, "--repo", self.repo, "--force", mutate=True)

    def set_fields(self, url: str, values: dict[str, str]) -> list[str]:
        """Add the issue to the Client Issues project and set its fields. Returns warnings."""
        out = self.run("project", "item-add", self.project, "--owner", self.owner, "--url", url, "--format", "json", mutate=True)
        if self.dry_run:
            return []
        item = json.loads(out or "{}").get("id", "")
        if self._fields is None:
            self._fields = json.loads(self.run("project", "field-list", self.project, "--owner", self.owner,
                                               "--format", "json") or "{}").get("fields", [])
            self._project_id = json.loads(self.run("project", "view", self.project, "--owner", self.owner,
                                                   "--format", "json") or "{}").get("id", "")
        warnings: list[str] = []
        for name, value in values.items():
            field = next((f for f in self._fields if f.get("name") == name), None)
            if field is None:
                warnings.append(f"WARN the Client Issues project has no {name!r} field")
                continue
            args = ["project", "item-edit", "--id", item, "--project-id", self._project_id, "--field-id", field["id"]]
            if field.get("options"):
                option = next((o for o in field["options"] if o.get("name") == value), None)
                if option is None:
                    warnings.append(f"WARN the Client Issues project's {name!r} field has no {value!r} option")
                    continue
                args += ["--single-select-option-id", option["id"]]
            elif name == "Due":
                if not value:
                    continue
                args += ["--date", value]
            else:
                args += ["--text", value]
            self.run(*args, mutate=True)
        return warnings


PRACTICE_PREFIX = "practice-"


class PracticeGh(Gh):
    """Serves a practice client's issues from a local JSON store instead of GitHub, emulating the gh calls used here."""

    def __init__(self, root: Path, slug: str, dry_run: bool) -> None:
        super().__init__("practice/local", "practice", "0", dry_run)
        self.store = root / "tmp" / "practice-issues" / f"{slug}.json"
        seed = root / "scripts" / "practice-issues" / f"{slug}.json"
        if not self.store.is_file():
            if not seed.is_file():
                raise Refused(f"practice client {slug!r} has no issue seed in scripts/practice-issues/{slug}.json")
            self.store.parent.mkdir(parents=True, exist_ok=True)
            self.store.write_text(seed.read_text(encoding="utf-8"), encoding="utf-8")

    def _load(self) -> list[dict]:
        return json.loads(self.store.read_text(encoding="utf-8") or "[]")

    def _save(self, issues: list[dict]) -> None:
        self.store.write_text(json.dumps(issues, indent=2) + "\n", encoding="utf-8")

    def set_fields(self, url: str, values: dict[str, str]) -> list[str]:
        """The local store has no Client Issues project; the fields live in the issue's body and labels."""
        return []

    @staticmethod
    def _opt(args: tuple[str, ...], name: str) -> list[str]:
        return [args[i + 1] for i, arg in enumerate(args[:-1]) if arg == name]

    def run(self, *args: str, mutate: bool = False) -> str:
        if mutate and self.dry_run:
            print("DRY-RUN practice " + " ".join(args))
            return ""
        issues = self._load()
        verb = args[:2]
        if args[:1] == ("label",) or args[:1] == ("project",):
            return "{}"
        if verb == ("issue", "list"):
            label = self._opt(args, "--label")[0]
            state = self._opt(args, "--state")[0].upper()
            found = [i for i in issues if any(l["name"] == label for l in i["labels"]) and state in {"ALL", i["state"]}]
            return json.dumps(found)
        number = args[2] if len(args) > 2 else ""
        match = next((i for i in issues if str(i["number"]) == number), None)
        if verb == ("issue", "view"):
            return json.dumps(match or {})
        if verb == ("issue", "create"):
            new = max((i["number"] for i in issues), default=0) + 1
            issues.append({"number": new, "title": self._opt(args, "--title")[0], "body": self._opt(args, "--body")[0],
                           "state": "OPEN", "labels": [{"name": n} for n in self._opt(args, "--label")],
                           "url": f"practice://issues/{new}", "comments": []})
            self._save(issues)
            return f"practice://issues/{new}\n"
        if match is None:
            raise RuntimeError(f"practice issue #{number} does not exist")
        if verb == ("issue", "edit"):
            match["body"] = self._opt(args, "--body")[0]
            removed = set(self._opt(args, "--remove-label"))
            match["labels"] = [l for l in match["labels"] if l["name"] not in removed]
            match["labels"] += [{"name": n} for n in self._opt(args, "--add-label")]
        elif verb == ("issue", "comment"):
            match.setdefault("comments", []).append(self._opt(args, "--body")[0])
        elif verb == ("issue", "close"):
            match["state"] = "CLOSED"
        else:
            raise RuntimeError(f"practice store does not support {' '.join(args[:2])}")
        self._save(issues)
        return ""


def project_values(slug: str, kind: str, area: str, fields: dict[str, str], closed: bool) -> dict[str, str]:
    status = "Closed" if closed else ("Waiting on Client" if kind == "Client Ask" else "Open")
    return {"Client": slug, "Kind": kind, "Area": area, "Due": fields.get("Due", ""),
            "Default": fields.get("Default", ""), "Status": status}


def area_of(issue: dict) -> str:
    slug = label_value(issue, "area:")
    return next((name for name in sorted(check.ISSUE_AREAS) if slug_of(name) == slug), slug)


def cmd_list(gh: Gh, values: dict[str, str]) -> int:
    require(values, "client")
    slug, state = values["client"], values.get("state", "open")
    check_client(slug)
    if state not in STATES:
        raise Refused("--state must be open, closed, or all")
    kind_filter = values.get("kind", "")
    if kind_filter and kind_filter not in KINDS:
        raise Refused(f"--kind must be one of {sorted(KINDS)}")
    rows = []
    for issue in sorted(gh.issues(slug, state), key=lambda i: i["number"]):
        kind = kind_of(issue)
        if kind_filter and kind != kind_filter:
            continue
        status = "Closed" if issue.get("state", "").upper() == "CLOSED" else ("Waiting on Client" if kind == "Client Ask" else "Open")
        body = parse_body(issue.get("body", ""))
        due, signal = body.get("Due", "—"), body.get("Signal", "—")
        rows.append(f"| {issue['number']} | {kind or '—'} | {area_of(issue) or '—'} | {status} | {due} | {signal} | {issue['title']} |")
    print("| Number | Kind | Area | Status | Due | Signal | Title |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for row in rows:
        print(row)
    print(f"{len(rows)} client issue(s) for {slug}")
    return 0


def owner_role(slug: str) -> str:
    """The client's ## Owner Role from client.md, the default owning role of its issues."""
    path = check.CLIENTS_DIR / slug / "client.md"
    match = check.FRONT_MATTER_RE.match(path.read_text(encoding="utf-8")) if path.is_file() else None
    if not match:
        return ""
    general = dict(check.parse_sections(match.group(2), 1)).get("General Information", "")
    for section, content in check.parse_sections(general, 2):
        if section == "Owner Role":
            value = content.strip()
            return "" if value == "None" else value
    return ""


def cmd_open(gh: Gh, values: dict[str, str]) -> int:
    require(values, "client", "kind", "area", "summary", "issue", "next-step")
    slug, kind, area = values["client"], values["kind"], values["area"]
    check_client(slug)
    role = values.get("role") or owner_role(slug)
    if not role:
        raise Refused(f"--role is required: clients/{slug}/client.md names no Owner Role")
    if kind not in KINDS:
        raise Refused(f"--kind must be one of {sorted(KINDS)}")
    if area not in check.ISSUE_AREAS:
        raise Refused(f"--area must be one of {sorted(check.ISSUE_AREAS)} (formats/clients/decision-log.md -> Areas)")
    if check.role_statuses().get(role) != "Active":
        raise Refused(f"--role must be an Active role slug in system/user-roles.md, got {role!r}")
    due, default = values.get("due", ""), values.get("default", "")
    check_due(kind, due, default)
    signal = values.get("signal", "")
    check_signal(kind, signal)
    check_text(values)
    fields = {"Issue": values["issue"], "Next Step": values["next-step"], "Signal": signal, "Due": due, "Default": default}
    labels = [f"client:{slug}", f"kind:{KINDS[kind]}", f"area:{slug_of(area)}", f"role:{role}"]
    gh.ensure_labels(labels)
    args = ["issue", "create", "--repo", gh.repo, "--title", f"[{slug}] {kind}: {area} - {values['summary']}",
            "--body", make_body(fields)]
    for label in labels:
        args += ["--label", label]
    url = gh.run(*args, mutate=True).strip()
    if gh.dry_run:
        gh.set_fields("<new-issue-url>", project_values(slug, kind, area, fields, False))
        return 0
    match = URL_NUMBER_RE.search(url)
    if not match:
        raise RuntimeError(f"gh issue create returned no issue URL: {url!r}")
    for warning in gh.set_fields(url, project_values(slug, kind, area, fields, False)):
        print(warning)
    print(f"issue #{match.group(1)}")
    return 0


def cmd_update(gh: Gh, values: dict[str, str]) -> int:
    require(values, "client", "number")
    slug = values["client"]
    check_client(slug)
    issue = gh.issue(values["number"], slug)
    if issue.get("state", "").upper() != "OPEN":
        raise Refused(f"issue #{values['number']} is closed; a closed issue is history")
    kind = kind_of(issue)
    fields = parse_body(issue.get("body", ""))
    for name, option in (("Issue", "issue"), ("Next Step", "next-step"), ("Due", "due"), ("Default", "default"), ("Reminded", "reminded"),
                         ("Signal", "signal")):
        if option in values:
            fields[name] = values[option]
    if "reminded" in values:
        if kind != "Client Ask":
            raise Refused("only a Client Ask has a reminder")
        if parse_body(issue.get("body", "")).get("Reminded"):
            raise Refused(f"issue #{values['number']} already had its one reminder")
        try:
            dt.date.fromisoformat(values["reminded"])
        except ValueError:
            raise Refused("--reminded must be YYYY-MM-DD") from None
    check_due(kind, fields.get("Due", ""), fields.get("Default", ""))
    if "signal" in values or kind == "Risk":
        check_signal(kind, fields.get("Signal", ""))
    check_text(values)
    role_args: list[str] = []
    if "role" in values:
        role = values["role"]
        if check.role_statuses().get(role) != "Active":
            raise Refused(f"--role must be an Active role slug in system/user-roles.md, got {role!r}")
        old = label_value(issue, "role:")
        if old != role:
            gh.ensure_labels([f"role:{role}"])
            role_args = ["--add-label", f"role:{role}"] + (["--remove-label", f"role:{old}"] if old else [])
    gh.run("issue", "edit", values["number"], "--repo", gh.repo, "--body", make_body(fields), *role_args, mutate=True)
    for warning in gh.set_fields(issue.get("url", ""), project_values(slug, kind, area_of(issue), fields, False)):
        print(warning)
    print(f"updated issue #{values['number']}")
    return 0


def cmd_close(gh: Gh, values: dict[str, str], flags: set[str]) -> int:
    require(values, "client", "number", "resolution")
    slug = values["client"]
    check_client(slug)
    if {"no-decision", "default-applied"} <= flags:
        raise Refused("use --no-decision or --default-applied, not both")
    check_text(values)
    issue = gh.issue(values["number"], slug)
    if issue.get("state", "").upper() != "OPEN":
        raise Refused(f"issue #{values['number']} is already closed")
    kind = kind_of(issue)
    if "default-applied" in flags and kind != "Client Ask":
        raise Refused("only a Client Ask closes with its default applied")
    prefix = "Resolution: " + ("No decision recorded: " if "no-decision" in flags else "Default applied: " if "default-applied" in flags else "")
    gh.run("issue", "comment", values["number"], "--repo", gh.repo, "--body", prefix + values["resolution"], mutate=True)
    gh.run("issue", "close", values["number"], "--repo", gh.repo, mutate=True)
    fields = parse_body(issue.get("body", ""))
    for warning in gh.set_fields(issue.get("url", ""), project_values(slug, kind, area_of(issue), fields, True)):
        print(warning)
    print(f"closed issue #{values['number']}")
    return 0


def cmd_remind(gh: Gh, values: dict[str, str]) -> int:
    require(values, "client")
    slug = values["client"]
    check_client(slug)
    today = check.today()
    print("| Number | Due | Action | Title |")
    print("| --- | --- | --- | --- |")
    count = 0
    for issue in sorted(gh.issues(slug, "open"), key=lambda i: i["number"]):
        if kind_of(issue) != "Client Ask":
            continue
        body = parse_body(issue.get("body", ""))
        due_text = body.get("Due", "")
        try:
            due = dt.date.fromisoformat(due_text)
        except ValueError:
            print(f"| {issue['number']} | {due_text or '—'} | Fix: no valid Due | {issue['title']} |")
            count += 1
            continue
        if due < today and business_days_until(due, today) > 10:
            action = "Notice: more than 10 business days overdue; draft a dated notice (update-client-engagement pause)"
        elif due <= today:
            action = "Due: close answered or with the default applied"
        elif business_days_until(today, due) <= 2 and not body.get("Reminded"):
            action = "Remind: draft the one reminder, then record it with update --reminded"
        else:
            continue
        print(f"| {issue['number']} | {due_text} | {action} | {issue['title']} |")
        count += 1
    print(f"{count} ask(s) need action for {slug}")
    return 0


def main(argv: list[str]) -> int:
    root = Path(__file__).resolve().parent.parent
    if argv[:1] in (["-h"], ["--help"]):
        print(__doc__ or "")
        return 0
    try:
        command, values, flags = parse_args(argv)
        if "root" in values:
            root = Path(values.pop("root")).resolve()
        check.configure(root)
        if "today" in values:
            try:
                check.TODAY_OVERRIDE = dt.date.fromisoformat(values.pop("today"))
            except ValueError:
                raise Refused("--today must be YYYY-MM-DD") from None
        if command not in {"list", "open", "update", "close", "remind"}:
            raise Refused(f"unknown command {command!r}; use list, open, update, close, or remind")
        if values.get("client", "").startswith(PRACTICE_PREFIX):
            gh: Gh = PracticeGh(root, values["client"], "dry-run" in flags)
        else:
            repo, owner, project = work_layer()
            gh = Gh(repo, owner, project, "dry-run" in flags)
        if command == "list":
            return cmd_list(gh, values)
        if command == "open":
            return cmd_open(gh, values)
        if command == "update":
            return cmd_update(gh, values)
        if command == "close":
            return cmd_close(gh, values, flags)
        return cmd_remind(gh, values)
    except Refused as exc:
        print(f"REFUSED {exc}")
        return 1
    except (RuntimeError, OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
