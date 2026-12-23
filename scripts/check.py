#!/usr/bin/env python3
"""Lint every governed Markdown document, process, format, and inventory in the repository.

Usage:
  python3 scripts/check.py                  # whole repository
  python3 scripts/check.py <client-slug>    # one client folder
  python3 scripts/check.py --staged         # require updated/updated_by changes on staged data docs
  python3 scripts/check.py --root <path>    # lint another checkout (used by tests)
  python3 scripts/check.py --tasks          # print every process task, one line each, and run no check

Scope: with no argument it checks the framework and only the client folders changed since the remote main branch (all clients when an input every client lints against changed, or when git cannot say). `--all` checks everything, `--framework` checks no client folder, and a client slug checks that folder only.
Reports findings as ERROR or WARN; never edits a file. Exit code 1 on any ERROR.
"""
from __future__ import annotations

import datetime as dt
import functools
import json
import os
import re
import subprocess
import sys
import zoneinfo
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
PROCESS_DIR = ROOT / "process"
FORMATS_DIR = ROOT / "formats"
CLIENTS_DIR = ROOT / "clients"
ARCHIVE_DIR = ROOT / "archive"
SYSTEM_DIR = ROOT / "system"
SKILLS_DIR = ROOT / ".agents" / "skills"
SCRIPTS_DIR = ROOT / "scripts"

VENDORS = {"Claude", "OpenAI", "Gemini"}
SOR_MODES = {"Repository Markdown", "External System"}
ISSUE_AREAS = {"Client", "Contracted Products", "Access", "Process"}
USER_STATUSES = {"Active", "Retired"}
ROLE_STATUSES = {"Active", "Retired"}
SYSTEM_CATEGORIES = {
    "Work Management",
    "CRM",
    "Email",
    "Calendar",
    "Files",
    "Analytics",
    "Identity",
    "Messaging",
    "Meetings",
    "Signatures",
    "AI",
    "Other",
}
EXTERNAL_STATUSES = {"Planned", "Active", "Retired"}
PRICING_MODELS = {"Fixed Fee", "Per Unit", "Tiered", "Usage-Based", "Time and Materials"}
CONTRACT_CATEGORIES = {"Subscription Software", "Subscription Services", "One-Time Services"}
AGREEMENT_RE = re.compile(r"^Release ([1-9]\d*)( Pinned)?$")
FREQUENCIES = {"Daily", "Weekly", "Monthly", "Quarterly", "Annual", "One Time"}
RENEWAL_TERMS = {"Auto-Renew", "Manual Renewal", "Does Not Renew"}
BACKLOG_STATUSES = {"Proposed", "Ready", "In Progress", "Done", "Cancelled"}
BACKLOG_KINDS = {"Feature", "Bug", "Chore", "Docs"}
AGENT_NAMES = {"claude", "codex", "chatgpt", "gemini", "cursor", "agent", "ai", "bot"}
SKILL_VERBS = {"add", "find", "improve", "list", "process", "remove", "report", "review", "setup", "train", "update", "upgrade"}
# The skills that existed when skill groups were introduced. They keep their names: the grouped-name prefix rule does
# not apply to them, and every other group finding is a warning for them instead of an error. Never add a name here.
EXISTING_SKILL_NAMES = frozenset({
    "add-to-backlog", "find-next-steps", "improve-process", "list-my-skills", "process-backlog", "process-meeting-notes",
    "remove-user", "report-client-status", "report-product-catalog", "review-application-health", "review-open-issues",
    "review-question-journal", "review-source-backlog", "setup-application", "setup-client", "setup-my-account",
    "setup-order-form", "setup-user", "train-me", "update-client-engagement", "update-client-owner",
    "update-contracted-products", "update-legal-documents", "update-product", "upgrade-app",
})
SKILL_SECTIONS = [
    "When to use",
    "Inputs",
    "Reads",
    "Procedure",
    "Writes",
    "Stops when",
    "Never",
]
FORMAT_H2 = ["Purpose", "Location", "Header", "Body", "Rules", "Vocabularies", "Checks"]
SYSTEM_HEADER = ["title", "format", "format_version", "created", "created_by", "updated", "updated_by"]
CLIENT_HEADER = [
    "title",
    "format",
    "format_version",
    "client",
    "created",
    "created_by",
    "updated",
    "updated_by",
]
SYSTEM_FILES = {
    "users.md": "system/users",
    "user-roles.md": "system/user-roles",
    "external-systems.md": "system/external-systems",
    "application-backlog.md": "system/application-backlog",
    "question-journal.md": "system/question-journal",
    "management-checklist.md": "system/management-checklist",
    "work-layer.md": "system/work-layer",
    "proactive-runs.md": "system/proactive-runs",
    "source-backlog-reviews.md": "system/source-backlog-reviews",
    "organization.md": "system/organization",
}
RESERVED = [
    "AGENTS.md",
    "process/README.md",
    "process/AGENTS.md",
    "formats/README.md",
    "formats/AGENTS.md",
    ".agents/skills/README.md",
    ".agents/skills/AGENTS.md",
    "scripts/README.md",
    "scripts/AGENTS.md",
    "clients/README.md",
    "clients/AGENTS.md",
    "system/README.md",
    "system/AGENTS.md",
]
USER_FIELDS = ["Name", "Roles", "Assigned Clients", "Booking Links", "Status", "Notes"]
TEAM_COLUMNS = ["Role", "User"]
BOOKING_LENGTHS = ["15", "30", "60"]
BOOKING_URL_RE = re.compile(r"^https://(?:calendar\.app\.google/[A-Za-z0-9_-]+|calendar\.google\.com/calendar/appointments/\S+)$")
USER_SETUP_COLUMNS = ["Step", "Roles", "Check", "Fills"]
USER_SETUP_FILLS = {"Booking Links"}
ROLE_FIELDS = ["Display Name", "Purpose", "Core Tasks", "Processes", "Status"]
EXTERNAL_FIELDS = [
    "Display Name",
    "Category",
    "Status",
    "Purpose",
    "Coordination Guidance",
    "Data Mapping",
    "System Administration",
    "User Connection",
    "Agent Permissions",
    "User Setup",
    "Owner",
]
PRODUCT_FIELDS = [
    "Slug",
    "Description",
    "Specification",
    "Pricing Model",
    "Contract Category",
    "Pricing Unit",
    "Standard Price",
    "Price Options",
    "Price Floor",
    "Floor Approver",
    "Default Discounts",
    "Convenience Exit Flexibility",
    "Deliverables",
    "Client Responsibilities",
    "Service Limits",
    "Exclusions",
    "Onboarding",
    "Internal Notes",
]
DELIVERABLE_COLUMNS = ["Item", "Frequency", "Quantity", "Definition"]
PRICE_OPTION_COLUMNS = ["Label", "Price"]
DISCOUNT_COLUMNS = ["Condition", "Discount"]
CONTRACTED_SECTIONS = ["Contracted Products", "Ended Products", "Notes"]
CONTRACTED_COLUMNS = [
    "Product",
    "Specification",
    "Quantity",
    "Ceiling",
    "Unit",
    "Unit Price",
    "Frequency",
    "Starts",
    "Bills From",
    "Ends",
    "Renewal",
    "Notice Days",
    "Source",
    "Agreement",
]
ENDED_COLUMNS = CONTRACTED_COLUMNS + ["Ended", "Ended By"]
BACKLOG_FIELDS = [
    "Title",
    "Kind",
    "Owner",
    "Status",
    "Opened",
    "Request",
    "Refined Requirement",
    "Acceptance Criteria",
    "Plan",
    "Dependencies",
    "Resolution",
]
BACKLOG_REQUEST_FIELDS = [
    "Statement",
    "Problem and Trigger",
    "Desired Outcome",
    "In Scope",
    "Out of Scope",
    "Mechanisms and Records Affected",
    "Constraints",
    "Why Held",
    "Open Points",
]
BACKLOG_REQUIRED_REQUEST_FIELDS = [
    "Statement",
    "Problem and Trigger",
    "Desired Outcome",
    "In Scope",
    "Mechanisms and Records Affected",
]

CONTACT_EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PRICE_RE = re.compile(r"^\d+(?:\.\d+)? [A-Z]{3}$")
NEGATIVE_PRICE_RE = re.compile(r"^-\d+(?:\.\d+)? [A-Z]{3}$")
DISCOUNT_CONDITION_RE = re.compile(r"^Term of at least [1-9]\d* months$")
DISCOUNT_PERCENT_RE = re.compile(r"^[1-9]\d?%$")
DISCOUNT_SPEC_PREFIX = "Default discount: "
STANDARD_PRICE_RE = re.compile(r"^\d+\.\d{2} [A-Z]{3} (?P<frequency>.+?)(?P<placeholder> \(placeholder\))?$")
ORDER_PDF_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*\.pdf$")
WHOLE_RE = re.compile(r"^\d+$")
NUMBER_RE = re.compile(r"^\d+(?:\.\d+)?$")
CARD_RE = re.compile(r"\b(?:\d[ -]?){13,19}\b")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONT_MATTER_RE = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.S)
PRACTICE_PREFIX = "practice-"
STALE_SKILL_RE = re.compile(r"(?<![\w-])create-application(?![\w-])")
STALE_ACCOUNT_SKILL_RE = re.compile(r"(?<![\w-])setup-my-integrations(?![\w-])")
STALE_FORMAT_RE = re.compile(
    r"(?<![\w/])formats/(global-context|process|client|open-issues|open-items|decision-log|question-journal)\.md"
)
VERSION_CITATION_RE = re.compile(
    r"(?:formats/(?P<path>(?:system|clients|external)/[a-z0-9-]+)(?:\.md)?|`(?P<id>(?:system|clients|external)/[a-z0-9-]+)`)"
    r"[\s`(,]{0,4}(?:format_)?version (?P<ver>\d+)"
)
TASK_HEADING_LINE_RE = re.compile(r"^### Task \d+: \S")
TASK_CITATION_RE = re.compile(r"(?<![\w#])Task ([2-9]|\d{2,})(?![\w])")
STALE_ISSUES_RE = re.compile(r"(?<![\w-])open-issues(?:\.md|(?= #\d))")
STALE_OPEN_ITEMS_RE = re.compile(r"(?<![\w-])open-items(?:\.md|(?= #\d))")
# The retired client order-form record; the external layout contract `external/order-form.md` is current.
STALE_ORDER_FORM_RE = re.compile(r"(?<![\w-])(?:(?<!external/)order-form\.md|order-form\.pdf|products-and-services\.md|clients/order-form|system/products-and-services)")
ISSUE_SOURCE_RE = re.compile(r"issue #([1-9]\d*)")
LIFECYCLE_TITLE_RE = re.compile(r"^# Lifecycle Stage: ([a-z0-9-]+) \(version (\d+)\)$")
TASK_HEADING_RE = re.compile(r"^Task (\d+): \S.*$")
TASK_TYPES = [
    "Manual", "Agent Interactive", "Agent On Demand", "Agent Scheduled", "Agent Triggered", "Agent Review", "Code",
]
PERSON_TYPES = {"Manual", "Agent Interactive"}  # a person does the work or takes its decisions
NO_SKILL_TYPES = {"Manual", "Code"}
ENTRY_TYPES = {"Agent Scheduled": "schedule", "Agent Triggered": "trigger"}  # the front-matter entry that runs the task
AGENT_RESPONSIBLE = "Agent"
SKILL_VALUE_RE = re.compile(r"^`(?P<skill>[a-z0-9-]+)`(?: `(?P<mode>[a-z0-9-]+)`)?$")
CODE_VALUE_RE = re.compile(
    r"^`(?:(?P<script>scripts/[A-Za-z0-9_.-]+\.py)(?: [^`\s][^`]*)?|(?P<workflow>\.github/workflows/[A-Za-z0-9_.-]+\.ya?ml))`$"
)
# Retired stage structure (formats/system/process.md, Converting a stage-based process); each is an ERROR.
RETIRED_PROCESS_SECTION = "Stages"
RETIRED_TASK_FIELDS = ["Entry Criteria", "Owner", "Stage Skill", "Implementing Skills"]
RETIRED_HEADING_RE = re.compile(r"^Stage \d+:")
RETIRED_OWNER_RE = re.compile(r"^\s*(?:- )?Automation:", re.M)
RETIRED_SKILL_RE = re.compile(r"Manual \(Gap\)|External \(")
# Schedule and trigger entries in skill front matter (.agents/skills/AGENTS.md).
ENTRY_KINDS = {"schedule": "cadence", "trigger": "event"}
ENTRY_CADENCES = {"Daily", "Weekly", "Monthly", "Quarterly", "Annually"}
ENTRY_ACTIONS = {"Run", "Propose", "Remind"}
ALL_USERS = "All users"
ENTRY_FIRST_RE = re.compile(r"^  - mode: (?P<value>.*)$")
ENTRY_FIELD_RE = re.compile(r"^    (?P<key>[a-z]+): (?P<value>.*)$")
ENTRY_MODE_RE = re.compile(r"^(?:None|[a-z0-9]+(?:-[a-z0-9]+)*)$")
YAML_LEADING = set("'\"[]{}&*!|>%@`#,?-:")
TARGET_SCOPES = {"Client", "Prospect", "Management", "Application"}
DEFAULT_CADENCES = {"On Demand", "Daily", "Weekly", "Monthly", "Quarterly", "Annually"}
MANAGEMENT_FILE = "management.md"
WORK_LAYER_STATUSES = {"Disabled", "Enabled"}
WORK_LAYER_FIELDS = {
    "Mode": ["Status", "Repository", "Client Issues Project"],
    "Division of Work": ["In Repository Files", "In GitHub"],
    "Issues": ["Issue Types", "Client Issue Shape", "Content Rules", "Assignment"],
    "Sync": ["Direction", "Trigger"],
}
WORK_LAYER_TYPES = ["Client Issue", "In Flight Run", "Backlog Item"]
PROJECT_RE = re.compile(r"^[A-Za-z0-9_.-]+/\d+$")
WORK_LAYER_COLUMNS = ["Type", "Source", "Title Format", "Closes When"]
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
RUN_OUTCOMES = {"Completed", "Failed"}
RETIRED_RUN_OUTCOMES = {"Proposed", "Accepted", "Corrected", "Rejected", "Skipped"}  # rows logged before version 2
RUN_COLUMNS = ["#", "Date", "Process", "Task", "Skill", "Trigger", "Outcome", "Proposal"]
SOURCE_REVIEW_COLUMNS = ["#", "Date", "Application", "Rows Read", "Rows Offered", "Rows Unparsed"]
SOURCE_DISPOSITION_COLUMNS = ["Review", "Application", "Source Heading", "Source Status", "Fingerprint", "Verdict", "Reference"]
SOURCE_VERDICTS = {"Adopt", "Not Applicable", "Already Covered", "Defer"}
FINGERPRINT_RE = re.compile(r"^[0-9a-f]{12}$")
CHECKLIST_COLUMNS = ["#", "Process", "Period", "Completed", "Completed By", "Report"]
PROCESS_SECTIONS = [
    "Purpose",
    "Scope",
    "Target Scope",
    "Supervisor Role",
    "Cadence",
    "Default Cadence",
    "System of Record",
    "Inputs",
    "Tasks",
    "Outputs",
    "Rules",
    "Related",
]
OPTIONAL_PROCESS_SECTION = "Process Skill"
REPORTING_SECTION = "Reporting"
TASK_SECTIONS = [
    "Type",
    "Owner Role",
    "Description",
    "Graduation Criteria",
    "Branching and Terminal Paths",
    "Skill",
]
CODE_SECTION = "Code"
IN_FLIGHT_COLUMNS = ["#", "Opened", "Process", "Task", "Responsible", "Updated", "Status Notes"]
COMPLETED_COLUMNS = ["#", "Opened", "Completed", "Process", "Outcome", "Status Notes"]
SECRET_RE = re.compile(
    r"(?i)\b(password|api[_-]?key|secret|access[_-]?token|token)\b\s*[:=]\s*\S+"
)
PEM_RE = re.compile(r"BEGIN [A-Z ]*PRIVATE KEY")
EM_DASH = "\u2014"


def configure(root: Path) -> None:
    global ROOT, DOCS_DIR, PROCESS_DIR, FORMATS_DIR, CLIENTS_DIR, ARCHIVE_DIR, SYSTEM_DIR, SKILLS_DIR, SCRIPTS_DIR
    ROOT = root
    DOCS_DIR = ROOT / "docs"
    PROCESS_DIR = ROOT / "process"
    FORMATS_DIR = ROOT / "formats"
    CLIENTS_DIR = ROOT / "clients"
    ARCHIVE_DIR = ROOT / "archive"
    SYSTEM_DIR = ROOT / "system"
    SKILLS_DIR = ROOT / ".agents" / "skills"
    SCRIPTS_DIR = ROOT / "scripts"
    process_sections.cache_clear()
    process_map.cache_clear()
    skill_entries.cache_clear()
    gitignored.cache_clear()


def rel(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()


TODAY_ENV = "AINATIVE_TODAY"
TODAY_OVERRIDE: dt.date | None = None


def today() -> dt.date:
    """Today's date: the `--today` option, else the AINATIVE_TODAY test variable (empty counts as unset), else the real date."""
    if TODAY_OVERRIDE is not None:
        return TODAY_OVERRIDE
    value = os.environ.get(TODAY_ENV, "")
    if not value:
        return dt.date.today()
    if not DATE_RE.match(value):
        raise ValueError(f"{TODAY_ENV} must be YYYY-MM-DD, got {value!r}")
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{TODAY_ENV} must be YYYY-MM-DD, got {value!r}") from None


def valid_date(val: str) -> bool:
    if not DATE_RE.match(val):
        return False
    try:
        dt.date.fromisoformat(val)
        return True
    except ValueError:
        return False


def parse_sections(body: str, level: int = 1) -> list[tuple[str, str]]:
    prefix = "#" * level + " "
    sections: list[tuple[str, list[str]]] = []
    in_fence = False
    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
        if not in_fence and line.startswith(prefix) and not line.startswith("#" * (level + 1)):
            sections.append((line[len(prefix):].strip(), []))
        elif sections:
            sections[-1][1].append(line)
    return [(heading, "\n".join(lines).strip()) for heading, lines in sections]


def table_targets(text: str) -> set[str]:
    found: set[str] = set()
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        found.update(re.findall(r"\[[^\]]*\]\(([^)]+)\)", line))
    return found


def bullets(text: str, findings: list[str], where: str) -> list[str] | None:
    if text.strip() == "None":
        return []
    values: list[str] = []
    for line in [ln.strip() for ln in text.splitlines() if ln.strip()]:
        if not line.startswith("- "):
            findings.append(f"ERROR {where}: expected a bullet list or None")
            return None
        values.append(line[2:].strip())
    return values


def user_roles(text: str) -> list[str]:
    """The role slugs of a user's `## Roles`, in priority order (the first is the primary role)."""
    return [line.strip()[2:].strip() for line in text.splitlines() if line.strip().startswith("- ")]


def has_secret(text: str) -> bool:
    return bool(SECRET_RE.search(text) or PEM_RE.search(text))


TABLE_PIPE_RE = re.compile(r"(?<!\\)\|")


def split_table_row(line: str) -> list[str]:
    """Split one Markdown table row on unescaped pipes, stripping the outer pipes and turning each `\\|` into `|`."""
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|") and not inner.endswith("\\|"):
        inner = inner[:-1]
    return [cell.strip().replace("\\|", "|") for cell in TABLE_PIPE_RE.split(inner)]


def parse_table(val: str, expected_cols: list[str], findings: list[str], where: str) -> list[list[str]] | None:
    if val.strip() == "None":
        return []
    lines = [ln.strip() for ln in val.splitlines() if ln.strip()]
    if len(lines) < 2:
        findings.append(f"ERROR {where}: must be None or a Markdown table")
        return None
    cols = split_table_row(lines[0])
    if cols != expected_cols:
        findings.append(f"ERROR {where}: table columns must be {expected_cols}, got {cols}")
        return None
    rows: list[list[str]] = []
    for row_line in lines[2:]:
        cells = split_table_row(row_line)
        if len(cells) != len(expected_cols):
            findings.append(f"ERROR {where}: malformed row {row_line!r}")
            continue
        rows.append(cells)
    if not rows:
        findings.append(f"ERROR {where}: table has no rows; use None when empty")
    return rows


def records(body: str, findings: list[str], where: str) -> dict[str, list[tuple[str, str]]] | None:
    if body.strip() == "None":
        return {}
    parsed = parse_sections(body, 1)
    if not parsed:
        findings.append(f"ERROR {where}: body must be None or one # record per entry")
        return None
    out: dict[str, list[tuple[str, str]]] = {}
    for heading, content in parsed:
        if heading in out:
            findings.append(f"ERROR {where}: duplicate record {heading!r}")
        out[heading] = parse_sections(content, 2)
    return out


def fields_of(
    subs: list[tuple[str, str]], expected: list[str], findings: list[str], where: str
) -> dict[str, str] | None:
    names = [heading for heading, _ in subs]
    if names != expected:
        findings.append(f"ERROR {where}: ## sections must be {expected}, got {names}")
        return None
    out: dict[str, str] = {}
    for heading, value in subs:
        if not value.strip():
            findings.append(f"ERROR {where} -> ## {heading}: section cannot be empty")
            out[heading] = ""
        else:
            out[heading] = value.strip()
    return out


def load_formats(findings: list[str]) -> dict[str, int]:
    versions: dict[str, int] = {}
    if not FORMATS_DIR.is_dir():
        findings.append("ERROR formats/: directory missing")
        return versions
    for path in sorted(FORMATS_DIR.rglob("*.md")):
        if path.name in {"README.md", "AGENTS.md"}:
            continue
        identifier = path.relative_to(FORMATS_DIR).with_suffix("").as_posix()
        lines = path.read_text(encoding="utf-8").splitlines()
        title = lines[0].strip() if lines else ""
        match = re.match(r"^# Format: ([a-z0-9/-]+) \(version (\d+)\)$", title)
        if not match or match.group(1) != identifier:
            findings.append(f"ERROR {rel(path)}: first line must be '# Format: {identifier} (version N)'")
            continue
        versions[identifier] = int(match.group(2))
        h2 = [heading for heading, _ in parse_sections("\n".join(lines[1:]), 2)]
        for required in FORMAT_H2:
            if required not in h2:
                findings.append(f"ERROR {rel(path)}: missing '## {required}' section")
    return versions


def check_global_context(versions: dict[str, int], findings: list[str]) -> int:
    path = ROOT / "AGENTS.md"
    if not path.is_file():
        findings.append("ERROR AGENTS.md: missing root Global Context file")
        return 0
    version = versions.get("system/global-context")
    lines = path.read_text(encoding="utf-8").splitlines()
    if version is None:
        findings.append("ERROR AGENTS.md: formats/system/global-context.md is missing")
    else:
        expected = f"# AGENTS.md — global context (version {version})"
        if not lines or lines[0].strip() != expected:
            findings.append(f"ERROR AGENTS.md: first line must be {expected!r}")
    secs = parse_sections("\n".join(lines[1:]), 1)
    expected_h1 = [
        "Application Overview",
        "Scope and Out of Scope",
        "Target AI Environment",
        "Before You Act",
        "Every File",
        "Never",
    ]
    actual = [heading for heading, _ in secs]
    if actual != expected_h1:
        findings.append(f"ERROR AGENTS.md: # sections must be {expected_h1}, got {actual}")
    sec_map = dict(secs)
    scope = sec_map.get("Scope and Out of Scope", "")
    if [heading for heading, _ in parse_sections(scope, 2)] != ["In Scope", "Out of Scope"]:
        findings.append("ERROR AGENTS.md -> # Scope and Out of Scope: ## sections must be ['In Scope', 'Out of Scope']")
    target = sec_map.get("Target AI Environment", "")
    sub = parse_sections(target, 2)
    if [heading for heading, _ in sub] != ["Vendor", "Skill Invocation", "Native Capabilities"]:
        findings.append(
            "ERROR AGENTS.md -> # Target AI Environment: ## sections must be "
            "['Vendor', 'Skill Invocation', 'Native Capabilities']"
        )
    vendor = dict(sub).get("Vendor", "").strip()
    if vendor not in VENDORS:
        findings.append(f"ERROR AGENTS.md -> ## Vendor: {vendor!r} is not a known vendor")
    return 1


class Task(NamedTuple):
    """One parsed `### Task N: <Name>` of a process. Fields missing from the text are empty."""
    name: str
    type: str
    roles: list[str]
    skill: str
    mode: str
    code: str
    description: str


def parse_roles(value: str) -> list[str] | None:
    """A task's #### Owner Role as role slugs, or None when it is not a bullet list."""
    lines = [line.strip() for line in value.strip().splitlines() if line.strip()]
    if lines and all(line.startswith("- ") for line in lines):
        return [line[2:].strip() for line in lines]
    return None


def parse_task(name: str, body: str) -> Task:
    h4 = dict(parse_sections(body, 4))
    match = SKILL_VALUE_RE.match(h4.get("Skill", "").strip())
    return Task(
        name=name,
        type=h4.get("Type", "").strip(),
        roles=parse_roles(h4.get("Owner Role", "")) or [],
        skill=match.group("skill") if match else "",
        mode=(match.group("mode") or "") if match else "",
        code=h4.get(CODE_SECTION, "").strip().strip("`"),
        description=h4.get("Description", ""),
    )


def lifecycle_files() -> list[Path]:
    if not PROCESS_DIR.is_dir():
        return []
    return sorted(path for path in PROCESS_DIR.glob("*.md") if path.name not in {"README.md", "AGENTS.md"})


@functools.lru_cache(maxsize=None)
def process_sections() -> tuple[tuple[Path, str, str], ...]:
    """Every (lifecycle file, process name, process body) under process/. Reports nothing."""
    found: list[tuple[Path, str, str]] = []
    for path in lifecycle_files():
        lines = path.read_text(encoding="utf-8").splitlines()
        for name, body in parse_sections("\n".join(lines[1:]), 1):
            found.append((path, name, body))
    return tuple(found)


def process_tasks(body: str) -> list[Task]:
    return [parse_task(name, text) for name, text in parse_sections(dict(parse_sections(body, 2)).get("Tasks", ""), 3)]


@functools.lru_cache(maxsize=None)
def process_map() -> dict[str, dict[str, Task]]:
    """Every process name under process/ mapped to its task headings and parsed tasks. Reports nothing."""
    processes: dict[str, dict[str, Task]] = {}
    for _, name, body in process_sections():
        processes.setdefault(name, {task.name: task for task in process_tasks(body)})
    return processes


def mirrored(tasks: dict[str, Task]) -> bool:
    """The mirror rule: a process's runs are mirrored to GitHub only when a person may act in it."""
    return any(task.type in PERSON_TYPES for task in tasks.values())


def responsible_default(task: Task) -> str:
    """The Responsible value of a run that has just entered a task (formats/clients/process-runs.md)."""
    if task.type in PERSON_TYPES:
        return task.roles[0] if task.roles else ""
    return AGENT_RESPONSIBLE


def role_statuses() -> dict[str, str]:
    body = read_system_body("user-roles.md")
    return lint_roles(body, [], "") if body is not None else {}


def check_process_skill(slug: str, where: str, findings: list[str]) -> None:
    path = SKILLS_DIR / slug / "SKILL.md"
    if not path.is_file():
        findings.append(f"ERROR {where}: unknown skill {slug!r}")
        return
    match = FRONT_MATTER_RE.match(path.read_text(encoding="utf-8"))
    sections = dict(parse_sections(match.group(2), 2)) if match else {}
    if "Progress Record" not in sections:
        findings.append(f"ERROR {where}: Process Skill {slug!r} must have a '## Progress Record' section")
    modes = sections.get("Modes", "")
    for mode in ("open", "resume", "status"):
        if not re.search(rf"`{mode}`", modes):
            findings.append(f"ERROR {where}: Process Skill {slug!r} '## Modes' must name `{mode}`")


def task_skill_owners() -> dict[str, list[tuple[str, str, list[str]]]]:
    """Each skill named in a task's #### Skill, mapped to (process, task heading, Owner Role slugs). Reports nothing."""
    found: dict[str, list[tuple[str, str, list[str]]]] = {}
    for name, tasks in process_map().items():
        for task in tasks.values():
            if task.skill:
                found.setdefault(task.skill, []).append((name, task.name, task.roles))
    return found


def skill_task_files() -> dict[str, set[str]]:
    """Each skill named as a Task Skill (#### Skill) or Process Skill, mapped to the lifecycle stage files naming it."""
    found: dict[str, set[str]] = {}
    for path, _, body in process_sections():
        process_skill = dict(parse_sections(body, 2)).get(OPTIONAL_PROCESS_SECTION, "")
        named = re.findall(r"`([a-z0-9-]+)`", process_skill) + [task.skill for task in process_tasks(body) if task.skill]
        for skill in named:
            found.setdefault(skill, set()).add(path.stem)
    return found


def parse_front_matter(text: str) -> tuple[dict[str, str], list[dict[str, str]], list[str]] | None:
    """A skill's front matter: its top-level keys, its schedule and trigger entries, and malformed-entry problems.

    Top-level keys are the unindented `key: value` lines; indented lines belong only to a `schedule:` or `trigger:`
    list in the strict shape of .agents/skills/AGENTS.md. Returns None when there is no front matter.
    """
    match = FRONT_MATTER_RE.match(text)
    if not match:
        return None
    fields: dict[str, str] = {}
    entries: list[dict[str, str]] = []
    problems: list[str] = []
    kind = ""
    current: dict[str, str] | None = None
    for line in match.group(1).splitlines():
        if not line.strip():
            continue
        if not line[0].isspace():
            key, sep, value = line.partition(":")
            if sep:
                fields[key.strip()] = value.strip()
            kind, current = "", None
            if key.strip() in ENTRY_KINDS:
                if value.strip():
                    problems.append(f"front matter {key.strip()} must be empty, with its entries on the indented lines below")
                else:
                    kind = key.strip()
            continue
        if not kind:
            problems.append(f"indented front matter line {line.strip()!r} is outside a schedule or trigger list")
            continue
        first = ENTRY_FIRST_RE.match(line)
        if first:
            current = {"kind": kind, "keys": "mode", "mode": first.group("value").strip()}
            entries.append(current)
            continue
        field = ENTRY_FIELD_RE.match(line)
        if field and current is not None:
            current["keys"] += "," + field.group("key")
            current[field.group("key")] = field.group("value").strip()
            continue
        problems.append(f"malformed {kind} entry line {line.strip()!r}")
    return fields, entries, problems


def front_fields(text: str) -> dict[str, str]:
    parsed = parse_front_matter(text)
    return parsed[0] if parsed else {}


@functools.lru_cache(maxsize=None)
def skill_entries() -> tuple[tuple[str, dict[str, str]], ...]:
    """Every well-shaped schedule or trigger entry in skill front matter, as (skill, entry). Reports nothing."""
    found: list[tuple[str, dict[str, str]]] = []
    if not SKILLS_DIR.is_dir():
        return ()
    for folder in sorted(path for path in SKILLS_DIR.iterdir() if path.is_dir()):
        path = folder / "SKILL.md"
        parsed = parse_front_matter(path.read_text(encoding="utf-8")) if path.is_file() else None
        for entry in parsed[1] if parsed else []:
            if entry["keys"] == f"mode,{ENTRY_KINDS[entry['kind']]},action,owner":
                found.append((folder.name, entry))
    return tuple(found)


def entry_label(entry: dict[str, str]) -> str:
    return f"{entry['kind']} {entry[ENTRY_KINDS[entry['kind']]]} {entry['action']} ({entry['owner']})"


def entry_matches_task(entry: dict[str, str], task: Task) -> bool:
    """The entry runs, proposes for, or reminds about this task's skill in the task's mode."""
    return entry["mode"] == (task.mode or "None") or (entry["mode"] == "None" and not task.mode)


def check_entries(roles: dict[str, str], findings: list[str]) -> None:
    """The schedule and trigger entries in skill front matter against each other and the tasks in process/."""
    tasks = [(rel(path), name, task) for path, name, body in process_sections() for task in process_tasks(body)]
    management = management_processes()
    management_skills: dict[str, set[str]] = {}
    for _, name, task in tasks:
        if name in management and task.skill:
            management_skills.setdefault(task.skill, set()).add(management[name])
    described = {skill for _, _, task in tasks for skill in re.findall(r"`([a-z0-9-]+)`", task.description)}
    named = {task.skill for _, _, task in tasks if task.skill} | described
    if not SKILLS_DIR.is_dir():
        return
    for folder in sorted(path for path in SKILLS_DIR.iterdir() if path.is_dir()):
        path = folder / "SKILL.md"
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        parsed = parse_front_matter(text)
        if parsed is None:
            continue
        where = rel(path)
        _, entries, problems = parsed
        for problem in problems:
            findings.append(f"ERROR {where}: {problem}")
        for entry in entries:
            kind = entry["kind"]
            detail_key = ENTRY_KINDS[kind]
            expected = f"mode,{detail_key},action,owner"
            label = f"{kind} entry (mode {entry.get('mode', '')!r})"
            if entry["keys"] != expected:
                findings.append(f"ERROR {where}: malformed {label}: keys must be {expected.replace(',', ', ')} in that order")
                continue
            mode, detail, action, owner = entry["mode"], entry[detail_key], entry["action"], entry["owner"]
            if not ENTRY_MODE_RE.match(mode):
                findings.append(f"ERROR {where}: malformed {label}: mode must be a mode of the skill or None")
            elif mode != "None" and f"`{mode}`" not in text.split("\n---\n", 1)[-1]:
                findings.append(f"WARN  {where}: {label} names mode {mode!r}, which the skill never names in backticks")
            if kind == "schedule" and detail not in ENTRY_CADENCES:
                findings.append(f"ERROR {where}: malformed {label}: cadence {detail!r} is not one of {sorted(ENTRY_CADENCES)}")
            if kind == "trigger" and (
                not detail or ": " in detail or " #" in detail or detail[0] in YAML_LEADING
                or has_secret(detail) or CONTACT_EMAIL_RE.search(detail)
            ):
                findings.append(
                    f"ERROR {where}: malformed {label}: event must be plain text with no ': ', no ' #', no leading quote or "
                    "YAML indicator, and no credential or email address"
                )
            if action not in ENTRY_ACTIONS:
                findings.append(f"ERROR {where}: malformed {label}: action {action!r} is not one of {sorted(ENTRY_ACTIONS)}")
            if owner == ALL_USERS:
                if action != "Remind":
                    findings.append(f"ERROR {where}: malformed {label}: owner 'All users' is allowed only with action Remind")
            elif roles.get(owner) != "Active":
                findings.append(f"ERROR {where}: malformed {label}: owner {owner!r} is not an Active role slug or 'All users'")
            if action == "Run":
                if mode == "None":
                    findings.append(f"ERROR {where}: malformed {label}: a Run entry names a real mode of the skill")
                task_type = next(name for name, entry_kind in ENTRY_TYPES.items() if entry_kind == kind)
                if not any(
                    task.type == task_type and task.skill == folder.name and task.mode == mode and task.roles[:1] == [owner]
                    for _, _, task in tasks
                ):
                    findings.append(
                        f"ERROR {where}: {label} has action Run but no {task_type} task names this skill in mode {mode!r} "
                        f"with first Owner Role {owner!r}"
                    )
            elif owner != ALL_USERS and folder.name not in named:
                findings.append(f"WARN  {where}: {label} has action {action} but no task names this skill")
            if action == "Remind" and kind == "schedule" and folder.name in management_skills:
                cadences = management_skills[folder.name]
                if detail not in cadences:
                    findings.append(
                        f"ERROR {where}: {label} reminds about a Management process whose Default Cadence is "
                        f"{' or '.join(sorted(cadences))}, not {detail!r}"
                    )
    entries = skill_entries()
    for file, name, task in tasks:
        kind = ENTRY_TYPES.get(task.type)
        if not kind or not task.skill:
            continue
        owner = task.roles[0] if task.roles else ""
        if not any(
            skill == task.skill and entry["kind"] == kind and entry["mode"] == task.mode
            and entry["action"] == "Run" and entry["owner"] == owner
            for skill, entry in entries
        ):
            findings.append(
                f"ERROR {file} -> # {name} -> ### {task.name}: an {task.type} task needs a {kind} entry in the front matter of "
                f"{task.skill!r} with mode {task.mode or 'None'!r}, action Run, and owner {owner!r}"
            )


def skill_groups(roles: dict[str, str]) -> tuple[list[str], list[str]]:
    """(stage groups, role groups): one per lifecycle stage file, then one per Active role. A clashing slug is a stage group."""
    stage = [path.stem for path in lifecycle_files()]
    return stage, [slug for slug, status in roles.items() if status == "Active" and slug not in stage]


def fitting_group(named_in: set[str], skill_roles: list[str], role_groups: list[str]) -> str | None:
    """The group a skill clearly fits: the one stage file naming it, else its one role, else None (shared)."""
    if len(named_in) == 1:
        return next(iter(named_in))
    if len(set(skill_roles)) == 1 and skill_roles[0] in role_groups:
        return skill_roles[0]
    return None


def check_skill_group(
    name: str, fields: dict[str, str], skill_roles: list[str], named_in: set[str],
    groups: tuple[list[str], list[str]], where: str, findings: list[str],
) -> None:
    stage_groups, role_groups = groups
    level = "WARN " if name in EXISTING_SKILL_NAMES else "ERROR"
    group = fields.get("group", "")
    if "group" in fields and not group:
        findings.append(f"{level} {where}: front matter group is empty; name a group or remove the key for a shared skill")
    if group:
        if group in stage_groups:
            for other in sorted(named_in - {group}):
                findings.append(
                    f"{level} {where}: in stage group {group!r} but named as a Task Skill or Process Skill by process/{other}.md"
                )
        elif group in role_groups:
            if group not in skill_roles:
                findings.append(f"{level} {where}: in role group {group!r} but its roles do not hold {group!r}")
        else:
            findings.append(
                f"{level} {where}: group {group!r} is not a stage group (a lifecycle stage file in process/) "
                "or a role group (an Active role in system/user-roles.md)"
            )
        if name not in EXISTING_SKILL_NAMES and not name.startswith(f"{group}-"):
            findings.append(f"ERROR {where}: a new skill in group {group!r} is named '{group}-<verb>-<object>'")
        return
    for prefix in stage_groups + role_groups:
        if name.startswith(f"{prefix}-"):
            findings.append(f"{level} {where}: a shared skill's name starts with the group prefix '{prefix}-'; declare the group or rename it")
    fit = fitting_group(named_in, skill_roles, role_groups)
    if fit:
        kind = "stage" if fit in stage_groups else "role"
        findings.append(f"WARN  {where}: ungrouped, but fits the {kind} group {fit!r}; declare 'group: {fit}'")


def check_reporting(value: str | None, roles: dict[str, str], where: str, findings: list[str]) -> None:
    if value is None:
        findings.append(f"ERROR {where}: a Management process requires a '## Reporting' section")
        return
    recipient = re.search(r"^- Recipient: ([a-z0-9-]+)$", value, re.M)
    record = re.search(r"^- Record: `([^`]+)`$", value, re.M)
    if not recipient or not record:
        findings.append(f"ERROR {where}: must hold '- Recipient: <role-slug>' and '- Record: `<repository path>`'")
        return
    if roles.get(recipient.group(1)) != "Active":
        findings.append(f"ERROR {where}: recipient {recipient.group(1)!r} is not an Active role")
    if not (ROOT / record.group(1)).is_file():
        findings.append(f"ERROR {where}: record {record.group(1)!r} does not exist")


def management_processes() -> dict[str, str]:
    """Every process in process/management.md mapped to its Default Cadence. Reports nothing."""
    found: dict[str, str] = {}
    path = PROCESS_DIR / MANAGEMENT_FILE
    if not path.is_file():
        return found
    lines = path.read_text(encoding="utf-8").splitlines()
    for name, body in parse_sections("\n".join(lines[1:]), 1):
        found[name] = dict(parse_sections(body, 2)).get("Default Cadence", "").strip()
    return found


def period_key(cadence: str, day: dt.date) -> str:
    """The period a date falls in for a Default Cadence, as the management checklist writes it."""
    if cadence == "Weekly":
        year, week, _ = day.isocalendar()
        return f"{year}-W{week:02d}"
    if cadence == "Monthly":
        return f"{day.year}-{day.month:02d}"
    if cadence == "Quarterly":
        return f"{day.year}-Q{(day.month - 1) // 3 + 1}"
    if cadence == "Annually":
        return f"{day.year}"
    return day.isoformat()


PERIOD_PATTERNS = {
    "Daily": r"\d{4}-\d{2}-\d{2}",
    "On Demand": r"\d{4}-\d{2}-\d{2}",
    "Weekly": r"\d{4}-W(?:0[1-9]|[1-4]\d|5[0-3])",
    "Monthly": r"\d{4}-(?:0[1-9]|1[0-2])",
    "Quarterly": r"\d{4}-Q[1-4]",
    "Annually": r"\d{4}",
}


def lint_work_layer(body: str, findings: list[str], where: str) -> None:
    secs = parse_sections(body, 1)
    if [heading for heading, _ in secs] != list(WORK_LAYER_FIELDS):
        findings.append(f"ERROR {where}: # sections must be {list(WORK_LAYER_FIELDS)}")
        return
    values: dict[str, str] = {}
    for heading, text in secs:
        subs = parse_sections(text, 2)
        if [name for name, _ in subs] != WORK_LAYER_FIELDS[heading]:
            findings.append(f"ERROR {where} -> # {heading}: ## fields must be {WORK_LAYER_FIELDS[heading]}")
            continue
        for name, value in subs:
            if not value.strip():
                findings.append(f"ERROR {where} -> # {heading} -> ## {name}: section is empty")
            values[name] = value.strip()
    if "Status" not in values:
        return
    status, repository = values["Status"], values.get("Repository", "None")
    if status not in WORK_LAYER_STATUSES:
        findings.append(f"ERROR {where} -> ## Status: {status!r} is not a work layer status")
    if repository != "None" and not REPO_RE.match(repository):
        findings.append(f"ERROR {where} -> ## Repository: must be None or owner/name")
    if status == "Enabled" and not REPO_RE.match(repository):
        findings.append(f"ERROR {where} -> ## Repository: an Enabled work layer must name owner/name")
    project = values.get("Client Issues Project", "None")
    if project != "None" and not PROJECT_RE.match(project):
        findings.append(f"ERROR {where} -> ## Client Issues Project: must be None or owner/number")
    if status == "Enabled" and not PROJECT_RE.match(project):
        findings.append(f"ERROR {where} -> ## Client Issues Project: an Enabled work layer must name owner/number")
    rows = parse_table(values.get("Issue Types", ""), WORK_LAYER_COLUMNS, findings, f"{where} -> ## Issue Types")
    if rows is not None and [row[0] for row in rows] != WORK_LAYER_TYPES:
        findings.append(f"ERROR {where} -> ## Issue Types: rows must be exactly {WORK_LAYER_TYPES} in order")
    rules = values.get("Content Rules", "").lower()
    if "credential" not in rules or "contact" not in rules:
        findings.append(f"ERROR {where} -> ## Content Rules: must say an issue never holds a credential or a personal contact detail")
    if has_secret(body):
        findings.append(f"ERROR {where}: must not contain a credential")


def proactive_tasks() -> dict[tuple[str, str], Task]:
    """Agent Scheduled and Agent Triggered tasks: (process, task heading) -> task. Reports nothing."""
    return {
        (name, task.name): task
        for name, tasks in process_map().items()
        for task in tasks.values()
        if task.type in ENTRY_TYPES
    }


def lint_proactive_runs(body: str, findings: list[str], where: str) -> None:
    secs = parse_sections(body, 1)
    if [heading for heading, _ in secs] != ["Runs"]:
        findings.append(f"ERROR {where}: # sections must be ['Runs']")
        return
    rows = parse_table(secs[0][1], RUN_COLUMNS, findings, f"{where} -> # Runs")
    if not rows:
        return
    tasks = proactive_tasks()
    seen: set[int] = set()
    for number_text, day, process_name, task_name, skill, trigger, outcome, proposal in rows:
        try:
            number = int(number_text)
            if number <= 0 or number in seen:
                raise ValueError
            seen.add(number)
        except ValueError:
            findings.append(f"ERROR {where}: # {number_text!r} is duplicate or not a positive integer")
        if not valid_date(day):
            findings.append(f"ERROR {where}: Date must be YYYY-MM-DD")
        if has_secret(" ".join([trigger, proposal])) or CONTACT_EMAIL_RE.search(trigger) or CONTACT_EMAIL_RE.search(proposal):
            findings.append(f"ERROR {where}: a run row must not hold a credential or an email address")
        if task_name.startswith("Stage "):
            continue  # a row logged before version 2 is frozen history
        bound = tasks.get((process_name, task_name))
        if bound is None:
            findings.append(f"ERROR {where}: {process_name!r} / {task_name!r} is not an Agent Scheduled or Agent Triggered task")
        elif bound.skill != skill:
            findings.append(f"ERROR {where}: Skill {skill!r} is not the skill {bound.skill!r} named by {task_name!r}")
        if outcome not in RUN_OUTCOMES:
            retired = " (retired: valid only on rows logged before version 2)" if outcome in RETIRED_RUN_OUTCOMES else ""
            findings.append(f"ERROR {where}: Outcome {outcome!r} is not Completed or Failed{retired}")
        elif outcome == "Completed" and not COMMIT_RE.match(proposal):
            findings.append(f"ERROR {where}: a Completed run's Proposal is the hash of the commit it started from (7 to 40 hex)")
        elif outcome == "Failed" and proposal != "None":
            findings.append(f"ERROR {where}: a Failed run's Proposal is None")


def lint_source_backlog_reviews(body: str, backlog_headings: set[str], findings: list[str], where: str) -> None:
    secs = parse_sections(body, 1)
    if [heading for heading, _ in secs] != ["Reviews", "Dispositions"]:
        findings.append(f"ERROR {where}: # sections must be ['Reviews', 'Dispositions']")
        return
    reviews = parse_table(secs[0][1], SOURCE_REVIEW_COLUMNS, findings, f"{where} -> # Reviews") or []
    dispositions = parse_table(secs[1][1], SOURCE_DISPOSITION_COLUMNS, findings, f"{where} -> # Dispositions") or []
    applications: dict[str, str] = {}
    for row in reviews:
        number_text, day, application, *counts = row
        if not number_text.isdigit() or int(number_text) <= 0 or number_text in applications:
            findings.append(f"ERROR {where} -> # Reviews: # {number_text!r} is duplicate or not a positive integer")
        else:
            applications[number_text] = application
        if not valid_date(day):
            findings.append(f"ERROR {where} -> # Reviews: Date must be YYYY-MM-DD")
        if not application or application in {"None", "—"} or "/" in application:
            findings.append(f"ERROR {where} -> # Reviews: Application must be a short name with no '/'")
        if any(not count.isdigit() for count in counts):
            findings.append(f"ERROR {where} -> # Reviews: Rows Read, Rows Offered, and Rows Unparsed must be non-negative integers")
        if has_secret(" ".join(row)) or any(CONTACT_EMAIL_RE.search(cell) for cell in row):
            findings.append(f"ERROR {where} -> # Reviews: a row must not hold a credential or an email address")
    seen: set[tuple[str, str]] = set()
    for row in dispositions:
        review, application, heading, status, prints, verdict, reference = row
        cell_where = f"{where} -> # Dispositions -> {heading}"
        if review not in applications:
            findings.append(f"ERROR {cell_where}: Review {review!r} is not a # Reviews row")
        elif applications[review] != application:
            findings.append(f"ERROR {cell_where}: Application {application!r} differs from Review {review}'s {applications[review]!r}")
        if not re.fullmatch(r"APP-\d{4}", heading):
            findings.append(f"ERROR {cell_where}: Source Heading must look like APP-0001")
        elif (review, heading) in seen:
            findings.append(f"ERROR {cell_where}: Source Heading appears twice in Review {review}")
        seen.add((review, heading))
        if not status or status in {"None", "—"}:
            findings.append(f"ERROR {cell_where}: Source Status is required")
        if not FINGERPRINT_RE.match(prints):
            findings.append(f"ERROR {cell_where}: Fingerprint must be 12 lowercase hexadecimal characters")
        if verdict not in SOURCE_VERDICTS:
            findings.append(f"ERROR {cell_where}: Verdict {verdict!r} is not a source verdict")
        elif verdict == "Adopt" and reference not in backlog_headings:
            findings.append(f"ERROR {cell_where}: an Adopt Reference must be a heading in system/application-backlog.md, got {reference!r}")
        elif verdict == "Already Covered" and reference in {"", "—", "None"}:
            findings.append(f"ERROR {cell_where}: an Already Covered Reference must name what covers the row")
        elif verdict in {"Not Applicable", "Defer"} and reference != "—":
            findings.append(f"ERROR {cell_where}: a {verdict} Reference must be —")
        if has_secret(" ".join(row)) or any(CONTACT_EMAIL_RE.search(cell) for cell in row):
            findings.append(f"ERROR {cell_where}: a row must not hold a credential or an email address")


def lint_checklist(body: str, findings: list[str], where: str) -> None:
    secs = parse_sections(body, 1)
    if [heading for heading, _ in secs] != ["Completions"]:
        findings.append(f"ERROR {where}: # sections must be ['Completions']")
        return
    rows = parse_table(secs[0][1], CHECKLIST_COLUMNS, findings, f"{where} -> # Completions")
    if not rows:
        return
    cadences = management_processes()
    seen: set[int] = set()
    for number_text, process_name, period, completed, by, report in rows:
        try:
            number = int(number_text)
            if number <= 0 or number in seen:
                raise ValueError
            seen.add(number)
        except ValueError:
            findings.append(f"ERROR {where}: # {number_text!r} is duplicate or not a positive integer")
        if process_name not in cadences:
            findings.append(f"ERROR {where}: {process_name!r} is not a Management process in process/{MANAGEMENT_FILE}")
        elif not re.fullmatch(PERIOD_PATTERNS.get(cadences[process_name], PERIOD_PATTERNS["Daily"]), period):
            findings.append(f"ERROR {where}: Period {period!r} does not match the {cadences[process_name]} cadence of {process_name!r}")
        if cadences.get(process_name) in {"Daily", "On Demand"} and re.fullmatch(PERIOD_PATTERNS["Daily"], period) and not valid_date(period):
            findings.append(f"ERROR {where}: Period {period!r} is not a real date")
        if not valid_date(completed):
            findings.append(f"ERROR {where}: Completed must be YYYY-MM-DD")
        if not EMAIL_RE.match(by):
            findings.append(f"ERROR {where}: Completed By must be an email address")
        if report != "None" and not (ROOT / report).exists():
            findings.append(f"ERROR {where}: Report {report!r} does not exist")


def check_processes(findings: list[str]) -> int:
    count = 0
    if not PROCESS_DIR.is_dir():
        findings.append("ERROR process/: directory missing")
        return 0
    roles = role_statuses()
    seen_names: dict[str, str] = {}

    def active_role(slug: str, where: str) -> None:
        if slug not in roles:
            findings.append(f"ERROR {where}: unknown role {slug!r}")
        elif roles[slug] != "Active":
            findings.append(f"ERROR {where}: role {slug!r} is not Active")

    for path in lifecycle_files():
        count += 1
        lines = path.read_text(encoding="utf-8").splitlines()
        match = LIFECYCLE_TITLE_RE.match(lines[0].strip() if lines else "")
        if not match or match.group(1) != path.stem:
            findings.append(f"ERROR {rel(path)}: first line must be '# Lifecycle Stage: {path.stem} (version N)'")
        processes = parse_sections("\n".join(lines[1:]), 1)
        if not processes:
            findings.append(f"ERROR {rel(path)}: at least one '# <Process Name>' section is required")
        for name, body in processes:
            where = f"{rel(path)} -> # {name}"
            if name in seen_names:
                findings.append(f"ERROR {where}: duplicate process name (also in {seen_names[name]})")
            seen_names.setdefault(name, rel(path))
            secs = parse_sections(body, 2)
            actual = [heading for heading, _ in secs]
            if actual not in (
                PROCESS_SECTIONS,
                PROCESS_SECTIONS + [OPTIONAL_PROCESS_SECTION],
                PROCESS_SECTIONS + [REPORTING_SECTION],
                PROCESS_SECTIONS + [OPTIONAL_PROCESS_SECTION, REPORTING_SECTION],
            ):
                findings.append(f"ERROR {where}: ## sections must be {PROCESS_SECTIONS}, got {actual}")
            sec_map = dict(secs)
            for heading, value in secs:
                if not value.strip():
                    findings.append(f"ERROR {where} -> ## {heading}: section is empty")
            target_scope = sec_map.get("Target Scope", "").strip()
            if "Target Scope" in sec_map and target_scope not in TARGET_SCOPES:
                findings.append(f"ERROR {where} -> ## Target Scope: {target_scope!r} is not a target scope")
            default_cadence = sec_map.get("Default Cadence", "").strip()
            if "Default Cadence" in sec_map and default_cadence not in DEFAULT_CADENCES:
                findings.append(f"ERROR {where} -> ## Default Cadence: {default_cadence!r} is not a default cadence")
            is_management_file = path.name == MANAGEMENT_FILE
            if target_scope == "Management" and not is_management_file:
                findings.append(f"ERROR {where}: a Management process must live in process/{MANAGEMENT_FILE}")
            if is_management_file and "Target Scope" in sec_map and target_scope != "Management":
                findings.append(f"ERROR {where}: process/{MANAGEMENT_FILE} holds only Management processes")
            if target_scope == "Management":
                check_reporting(sec_map.get(REPORTING_SECTION), roles, f"{where} -> ## Reporting", findings)
            process_skill = sec_map.get(OPTIONAL_PROCESS_SECTION, "").strip()
            if OPTIONAL_PROCESS_SECTION in sec_map and process_skill != "None":
                named = re.findall(r"`([a-z0-9-]+)`", process_skill)
                if len(named) != 1:
                    findings.append(f"ERROR {where} -> ## Process Skill: name exactly one skill in backticks, or None")
                else:
                    check_process_skill(named[0], f"{where} -> ## Process Skill", findings)
            supervisor = sec_map.get("Supervisor Role", "").strip()
            if supervisor:
                if not SLUG_RE.match(supervisor):
                    findings.append(f"ERROR {where} -> ## Supervisor Role: must be a single role slug")
                else:
                    active_role(supervisor, f"{where} -> ## Supervisor Role")
            sor = parse_sections(sec_map.get("System of Record", ""), 3)
            if [heading for heading, _ in sor] != ["Mode", "Location"]:
                findings.append(f"ERROR {where} -> ## System of Record: ### sections must be ['Mode', 'Location']")
            sor_map = dict(sor)
            mode = sor_map.get("Mode", "").strip()
            if mode not in SOR_MODES:
                findings.append(f"ERROR {where} -> ### Mode: {mode!r} is not a system-of-record mode")
            if mode == "External System" and "https://" not in sor_map.get("Location", ""):
                findings.append(f"ERROR {where} -> ### Location: External System must include an https:// link")
            if RETIRED_PROCESS_SECTION in sec_map:
                findings.append(
                    f"ERROR {where} -> ## {RETIRED_PROCESS_SECTION}: retired; convert the process to '## Tasks' "
                    "(formats/system/process.md, Converting a stage-based process)"
                )
            tasks = parse_sections(sec_map.get("Tasks", ""), 3)
            process_skills: set[str] = set()
            if "Tasks" in sec_map and not tasks:
                findings.append(f"ERROR {where} -> ## Tasks: at least one task is required")
            for index, (task_name, task_body) in enumerate(tasks, start=1):
                task_where = f"{where} -> ### {task_name}"
                if RETIRED_HEADING_RE.match(task_name):
                    findings.append(f"ERROR {task_where}: '### Stage N:' is retired; write '### Task {index}: <Name>'")
                elif not task_name.startswith(f"Task {index}: ") or not TASK_HEADING_RE.match(task_name):
                    findings.append(f"ERROR {where} -> ## Tasks: expected 'Task {index}: <Name>', got {task_name!r}")
                h4 = parse_sections(task_body, 4)
                h4_names = [heading for heading, _ in h4]
                for retired in RETIRED_TASK_FIELDS:
                    if retired in h4_names:
                        findings.append(f"ERROR {task_where}: '#### {retired}' is retired (formats/system/process.md, Converting a stage-based process)")
                h4_map = dict(h4)
                task_type = h4_map.get("Type", "").strip()
                expected = TASK_SECTIONS + ([CODE_SECTION] if task_type == "Code" else [])
                if h4_names != expected:
                    findings.append(f"ERROR {task_where}: #### sections must be {expected}, got {h4_names}")
                for heading, value in h4:
                    if not value.strip():
                        findings.append(f"ERROR {task_where} -> #### {heading}: section is empty")
                if "Type" in h4_map and task_type and task_type not in TASK_TYPES:
                    findings.append(f"ERROR {task_where} -> #### Type: {task_type!r} is not a task type")
                if task_type != "Code" and CODE_SECTION in h4_map:
                    findings.append(f"ERROR {task_where} -> #### {CODE_SECTION}: only a Code task has '#### Code'")
                owner_value = h4_map.get("Owner Role", "")
                if RETIRED_OWNER_RE.search(owner_value):
                    findings.append(f"ERROR {task_where} -> #### Owner Role: an 'Automation:' owner is retired; a task is owned by a role")
                owner_roles = parse_roles(owner_value)
                if "Owner Role" in h4_map and owner_value.strip() and owner_roles is None:
                    findings.append(f"ERROR {task_where} -> #### Owner Role: must be a bullet list of role slugs")
                owner_roles = owner_roles or []
                if len(set(owner_roles)) != len(owner_roles):
                    findings.append(f"ERROR {task_where} -> #### Owner Role: duplicate role slug")
                for slug in owner_roles:
                    if not SLUG_RE.match(slug):
                        findings.append(f"ERROR {task_where} -> #### Owner Role: {slug!r} is not a role slug")
                    else:
                        active_role(slug, f"{task_where} -> #### Owner Role")
                skill_value = h4_map.get("Skill", "").strip()
                if RETIRED_SKILL_RE.search(skill_value):
                    findings.append(f"ERROR {task_where} -> #### Skill: 'Manual (Gap)' and 'External (...)' are retired; use Type Manual and Skill None")
                elif "Skill" in h4_map and skill_value:
                    skill_match = SKILL_VALUE_RE.match(skill_value)
                    if task_type in NO_SKILL_TYPES:
                        if skill_value != "None":
                            findings.append(f"ERROR {task_where} -> #### Skill: a {task_type} task names no skill; write None")
                    elif skill_value == "None" or not skill_match:
                        findings.append(
                            f"ERROR {task_where} -> #### Skill: an {task_type or 'Agent'} task names exactly one skill in backticks, "
                            "optionally followed by its mode in backticks"
                        )
                    else:
                        skill, mode = skill_match.group("skill"), skill_match.group("mode")
                        process_skills.add(skill)
                        skill_path = SKILLS_DIR / skill / "SKILL.md"
                        if not skill_path.is_file():
                            findings.append(f"ERROR {task_where} -> #### Skill: unknown skill {skill!r}")
                        elif mode and f"`{mode}`" not in skill_path.read_text(encoding="utf-8").split("\n---\n", 1)[-1]:
                            findings.append(f"WARN  {task_where} -> #### Skill: mode {mode!r} does not appear in backticks in {skill}/SKILL.md")
                        if task_type in ENTRY_TYPES and not mode:
                            findings.append(f"ERROR {task_where} -> #### Skill: an {task_type} task names its skill's mode")
                if task_type == "Code":
                    code_value = h4_map.get(CODE_SECTION, "").strip()
                    code_match = CODE_VALUE_RE.match(code_value)
                    if code_value and not code_match:
                        findings.append(
                            f"ERROR {task_where} -> #### Code: must be `scripts/<file>.py <subcommand>` or `.github/workflows/<file>.yml`"
                        )
                    elif code_match and not (ROOT / (code_match.group("script") or code_match.group("workflow"))).is_file():
                        findings.append(
                            f"ERROR {task_where} -> #### Code: {code_match.group('script') or code_match.group('workflow')!r} does not exist"
                        )
            if target_scope == "Management" and len(process_skills) != 1:
                findings.append(
                    f"ERROR {where} -> ## Tasks: a Management process is completed by exactly one skill, got {sorted(process_skills)}"
                )
    return count


def inventory_files(folder: Path, pattern: str, skip: set[str]) -> set[str]:
    return {path.name for path in folder.glob(pattern) if path.name not in skip}


@functools.lru_cache(maxsize=None)
def gitignored(path: Path) -> bool:
    """True when path is ignored. Works in a checkout and in a copy that has .gitignore but no .git."""
    try:
        completed = subprocess.run(
            ["git", "check-ignore", "-q", "--no-index", "--", path.as_posix()],
            cwd=ROOT,
            capture_output=True,
            check=False,
        )
    except OSError:
        return False
    return completed.returncode == 0


def repository_docs() -> set[str]:
    """Docs an operator has explicitly kept in the repository. Ignored local docs are omitted."""
    expected: set[str] = set()
    if not DOCS_DIR.is_dir():
        return expected
    for path in DOCS_DIR.rglob("*.md"):
        if path.name in {"README.md", "AGENTS.md"} and path.parent == DOCS_DIR:
            continue
        if gitignored(path):
            continue
        expected.add(path.relative_to(DOCS_DIR).as_posix())
    return expected


def check_one_inventory(readme: Path, expected: set[str], findings: list[str]) -> int:
    if not readme.is_file():
        findings.append(f"ERROR {rel(readme)}: missing inventory file")
        return 0
    found = table_targets(readme.read_text(encoding="utf-8"))
    for item in sorted(expected - found):
        findings.append(f"ERROR {rel(readme)}: inventory is missing entry for {item!r}")
    for item in sorted(found - expected):
        findings.append(f"ERROR {rel(readme)}: inventory lists {item!r}, which is not on disk")
    return 1


def check_inventories(findings: list[str]) -> int:
    docs_expected = repository_docs()
    format_expected = {
        path.relative_to(FORMATS_DIR).as_posix()
        for path in FORMATS_DIR.rglob("*.md")
        if path.name not in {"README.md", "AGENTS.md"}
    }
    skill_expected = {
        f"{path.name}/SKILL.md" for path in SKILLS_DIR.iterdir() if path.is_dir() and (path / "SKILL.md").is_file()
    }
    count = 0
    count += check_one_inventory(DOCS_DIR / "README.md", docs_expected, findings)
    count += check_one_inventory(
        PROCESS_DIR / "README.md", inventory_files(PROCESS_DIR, "*.md", {"README.md", "AGENTS.md"}), findings
    )
    count += check_one_inventory(FORMATS_DIR / "README.md", format_expected, findings)
    count += check_one_inventory(SKILLS_DIR / "README.md", skill_expected, findings)
    count += check_one_inventory(SCRIPTS_DIR / "README.md", inventory_files(SCRIPTS_DIR, "*.py", set()), findings)
    count += check_one_inventory(
        SYSTEM_DIR / "README.md", inventory_files(SYSTEM_DIR, "*.md", {"README.md", "AGENTS.md"}), findings
    )
    return count


def check_reserved(findings: list[str]) -> None:
    for item in RESERVED:
        if not (ROOT / item).is_file():
            findings.append(f"ERROR {item}: reserved framework file is missing")


def check_skills(findings: list[str]) -> int:
    count = 0
    if not SKILLS_DIR.is_dir():
        findings.append("ERROR .agents/skills/: directory missing")
        return 0
    roles = role_statuses()
    task_owners = task_skill_owners()
    task_files = skill_task_files()
    groups = skill_groups(roles)
    for folder in sorted(path for path in SKILLS_DIR.iterdir() if path.is_dir()):
        path = folder / "SKILL.md"
        count += 1
        if not path.is_file():
            findings.append(f"ERROR {rel(folder)}: missing SKILL.md")
            continue
        text = path.read_text(encoding="utf-8")
        match = FRONT_MATTER_RE.match(text)
        if not match:
            findings.append(f"ERROR {rel(path)}: missing YAML front matter")
            continue
        fields = front_fields(text)  # unindented keys only; schedule and trigger entries are checked in check_entries
        if fields.get("name") != folder.name:
            findings.append(f"ERROR {rel(path)}: front matter name must be {folder.name!r}")
        group = fields.get("group", "")
        core = folder.name[len(group) + 1:] if group and folder.name.startswith(f"{group}-") else folder.name
        words = core.split("-")
        if not SLUG_RE.match(folder.name) or not 2 <= len(words) <= 4 or words[0] not in SKILL_VERBS:
            findings.append(
                f"WARN  {rel(path)}: skill name {folder.name!r} should be <verb>-<object>, 2 to 4 kebab-case words, "
                f"starting with one of {sorted(SKILL_VERBS)}"
            )
        if not fields.get("description"):
            findings.append(f"ERROR {rel(path)}: front matter description is empty")
        summary = fields.get("summary", "")
        if not summary:
            findings.append(f"ERROR {rel(path)}: front matter summary is missing or empty")
        elif len(summary.split()) > 25:
            findings.append(f"ERROR {rel(path)}: front matter summary is {len(summary.split())} words; the limit is 25")
        skill_roles = [slug.strip() for slug in fields.get("roles", "").split(",") if slug.strip()]
        if not skill_roles:
            findings.append(f"ERROR {rel(path)}: front matter roles is missing or empty; list Active role slugs, comma separated")
        for slug in skill_roles:
            if slug not in roles:
                findings.append(f"ERROR {rel(path)}: front matter roles names unknown role {slug!r}")
            elif roles[slug] != "Active":
                findings.append(f"ERROR {rel(path)}: front matter roles names role {slug!r}, which is not Active")
        check_skill_group(folder.name, fields, skill_roles, task_files.get(folder.name, set()), groups, rel(path), findings)
        for process_name, task_name, owners in task_owners.get(folder.name, []):
            for owner in owners:
                if owner not in skill_roles:
                    findings.append(
                        f"WARN  {rel(path)}: {process_name} -> {task_name!r} names it, but its Owner Role {owner!r} is not in its roles"
                    )
        headings = [heading for heading, _ in parse_sections(match.group(2), 2)]
        for required in SKILL_SECTIONS:
            if required not in headings:
                findings.append(f"ERROR {rel(path)}: missing '## {required}' section")
    check_entries(roles, findings)
    return count


def check_cross_references(path: Path, text: str, versions: dict[str, int], findings: list[str]) -> None:
    in_fence = False
    for number, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or number == 1 or TASK_HEADING_LINE_RE.match(line):
            continue
        for match in VERSION_CITATION_RE.finditer(line):
            identifier = match.group("path") or match.group("id")
            if identifier in versions and int(match.group("ver")) != versions[identifier]:
                findings.append(
                    f"WARN  {rel(path)}:{number}: cites {identifier} version {match.group('ver')}, but its format_version is {versions[identifier]}"
                )
        if TASK_CITATION_RE.search(line):
            findings.append(f"WARN  {rel(path)}:{number}: cite a task by name, not by number")


def check_stale_references(versions: dict[str, int], findings: list[str]) -> None:
    roots = [ROOT / "AGENTS.md", ROOT / "README.md", ROOT / "scripts" / "README.md", ROOT / "scripts" / "AGENTS.md"]
    for folder in (PROCESS_DIR, FORMATS_DIR, SYSTEM_DIR, CLIENTS_DIR, DOCS_DIR, SKILLS_DIR, ARCHIVE_DIR):
        if folder.is_dir():
            roots.extend(folder.rglob("*.md"))
    seen: set[Path] = set()
    for path in roots:
        if not path.is_file() or path in seen or gitignored(path):
            continue
        seen.add(path)
        text = path.read_text(encoding="utf-8")
        if STALE_SKILL_RE.search(text):
            findings.append(f"ERROR {rel(path)}: stale skill reference 'create-application'")
        if STALE_FORMAT_RE.search(text):
            findings.append(f"ERROR {rel(path)}: stale flat format path; use formats/system/, formats/clients/, or formats/external/")
        if (
            ARCHIVE_DIR not in path.parents
            and path not in {SYSTEM_DIR / "application-backlog.md", SYSTEM_DIR / "source-backlog-reviews.md"}
            and STALE_ACCOUNT_SKILL_RE.search(text)
        ):
            findings.append(f"ERROR {rel(path)}: stale skill reference 'setup-my-integrations'; use setup-my-account")
        if ARCHIVE_DIR not in path.parents and STALE_ISSUES_RE.search(text):
            findings.append(f"ERROR {rel(path)}: stale open-issues reference; client issues live in GitHub (system/work-layer.md)")
        if (
            ARCHIVE_DIR not in path.parents
            and path != SYSTEM_DIR / "application-backlog.md"
            and STALE_OPEN_ITEMS_RE.search(text)
        ):
            findings.append(
                f"ERROR {rel(path)}: stale open-items reference; process runs are in process-runs.md and client issues live in GitHub"
            )
        if (
            ARCHIVE_DIR not in path.parents
            and path not in {SYSTEM_DIR / "application-backlog.md", SYSTEM_DIR / "source-backlog-reviews.md"}
            and STALE_ORDER_FORM_RE.search(text)
        ):
            findings.append(
                f"ERROR {rel(path)}: stale order-form reference; signed order forms are PDFs and contracted-products.md holds the product lines"
            )
        if not any(folder in path.parents for folder in (SYSTEM_DIR, CLIENTS_DIR, DOCS_DIR, ARCHIVE_DIR)):
            check_cross_references(path, text, versions, findings)


def header_and_body(
    path: Path,
    expected_format: str,
    versions: dict[str, int],
    findings: list[str],
    client: str | None,
) -> tuple[dict[str, str], str]:
    where = rel(path)
    text = path.read_text(encoding="utf-8")
    match = FRONT_MATTER_RE.match(text)
    if not match:
        findings.append(f"ERROR {where}: missing YAML front matter header")
        return {}, text
    header: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            findings.append(f"ERROR {where}: malformed header line {line!r}")
            continue
        key, _, value = line.partition(":")
        header[key.strip()] = value.strip()
    expected_keys = CLIENT_HEADER if expected_format.startswith("clients/") else SYSTEM_HEADER
    if list(header.keys()) != expected_keys:
        findings.append(f"ERROR {where}: header keys must be {expected_keys} in order, got {list(header.keys())}")
    if header.get("format") != expected_format:
        findings.append(f"ERROR {where}: header format must be {expected_format!r}, got {header.get('format')!r}")
    expected_version = str(versions.get(expected_format, ""))
    if not expected_version:
        findings.append(f"ERROR {where}: format {expected_format!r} is not a registered contract")
    elif header.get("format_version") != expected_version:
        findings.append(
            f"ERROR {where}: header format_version must be {expected_version}, got {header.get('format_version')!r}"
        )
    if client is not None and header.get("client") != client:
        findings.append(f"ERROR {where}: header client must be {client!r}, got {header.get('client')!r}")
    for key in ("created", "updated"):
        if not valid_date(header.get(key, "")):
            findings.append(f"ERROR {where}: header {key} must be YYYY-MM-DD")
    for key in ("created_by", "updated_by"):
        value = header.get(key, "")
        if not EMAIL_RE.match(value) or value.split("@")[0].lower() in AGENT_NAMES:
            findings.append(f"ERROR {where}: header {key} must be a human operator email, got {value!r}")
    return header, match.group(2)


def reference_sets() -> tuple[set[str], set[str]]:
    processes = set(process_map())
    skills = {
        path.name for path in SKILLS_DIR.iterdir() if path.is_dir() and (path / "SKILL.md").is_file()
    } if SKILLS_DIR.is_dir() else set()
    return processes, skills


def lint_roles(body: str, findings: list[str], where: str) -> dict[str, str]:
    parsed = records(body, findings, where)
    statuses: dict[str, str] = {}
    if parsed is None:
        return statuses
    processes, _ = reference_sets()
    for heading, subs in parsed.items():
        if not SLUG_RE.match(heading):
            findings.append(f"ERROR {where} -> # {heading}: role heading must be a lowercase kebab-case slug")
        got = fields_of(subs, ROLE_FIELDS, findings, f"{where} -> # {heading}")
        if got is None:
            continue
        if got["Display Name"] == "None" or got["Purpose"] == "None":
            findings.append(f"ERROR {where} -> # {heading}: Display Name and Purpose are required")
        if got["Status"] not in ROLE_STATUSES:
            findings.append(f"ERROR {where} -> # {heading} -> ## Status: {got['Status']!r} is not a role status")
        statuses[heading] = got["Status"]
        for label, known in (("Processes", processes),):
            values = bullets(got[label], findings, f"{where} -> # {heading} -> ## {label}")
            if values is None:
                continue
            for value in values:
                if value not in known:
                    findings.append(f"ERROR {where} -> # {heading} -> ## {label}: unknown reference {value!r}")
    return statuses


def booking_links(text: str, findings: list[str], where: str) -> dict[str, str]:
    """Parse the three Booking Links bullets; return {length: url-or-None}."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    labels = [line[2:].split(":", 1)[0].strip() if line.startswith("- ") and ":" in line else "" for line in lines]
    if labels != BOOKING_LENGTHS:
        findings.append(f"ERROR {where}: must be exactly the bullets '- 15: ...', '- 30: ...', and '- 60: ...' in order")
        return {}
    links: dict[str, str] = {}
    for label, line in zip(labels, lines):
        value = line[2:].split(":", 1)[1].strip()
        if value != "None" and not BOOKING_URL_RE.match(value):
            findings.append(f"ERROR {where}: the {label}-minute link must be a Google Calendar booking page URL or None, got {value!r}")
        links[label] = value
    return links


def lint_users(body: str, role_status: dict[str, str], findings: list[str], where: str) -> dict[str, str]:
    parsed = records(body, findings, where)
    statuses: dict[str, str] = {}
    if parsed is None:
        return statuses
    for heading, subs in parsed.items():
        if not EMAIL_RE.match(heading):
            findings.append(f"ERROR {where} -> # {heading}: user heading must be an email address")
        got = fields_of(subs, USER_FIELDS, findings, f"{where} -> # {heading}")
        if got is None:
            continue
        if has_secret(got["Notes"]):
            findings.append(f"ERROR {where} -> # {heading}: Notes must not contain a credential")
        if got["Name"] == "None":
            findings.append(f"ERROR {where} -> # {heading} -> ## Name: a name is required")
        if got["Status"] not in USER_STATUSES:
            findings.append(f"ERROR {where} -> # {heading} -> ## Status: {got['Status']!r} is not a user status")
        statuses[heading] = got["Status"]
        roles_where = f"{where} -> # {heading} -> ## Roles"
        roles = bullets(got["Roles"], findings, roles_where)
        if roles is not None and not roles:
            findings.append(f"ERROR {roles_where}: at least one role is required, the primary role first")
        if roles and len(set(roles)) != len(roles):
            findings.append(f"ERROR {roles_where}: a role is listed more than once")
        for role in roles or []:
            if role not in role_status:
                findings.append(f"ERROR {roles_where}: unknown role {role!r}")
            elif got["Status"] == "Active" and role_status[role] != "Active":
                findings.append(f"ERROR {roles_where}: an Active user holds only Active roles, but {role!r} is {role_status[role]}")
        booking_links(got["Booking Links"], findings, f"{where} -> # {heading} -> ## Booking Links")
        clients = bullets(got["Assigned Clients"], findings, f"{where} -> # {heading} -> ## Assigned Clients") or []
        if len(set(clients)) != len(clients):
            findings.append(f"ERROR {where} -> # {heading} -> ## Assigned Clients: duplicate client slug")
        if clients and got["Status"] == "Retired":
            findings.append(f"ERROR {where} -> # {heading}: a Retired user must have Assigned Clients of None")
        for slug in clients:
            if not SLUG_RE.match(slug):
                findings.append(f"ERROR {where} -> # {heading} -> ## Assigned Clients: {slug!r} is not a client slug")
            elif slug.startswith(PRACTICE_PREFIX):
                findings.append(f"ERROR {where} -> # {heading} -> ## Assigned Clients: {slug!r} is a practice client and is never assigned")
            elif not (CLIENTS_DIR / slug).is_dir():
                findings.append(f"ERROR {where} -> # {heading} -> ## Assigned Clients: clients/{slug}/ does not exist")
    return statuses


def lint_external(body: str, users: set[str], findings: list[str], where: str, role_status: dict[str, str] | None = None) -> None:
    role_status = role_status or {}
    parsed = records(body, findings, where)
    if not parsed:
        return
    for heading, subs in parsed.items():
        if not SLUG_RE.match(heading):
            findings.append(f"ERROR {where} -> # {heading}: system heading must be a lowercase kebab-case slug")
        got = fields_of(subs, EXTERNAL_FIELDS, findings, f"{where} -> # {heading}")
        if got is None:
            continue
        if has_secret("\n".join(got.values())):
            findings.append(f"ERROR {where} -> # {heading}: a credential must not be stored in external-system guidance")
        if got["Display Name"] == "None" or got["Purpose"] == "None":
            findings.append(f"ERROR {where} -> # {heading}: Display Name and Purpose are required")
        if got["Category"] not in SYSTEM_CATEGORIES:
            findings.append(f"ERROR {where} -> # {heading} -> ## Category: {got['Category']!r} is not a category")
        if got["Status"] not in EXTERNAL_STATUSES:
            findings.append(f"ERROR {where} -> # {heading} -> ## Status: {got['Status']!r} is not a system status")
        owner = got["Owner"]
        if owner != "None" and owner not in users:
            findings.append(f"ERROR {where} -> # {heading} -> ## Owner: unknown user {owner!r}")
        perm_where = f"{where} -> # {heading} -> ## Agent Permissions"
        entries = agent_permissions(got["Agent Permissions"], findings, perm_where)
        if entries and heading == PASSWORD_MANAGER_RECORD:
            findings.append(f"ERROR {perm_where}: the password manager grants the agent nothing; write None")
        for row in parse_table(got["User Setup"], USER_SETUP_COLUMNS, findings, f"{where} -> # {heading} -> ## User Setup") or []:
            step, roles, check_text, fills = row
            row_where = f"{where} -> # {heading} -> ## User Setup"
            if not step or not check_text:
                findings.append(f"ERROR {row_where}: Step and Check are required")
            if roles != "All":
                for role in (part.strip() for part in roles.split(",")):
                    if role not in role_status:
                        findings.append(f"ERROR {row_where}: Roles {role!r} is not a role in system/user-roles.md")
                    elif role_status[role] != "Active":
                        findings.append(f"ERROR {row_where}: Roles {role!r} is not an Active role")
            if fills != "—" and fills not in USER_SETUP_FILLS:
                findings.append(f"ERROR {row_where}: Fills {fills!r} must be — or a system/users.md field ({', '.join(sorted(USER_SETUP_FILLS))})")


# Agent permissions: the vendor-neutral `## Agent Permissions` entries of system/external-systems.md, their
# mapping to the Claude settings syntax, the fixed deny list, and the settings drift check. scripts/setup-scripts.py
# imports these to write the settings file, so the writer and the check share one implementation.
PASSWORD_MANAGER_RECORD = "password-manager"
CLAUDE_SETTINGS = Path(".claude") / "settings.json"
PERM_NAME_RE = re.compile(r"^[A-Za-z0-9_-]+$")
PERM_MCP_RE = re.compile(r"^MCP server: ([^;]+?)(?:; tools: (.+))?$")
PERM_COMMAND_RE = re.compile(r"^Command: `([^`]+)`$")
PERM_FETCH_RE = re.compile(r"^Web fetch: (\S+)$")
PERM_HOST_RE = re.compile(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$")
PERM_SHELL_META = set(";&|$`<>(){}\\\n")
PERM_PRINTING_COMMANDS = {
    "env", "printenv", "set", "export", "declare", "typeset", "echo", "printf", "cat", "less", "more", "head", "tail",
}
PERM_PASSWORD_CLIS = {"op", "bw", "lpass", "keeper", "dcli"}
# An interpreter may start a prefix only when its next word is a repository script path; these words and the
# inline-code flags are refused anywhere in a prefix.
PERM_INTERPRETERS = {
    "bash", "sh", "zsh", "dash", "ksh", "csh", "tcsh", "fish", "pwsh", "powershell",
    "python", "python2", "python3", "pypy", "pypy3", "ipython", "node", "nodejs", "deno", "bun", "ts-node", "tsx",
    "ruby", "irb", "perl", "php", "lua", "luajit", "tclsh", "wish", "Rscript", "osascript", "awk", "gawk",
}
PERM_INTERPRETER_RE = re.compile(r"^(?:python|pypy|ruby|perl|php|lua|node)[0-9.]*$")
PERM_REFUSED_WORDS = {"sudo", "eval", "exec", "xargs", "env"}
PERM_INLINE_CODE_FLAGS = {"-c", "-e", "--eval", "--command"}
PERM_SCRIPT_PATH_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_][A-Za-z0-9_.-]*)+$")


def perm_interpreter(word: str) -> bool:
    """True when a command word names a shell or language interpreter, whatever its directory or version suffix."""
    name = word.rsplit("/", 1)[-1]
    return name in PERM_INTERPRETERS or bool(PERM_INTERPRETER_RE.match(name))


def perm_script_path(word: str) -> bool:
    """True when a word is a relative path to a file inside the repository, such as scripts/client-issues.py."""
    return bool(PERM_SCRIPT_PATH_RE.match(word)) and ".." not in word.split("/")
CLAUDE_DENY = [
    "Bash(env)",
    "Bash(env:*)",
    "Bash(printenv)",
    "Bash(printenv:*)",
    "Bash(set)",
    "Bash(export)",
    "Bash(export -p)",
    "Bash(declare -p:*)",
    "Bash(declare -x:*)",
    "Bash(cat /proc/self/environ)",
    "Bash(echo $WORDPRESS:*)",
    "Bash(echo ${WORDPRESS:*)",
    "Bash(printf $WORDPRESS:*)",
    "Read(./.env)",
    "Read(./.env.*)",
]


def agent_permissions(text: str, findings: list[str], where: str) -> list[tuple[str, ...]]:
    """Parse one record's `## Agent Permissions` into (kind, ...) tuples, reporting each malformed entry."""
    items = bullets(text, findings, where)
    if not items:
        return []
    entries: list[tuple[str, ...]] = []
    for item in items:
        entry: tuple[str, ...] | None = None
        if (match := PERM_MCP_RE.match(item)):
            server = match.group(1).strip()
            tools = [tool.strip() for tool in match.group(2).split(",")] if match.group(2) else []
            if not PERM_NAME_RE.match(server) or not all(PERM_NAME_RE.match(tool) for tool in tools):
                findings.append(f"ERROR {where}: {item!r}: server and tool names are letters, digits, '_', and '-'")
            elif len(set(tools)) != len(tools):
                findings.append(f"ERROR {where}: {item!r}: a tool is named twice")
            else:
                entry = ("mcp", server, *tools)
        elif (match := PERM_COMMAND_RE.match(item)):
            prefix = match.group(1)
            words = prefix.split()
            if prefix != prefix.strip() or "  " in prefix or not words:
                findings.append(f"ERROR {where}: {item!r}: a command prefix is words separated by single spaces")
            elif PERM_SHELL_META & set(prefix):
                findings.append(f"ERROR {where}: {item!r}: a command prefix holds no shell metacharacter")
            elif words[0] in PERM_PRINTING_COMMANDS:
                findings.append(f"ERROR {where}: {item!r}: a command that can print the environment or a file is never granted")
            elif words[0] in PERM_PASSWORD_CLIS:
                findings.append(f"ERROR {where}: {item!r}: the agent has no command-line access to a password manager")
            elif (refused := next((w for w in words if w.rsplit("/", 1)[-1] in PERM_REFUSED_WORDS), None)):
                findings.append(
                    f"ERROR {where}: {item!r}: {refused!r} is never granted anywhere in a command prefix "
                    f"(refused: {', '.join(sorted(PERM_REFUSED_WORDS))})"
                )
            elif (flag := next((w for w in words if w in PERM_INLINE_CODE_FLAGS), None)):
                findings.append(
                    f"ERROR {where}: {item!r}: {flag!r} is an inline-code flag and is never granted anywhere in a "
                    f"command prefix (refused: {', '.join(sorted(PERM_INLINE_CODE_FLAGS))})"
                )
            elif perm_interpreter(words[0]) and (len(words) == 1 or not perm_script_path(words[1])):
                findings.append(
                    f"ERROR {where}: {item!r}: an interpreter is granted only with a repository script path as its "
                    f"next word, such as 'python3 scripts/client-issues.py'"
                    + ("" if len(words) == 1 else f"; {words[1]!r} is not one")
                )
            else:
                entry = ("command", prefix)
        elif (match := PERM_FETCH_RE.match(item)):
            if not PERM_HOST_RE.match(match.group(1)):
                findings.append(f"ERROR {where}: {item!r}: Web fetch names one exact lowercase host")
            else:
                entry = ("fetch", match.group(1))
        elif item == "Web search":
            entry = ("search",)
        else:
            findings.append(
                f"ERROR {where}: {item!r} is not an entry (MCP server: <server>[; tools: <tool>, ...], "
                "Command: `<prefix>`, Web fetch: <host>, or Web search)"
            )
        if entry is not None:
            if entry in entries:
                findings.append(f"ERROR {where}: duplicate entry {item!r}")
            entries.append(entry)
    return entries


def claude_permission(entry: tuple[str, ...]) -> list[str]:
    """Map one vendor-neutral entry to Claude settings allow entries."""
    kind = entry[0]
    if kind == "mcp":
        server, tools = entry[1], entry[2:]
        return [f"mcp__{server}__{tool}" for tool in tools] if tools else [f"mcp__{server}"]
    if kind == "command":
        return [f"Bash({entry[1]}:*)"]
    if kind == "fetch":
        return [f"WebFetch(domain:{entry[1]})"]
    return ["WebSearch"]


def registry_claude_permissions(external_body: str) -> tuple[list[str], set[str]]:
    """The allow entries the Active records require (sorted), and every entry any record maps to."""
    required: set[str] = set()
    named: set[str] = set()
    for heading, subs in (records(external_body, [], "") or {}).items():
        got = dict(subs)
        mapped = [
            value
            for entry in agent_permissions(got.get("Agent Permissions", "None"), [], "")
            for value in claude_permission(entry)
        ]
        if heading == PASSWORD_MANAGER_RECORD:
            mapped = []
        named.update(mapped)
        if got.get("Status", "").strip() == "Active":
            required.update(mapped)
    return sorted(required), named


def registry_owned(entry: str, named: set[str]) -> bool:
    return entry in named or entry.startswith(("mcp__", "WebFetch")) or entry == "WebSearch"


def build_claude_settings(existing: dict, external_body: str) -> dict:
    """Return the Claude settings with the registry's allow entries and the deny list, keeping everything else."""
    required, named = registry_claude_permissions(external_body)
    settings = dict(existing)
    permissions = dict(settings.get("permissions") or {})
    allow = [entry for entry in permissions.get("allow") or [] if isinstance(entry, str)]
    kept = [entry for entry in allow if not registry_owned(entry, named)]
    permissions["allow"] = kept + [entry for entry in required if entry not in kept]
    deny = [entry for entry in permissions.get("deny") or [] if isinstance(entry, str)]
    permissions["deny"] = deny + [entry for entry in CLAUDE_DENY if entry not in deny]
    settings["permissions"] = permissions
    return settings


def settings_vendor(root: Path) -> str | None:
    path = root / "AGENTS.md"
    if not path.is_file():
        return None
    match = re.search(r"^## Vendor\n+([^\n#]+)", path.read_text(encoding="utf-8"), re.M)
    return match.group(1).strip() if match else None


def agent_settings_findings(root: Path, external_body: str) -> list[str]:
    """Drift between the registry's Agent Permissions and the permission settings of the vendor AGENTS.md names."""
    vendor = settings_vendor(root)
    findings: list[str] = []
    if vendor in ("OpenAI", "Gemini"):
        required, _ = registry_claude_permissions(external_body)
        if required:
            findings.append(
                f"WARN  system/external-systems.md: permission settings are not built for {vendor} yet; "
                "the Active records' Agent Permissions are not applied"
            )
        return findings
    if vendor != "Claude":
        return findings
    where = CLAUDE_SETTINGS.as_posix()
    fix = "run python3 scripts/setup-scripts.py --env claude"
    path = root / CLAUDE_SETTINGS
    if not path.is_file():
        return [f"ERROR {where}: missing; {fix}"]
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        return [f"ERROR {where}: not valid JSON ({exc}); {fix}"]
    permissions = settings.get("permissions") if isinstance(settings, dict) else None
    if not isinstance(permissions, dict):
        return [f"ERROR {where}: no permissions object; {fix}"]
    allow = [entry for entry in permissions.get("allow") or [] if isinstance(entry, str)]
    deny = [entry for entry in permissions.get("deny") or [] if isinstance(entry, str)]
    required, named = registry_claude_permissions(external_body)
    for entry in required:
        if entry not in allow:
            findings.append(f"ERROR {where}: allow lacks {entry!r}, which an Active record in system/external-systems.md grants; {fix}")
    for entry in allow:
        if registry_owned(entry, named) and entry not in required:
            findings.append(
                f"ERROR {where}: allow holds {entry!r}, which no Active record in system/external-systems.md grants "
                f"(a Planned or Retired record's, or none); {fix}"
            )
    missing = [entry for entry in CLAUDE_DENY if entry not in deny]
    if missing:
        findings.append(f"ERROR {where}: deny lacks {', '.join(repr(entry) for entry in missing)}; {fix}")
    return findings


def booking_link_roles(external_body: str) -> tuple[bool, set[str]]:
    """Roles due for a User Setup step that fills Booking Links in a non-Retired system: (all roles?, role slugs)."""
    parsed = records(external_body, [], "") or {}
    all_roles, roles_due = False, set()
    for subs in parsed.values():
        got = dict(subs)
        if got.get("Status", "").strip() == "Retired":
            continue
        for row in parse_table(got.get("User Setup", "None"), USER_SETUP_COLUMNS, [], "") or []:
            if row[3] == "Booking Links":
                if row[1] == "All":
                    all_roles = True
                roles_due.update(part.strip() for part in row[1].split(","))
    return all_roles, roles_due


def check_booking_links(users_body: str, external_body: str, findings: list[str], where: str) -> None:
    """WARN for each None booking link of an Active user holding a role due for the booking-page step."""
    all_roles, roles_due = booking_link_roles(external_body)
    for heading, subs in (records(users_body, [], "") or {}).items():
        got = dict(subs)
        if got.get("Status", "").strip() != "Active":
            continue
        if not all_roles and not set(user_roles(got.get("Roles", ""))) & roles_due:
            continue
        links = booking_links(got.get("Booking Links", ""), [], "")
        missing = [length for length, value in links.items() if value == "None"]
        if missing:
            findings.append(f"WARN  {where} -> # {heading}: no {', '.join(missing)}-minute booking link yet; run setup-my-account")


def read_system_body(filename: str) -> str | None:
    path = SYSTEM_DIR / filename
    if not path.is_file():
        return None
    match = FRONT_MATTER_RE.match(path.read_text(encoding="utf-8"))
    return match.group(2) if match else None


PRODUCTS_DIR_NAME = "products"
LEGAL_DIR_NAME = "legal"
ORGANIZATION_FIELDS = [
    "Operating Entity Name",
    "Operating Entity Type",
    "Formation Jurisdiction",
    "Public Domain",
    "Legal Email",
    "Support Email",
    "Security Email",
    "Billing Email",
    "Support Time Zone",
]
ORGANIZATION_EMAIL_FIELDS = ["Legal Email", "Support Email", "Security Email", "Billing Email"]
DOMAIN_RE = re.compile(r"^(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}$")
PUBLICATIONS_FILE = "publications.md"
RELEASE_COLUMNS = ["Release", "Published", "Index URL", "Commit"]
PRODUCT_PAGE_COLUMNS = ["Product", "URL", "Published", "Commit"]
COMMIT_RE = re.compile(r"^[0-9a-f]{7,40}$")
LEGAL_REGISTRY_COLUMNS = ["Document", "Title", "Role", "Publish", "Sort Order", "Status"]
LEGAL_ROLES = {"Agreement", "Policy", "Guide"}
LEGAL_STATUSES = {"Draft", "Approved"}
PLACEHOLDER_RE = re.compile(r"\[([^\[\]\n]+)\](?!\()")
TRUST_URL_RE = re.compile(r"https://\[Public Domain\]/trust(?:/([A-Za-z0-9_-]+))?")
RELATIVE_MD_LINK_RE = re.compile(r"\]\((?!https?://|mailto:|#)([^)\s]+\.md)(?:#[^)]*)?\)")


def product_files(folder: Path) -> list[Path]:
    if not folder.is_dir():
        return []
    return sorted(path for path in folder.glob("*.md") if path.name not in {"README.md", "AGENTS.md"})


def product_name(path: Path) -> str | None:
    """The `#` heading of a product file, read without reporting anything."""
    match = FRONT_MATTER_RE.match(path.read_text(encoding="utf-8"))
    body = match.group(2) if match else path.read_text(encoding="utf-8")
    for line in body.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return None


def catalog_names() -> tuple[set[str], set[str]]:
    """Names of active products (system/products/) and retired products (archive/products/)."""
    active = {name for path in product_files(SYSTEM_DIR / PRODUCTS_DIR_NAME) if (name := product_name(path))}
    retired = {name for path in product_files(ARCHIVE_DIR / PRODUCTS_DIR_NAME) if (name := product_name(path))}
    return active, retired


def included_product_names() -> set[str]:
    """Names of products, active or retired, whose Standard Price is exactly 0.00 (included at no charge)."""
    names: set[str] = set()
    for folder in (SYSTEM_DIR / PRODUCTS_DIR_NAME, ARCHIVE_DIR / PRODUCTS_DIR_NAME):
        for path in product_files(folder):
            if re.search(r"^## Standard Price\n0\.00 [A-Z]{3} [^\n(]+$", path.read_text(encoding="utf-8"), re.MULTILINE):
                if name := product_name(path):
                    names.add(name)
    return names


def lint_included_and_discounts(got: dict[str, str], standard, findings: list[str], where: str) -> None:
    """The included-product rule on a 0.00 Standard Price, and the Default Discounts table."""
    included = bool(standard) and got["Standard Price"].startswith("0.00 ")
    if included:
        if standard.group("placeholder"):
            findings.append(f"ERROR {where} -> ## Standard Price: 0.00 marks an included product and cannot be a placeholder")
        for field in ("Price Options", "Price Floor", "Floor Approver", "Default Discounts"):
            if got[field] != "None":
                findings.append(f"ERROR {where} -> ## {field}: must be None on an included product (Standard Price 0.00)")
    if got["Default Discounts"] == "None":
        return
    if got["Standard Price"] == "None":
        findings.append(f"ERROR {where} -> ## Default Discounts: must be None when the Standard Price is None")
    conditions: set[str] = set()
    for condition, discount in parse_table(got["Default Discounts"], DISCOUNT_COLUMNS, findings, f"{where} -> ## Default Discounts") or []:
        if not DISCOUNT_CONDITION_RE.match(condition):
            findings.append(f"ERROR {where} -> ## Default Discounts: Condition {condition!r} must be 'Term of at least <N> months'")
        elif condition in conditions:
            findings.append(f"ERROR {where} -> ## Default Discounts: Condition {condition!r} is listed more than once")
        conditions.add(condition)
        if not DISCOUNT_PERCENT_RE.match(discount):
            findings.append(f"ERROR {where} -> ## Default Discounts: Discount {discount!r} must be a whole-number percentage from 1% to 99%")


def lint_flexibility(got: dict[str, str], standard, findings: list[str], where: str) -> bool:
    """The Convenience Exit Flexibility mark. Returns True when the product is marked Yes."""
    mark = got["Convenience Exit Flexibility"]
    if mark not in {"Yes", "No"}:
        findings.append(f"ERROR {where} -> ## Convenience Exit Flexibility: {mark!r} must be Yes or No")
        return False
    if mark == "No":
        return False
    if not standard or standard.group("placeholder") or got["Standard Price"].startswith("0.00 "):
        findings.append(f"ERROR {where} -> ## Standard Price: the convenience exit flexibility product needs a set Standard Price that is not a placeholder or 0.00")
    if got["Price Floor"] == "None":
        findings.append(f"ERROR {where} -> ## Price Floor: is required on the convenience exit flexibility product")
    if got["Default Discounts"] != "None":
        findings.append(f"ERROR {where} -> ## Default Discounts: must be None on the convenience exit flexibility product")
    return True


def lint_price_gate(got: dict[str, str], standard, roles: dict[str, str], findings: list[str], where: str) -> None:
    """Price Options, Price Floor, and Floor Approver: syntax, one currency and Frequency, nothing below the floor."""

    def parse(value: str, label: str):
        match = STANDARD_PRICE_RE.match(value)
        if not match or match.group("placeholder") or match.group("frequency") not in FREQUENCIES:
            findings.append(f"ERROR {where} -> {label}: {value!r} must be '<amount> <CODE> <Frequency>' with no placeholder")
            return None
        amount, currency = value.split(" ")[:2]
        if float(amount) == 0:
            findings.append(f"ERROR {where} -> {label}: {value!r} must not be 0.00; only an included product's Standard Price is 0.00")
        return float(amount), currency, match.group("frequency")

    prices: list[tuple[str, tuple]] = []
    if got["Price Options"] != "None":
        labels: set[str] = set()
        for label, price in parse_table(got["Price Options"], PRICE_OPTION_COLUMNS, findings, f"{where} -> ## Price Options") or []:
            if label in labels or not label or label == "None":
                findings.append(f"ERROR {where} -> ## Price Options: Label {label!r} must be present and unique")
            if "|" in label:
                findings.append(f"ERROR {where} -> ## Price Options: Label {label!r} must not hold a pipe")
            labels.add(label)
            parsed = parse(price, f"## Price Options: {label}")
            if parsed:
                prices.append((f"option {label!r} ({price})", parsed))
    floor = None if got["Price Floor"] == "None" else parse(got["Price Floor"], "## Price Floor")
    if standard and not standard.group("placeholder") and standard.group("frequency") in FREQUENCIES:
        amount, currency = got["Standard Price"].split(" ")[:2]
        prices.append((f"Standard Price ({got['Standard Price']})", (float(amount), currency, standard.group("frequency"))))
    terms = {(currency, frequency) for _, (_, currency, frequency) in prices}
    if floor:
        terms.add((floor[1], floor[2]))
    if len(terms) > 1:
        found = ", ".join(sorted(f"{currency} {frequency}" for currency, frequency in terms))
        findings.append(f"ERROR {where} -> ## Price Floor: the options, the floor, and the Standard Price must share one currency and Frequency, got {found}")
    elif floor:
        for what, (amount, _, _) in prices:
            if amount < floor[0]:
                findings.append(f"ERROR {where} -> ## Price Floor: {what} is below the floor {got['Price Floor']!r}")
    approver = got["Floor Approver"]
    if got["Price Floor"] != "None":
        if approver == "None":
            findings.append(f"ERROR {where} -> ## Floor Approver: is required when there is a Price Floor")
        elif roles.get(approver) != "Active":
            findings.append(f"ERROR {where} -> ## Floor Approver: {approver!r} is not an Active role in system/user-roles.md")
    elif approver != "None":
        findings.append(f"ERROR {where} -> ## Floor Approver: {approver!r} must be None when there is no Price Floor")


def lint_product_catalog(versions: dict[str, int], findings: list[str], headers: dict[str, dict[str, str]]) -> int:
    folder = SYSTEM_DIR / PRODUCTS_DIR_NAME
    files = product_files(folder)
    archived = product_files(ARCHIVE_DIR / PRODUCTS_DIR_NAME)
    readme = folder / "README.md"
    if folder.is_dir() and not readme.is_file():
        findings.append(f"ERROR {rel(readme)}: missing product inventory")
    elif readme.is_file():
        check_one_inventory(readme, {path.name for path in files}, findings)
    processes = process_map()
    roles = role_statuses()
    all_slugs = {path.stem for path in files} | {path.stem for path in archived}
    seen_names: dict[str, str] = {}
    flexibility: list[str] = []
    for path in archived:
        name = product_name(path)
        if name:
            seen_names[name.lower()] = rel(path)
    for path in files:
        if path.stem in {p.stem for p in archived}:
            findings.append(f"ERROR {rel(path)}: slug {path.stem!r} is already used by archive/products/{path.name}")
    for path in files:
        where = rel(path)
        header, body = header_and_body(path, "system/product", versions, findings, None)
        headers[where] = header
        secs = parse_sections(body, 1)
        if len(secs) != 1:
            findings.append(f"ERROR {where}: must hold exactly one # heading (the product Name)")
            continue
        name, content = secs[0]
        if header.get("title") != name:
            findings.append(f"ERROR {where}: header title must equal the # heading {name!r}")
        if name.lower() in seen_names:
            findings.append(f"ERROR {where}: Name {name!r} is already used by {seen_names[name.lower()]}")
        seen_names[name.lower()] = where
        got = fields_of(parse_sections(content, 2), PRODUCT_FIELDS, findings, f"{where} -> # {name}")
        if got is None:
            continue
        if got["Slug"] != path.stem or not SLUG_RE.match(got["Slug"]):
            findings.append(f"ERROR {where} -> ## Slug: must be lowercase kebab-case and equal the filename {path.stem!r}")
        for field in ("Description", "Specification"):
            if got[field] == "None":
                findings.append(f"ERROR {where} -> ## {field}: is required")
        if "|" in got["Specification"] or "\n" in got["Specification"]:
            findings.append(f"ERROR {where} -> ## Specification: must be one line without a pipe character")
        if got["Pricing Model"] not in PRICING_MODELS:
            findings.append(f"ERROR {where} -> ## Pricing Model: {got['Pricing Model']!r} is not a pricing model")
        if got["Contract Category"] not in CONTRACT_CATEGORIES:
            findings.append(f"ERROR {where} -> ## Contract Category: {got['Contract Category']!r} is not a contract category")
        price = got["Standard Price"]
        match = STANDARD_PRICE_RE.match(price)
        if price == "None":
            findings.append(f"WARN  {where} -> ## Standard Price: None on an active product")
        elif not match or match.group("frequency") not in FREQUENCIES:
            findings.append(f"ERROR {where} -> ## Standard Price: must be '<amount> <CODE> <Frequency>' with an optional ' (placeholder)', or None")
        elif match.group("placeholder"):
            findings.append(f"WARN  {where} -> ## Standard Price: is a placeholder on an active product")
        lint_price_gate(got, match, roles, findings, where)
        lint_included_and_discounts(got, match if match and match.group("frequency") in FREQUENCIES else None, findings, where)
        if lint_flexibility(got, match if match and match.group("frequency") in FREQUENCIES else None, findings, where):
            flexibility.append(where)
        if got["Deliverables"] != "None":
            for row in parse_table(got["Deliverables"], DELIVERABLE_COLUMNS, findings, f"{where} -> ## Deliverables") or []:
                item, frequency, quantity, _ = row
                if frequency not in FREQUENCIES:
                    findings.append(f"ERROR {where} -> ## Deliverables: {item!r} frequency {frequency!r} is not a frequency")
                if quantity != "—" and not WHOLE_RE.match(quantity):
                    findings.append(f"ERROR {where} -> ## Deliverables: {item!r} Quantity must be a whole number or —")
                bundled = re.fullmatch(r"`([^`]+)`", item)
                if bundled and bundled.group(1) not in all_slugs:
                    findings.append(f"ERROR {where} -> ## Deliverables: {item} is not the slug of a product")
        for field in ("Client Responsibilities", "Service Limits", "Exclusions"):
            bullets(got[field], findings, f"{where} -> ## {field}")
        for entry in bullets(got["Onboarding"], findings, f"{where} -> ## Onboarding") or []:
            process, _, task = entry.partition(": ")
            if process not in processes or (task and task not in processes[process]):
                findings.append(f"ERROR {where} -> ## Onboarding: {entry!r} is not a process or process task in process/")
    if len(flexibility) > 1:
        findings.append(f"ERROR {rel(folder)}: at most one product may have ## Convenience Exit Flexibility Yes, got {', '.join(flexibility)}")
    return len(files)


def legal_registry(findings: list[str] | None = None) -> dict[str, dict[str, str]]:
    """Rows of system/legal/README.md keyed by file name; reports table problems when findings is given."""
    readme = SYSTEM_DIR / LEGAL_DIR_NAME / "README.md"
    sink: list[str] = findings if findings is not None else []
    if not readme.is_file():
        return {}
    lines = [line for line in readme.read_text(encoding="utf-8").splitlines() if line.startswith("|")]
    rows = parse_table("\n".join(lines), LEGAL_REGISTRY_COLUMNS, sink, rel(readme)) if lines else None
    if rows is None:
        return {}
    out: dict[str, dict[str, str]] = {}
    for cells in rows:
        link = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", cells[0])
        if not link or link.group(1) != link.group(2):
            sink.append(f"ERROR {rel(readme)}: Document {cells[0]!r} must be a link [<file>.md](<file>.md)")
            continue
        name = link.group(2)
        if name in out:
            sink.append(f"ERROR {rel(readme)}: {name!r} is listed more than once")
        out[name] = dict(zip(LEGAL_REGISTRY_COLUMNS, cells))
    return out


def lint_legal(versions: dict[str, int], findings: list[str], headers: dict[str, dict[str, str]]) -> tuple[int, bool]:
    """Check system/legal/ and its registry. Returns the documents checked and whether any is Approved."""
    folder = SYSTEM_DIR / LEGAL_DIR_NAME
    if not folder.is_dir():
        return 0, False
    readme = folder / "README.md"
    if not readme.is_file():
        findings.append(f"ERROR {rel(readme)}: missing legal document registry")
        return 0, False
    files = sorted(path for path in folder.glob("*.md") if path.name not in {"README.md", "AGENTS.md", PUBLICATIONS_FILE})
    registry = legal_registry(findings)
    on_disk = {path.name for path in files}
    for name in sorted(on_disk - set(registry)):
        findings.append(f"ERROR {rel(readme)}: registry is missing a row for {name!r}")
    for name in sorted(set(registry) - on_disk):
        findings.append(f"ERROR {rel(readme)}: registry lists {name!r}, which is not on disk")
    orders: dict[str, str] = {}
    agreements = 0
    published = set()
    for name, row in registry.items():
        where = f"{rel(readme)} -> {name}"
        if row["Role"] not in LEGAL_ROLES:
            findings.append(f"ERROR {where}: Role {row['Role']!r} is not a legal document role")
        if row["Publish"] not in {"yes", "no"}:
            findings.append(f"ERROR {where}: Publish must be yes or no")
        if row["Status"] not in LEGAL_STATUSES:
            findings.append(f"ERROR {where}: Status {row['Status']!r} is not a legal document status")
        if row["Role"] == "Agreement":
            agreements += 1
        if row["Role"] == "Guide" and row["Publish"] == "yes":
            findings.append(f"ERROR {where}: a Guide is never published")
        if not WHOLE_RE.match(row["Sort Order"]):
            findings.append(f"ERROR {where}: Sort Order must be a whole number")
        elif row["Sort Order"] in orders:
            findings.append(f"ERROR {where}: Sort Order {row['Sort Order']} is already used by {orders[row['Sort Order']]}")
        else:
            orders[row["Sort Order"]] = name
        if row["Publish"] == "yes":
            published.add(name[:-3])
    if registry and agreements != 1:
        findings.append(f"ERROR {rel(readme)}: exactly one document must have Role Agreement, found {agreements}")
    any_approved = False
    for path in files:
        where = rel(path)
        header, body = header_and_body(path, "system/legal-document", versions, findings, None)
        headers[where] = header
        if not SLUG_RE.match(path.stem):
            findings.append(f"ERROR {where}: file name must be a lowercase kebab-case slug")
        row = registry.get(path.name)
        approved = bool(row and row["Status"] == "Approved")
        any_approved = any_approved or approved
        title = header.get("title", "")
        if row and row["Title"] != title:
            findings.append(f"ERROR {where}: header title {title!r} must equal the registry Title {row['Title']!r}")
        first = next((line for line in body.splitlines() if line.strip()), "")
        if not (first in {f"# {title}", f"# [Operating Entity Name] {title}"}):
            findings.append(f"ERROR {where}: first line must be '# {title}' or '# [Operating Entity Name] {title}'")
        for token in sorted(set(PLACEHOLDER_RE.findall(body))):
            if token not in ORGANIZATION_FIELDS:
                findings.append(f"ERROR {where}: [{token}] is not a placeholder; use a system/organization field name")
        level = "ERROR" if approved else "WARN "
        for slug in sorted({match.group(1) for match in TRUST_URL_RE.finditer(body) if match.group(1)}):
            if slug not in published:
                findings.append(f"{level} {where}: Trust Center reference /trust/{slug} is not a published document in the registry")
        for target in sorted(set(RELATIVE_MD_LINK_RE.findall(body))):
            if "/" in target or not (folder / target).is_file():
                findings.append(f"{level} {where}: link to {target!r} does not name a file in system/legal/")
        if has_secret(body):
            findings.append(f"ERROR {where}: holds a credential-like value")
        if CARD_RE.search(body):
            findings.append(f"ERROR {where}: holds a card or bank number")
    return len(files), any_approved


def recorded_releases() -> list[str]:
    """The Release numbers in system/legal/publications.md, in order; empty when there is none or no log."""
    path = SYSTEM_DIR / LEGAL_DIR_NAME / PUBLICATIONS_FILE
    if not path.is_file():
        return []
    match = FRONT_MATTER_RE.match(path.read_text(encoding="utf-8"))
    body = match.group(2) if match else ""
    content = dict(parse_sections(body, 1))
    text = content.get("Releases", "None").strip()
    if text == "None":
        return []
    return [row[0] for row in (parse_table(text, RELEASE_COLUMNS, [], rel(path)) or [])]


def lint_publications(versions: dict[str, int], domain: str | None, findings: list[str], headers: dict[str, dict[str, str]]) -> int:
    path = SYSTEM_DIR / LEGAL_DIR_NAME / PUBLICATIONS_FILE
    if not (SYSTEM_DIR / LEGAL_DIR_NAME).is_dir():
        return 0
    if not path.is_file():
        findings.append(f"ERROR {rel(path)}: missing Trust Center publications log")
        return 0
    where = rel(path)
    header, body = header_and_body(path, "system/legal-publications", versions, findings, None)
    headers[where] = header
    if has_secret(body):
        findings.append(f"ERROR {where}: holds a credential-like value")
    secs = parse_sections(body, 1)
    if [heading for heading, _ in secs] != ["Releases", "Product Pages"]:
        findings.append(f"ERROR {where}: # sections must be ['Releases', 'Product Pages'] in order")
        return 1
    content = dict(secs)
    last_date = ""
    for index, row in enumerate(parse_table(content["Releases"], RELEASE_COLUMNS, findings, f"{where} -> # Releases") or [], start=1):
        number, published, url, commit = row
        label = f"{where} -> # Releases: release {number}"
        if number != str(index):
            findings.append(f"ERROR {label}: releases must be numbered 1, 2, 3, ... in order (expected {index})")
        if not valid_date(published):
            findings.append(f"ERROR {label}: Published must be YYYY-MM-DD")
        elif published < last_date:
            findings.append(f"ERROR {label}: Published {published} is earlier than the release before it")
        else:
            last_date = published
        match = re.fullmatch(r"https://([^/\s]+)/trust/v(\d+)/", url)
        if not match or match.group(2) != number:
            findings.append(f"ERROR {label}: Index URL must be https://<Public Domain>/trust/v{number}/")
        elif domain and match.group(1) != domain:
            findings.append(f"ERROR {label}: Index URL host {match.group(1)!r} is not the Public Domain {domain!r}")
        if not COMMIT_RE.match(commit):
            findings.append(f"ERROR {label}: Commit must be a 7 to 40 character lowercase hex hash")
    products = {}
    for folder in (SYSTEM_DIR / PRODUCTS_DIR_NAME, ARCHIVE_DIR / PRODUCTS_DIR_NAME):
        for product in product_files(folder):
            name = product_name(product)
            if name:
                products[name] = product.stem
    seen_names: set[str] = set()
    seen_urls: set[str] = set()
    for row in parse_table(content["Product Pages"], PRODUCT_PAGE_COLUMNS, findings, f"{where} -> # Product Pages") or []:
        name, url, published, commit = row
        label = f"{where} -> # Product Pages: {name}"
        if name in seen_names or url in seen_urls:
            findings.append(f"ERROR {label}: a product has exactly one row, updated in place")
        seen_names.add(name)
        seen_urls.add(url)
        if name not in products:
            findings.append(f"ERROR {label}: is not a product in system/products/ or archive/products/")
        else:
            match = re.fullmatch(rf"https://([^/\s]+)/trust/products/{re.escape(products[name])}/", url)
            if not match:
                findings.append(f"ERROR {label}: URL must be https://<Public Domain>/trust/products/{products[name]}/")
            elif domain and match.group(1) != domain:
                findings.append(f"ERROR {label}: URL host {match.group(1)!r} is not the Public Domain {domain!r}")
        if not valid_date(published):
            findings.append(f"ERROR {label}: Published must be YYYY-MM-DD")
        if not COMMIT_RE.match(commit):
            findings.append(f"ERROR {label}: Commit must be a 7 to 40 character lowercase hex hash")
    return 1


def lint_organization(body: str, any_approved: bool, findings: list[str], where: str) -> None:
    secs = parse_sections(body, 1)
    if [heading for heading, _ in secs] != ["Operating Entity"]:
        findings.append(f"ERROR {where}: body must be exactly one '# Operating Entity' section")
        return
    got = fields_of(parse_sections(secs[0][1], 2), ORGANIZATION_FIELDS, findings, f"{where} -> # Operating Entity")
    if got is None:
        return
    for field, value in got.items():
        label = f"{where} -> ## {field}"
        if "\n" in value:
            findings.append(f"ERROR {label}: must be one line")
            continue
        if has_secret(value):
            findings.append(f"ERROR {label}: holds a credential-like value")
        if value == "None":
            if any_approved:
                findings.append(f"WARN  {label}: None while a legal document is Approved; publishing needs it")
            continue
        if field == "Public Domain" and not DOMAIN_RE.match(value):
            findings.append(f"ERROR {label}: must be a lowercase host such as example.com, with no scheme, path, or port")
        if field in ORGANIZATION_EMAIL_FIELDS and not EMAIL_RE.match(value):
            findings.append(f"ERROR {label}: must be an email address or None")
        if field == "Support Time Zone":
            try:
                zoneinfo.ZoneInfo(value)
            except (zoneinfo.ZoneInfoNotFoundError, ValueError):
                findings.append(f"ERROR {label}: {value!r} is not an IANA time zone name")


def validate_contracted_products(
    body: str, where: str, folder: Path, active: set[str], retired: set[str], findings: list[str], internal: bool = False
) -> None:
    """The contracted products of one folder. An Internal folder (client.md Account Type) has no signed form: every line is
    0.00 with Source Internal and Agreement None, and no default discount row."""
    secs = parse_sections(body, 1)
    if [heading for heading, _ in secs] != CONTRACTED_SECTIONS:
        findings.append(f"ERROR {where}: # sections must be {CONTRACTED_SECTIONS}, got {[h for h, _ in secs]}")
        return
    sec_map = dict(secs)
    for heading, value in secs:
        if not value.strip():
            findings.append(f"ERROR {where} -> # {heading}: section cannot be empty (use None if unknown)")
    if CARD_RE.search(body):
        findings.append(f"ERROR {where}: must not contain a card or bank number")
    releases = len(recorded_releases())
    pdf_dir = folder / "order-forms"
    stored = {path.name for path in pdf_dir.iterdir() if path.is_file()} if pdf_dir.is_dir() else set()
    cited: set[str] = set()
    included = included_product_names()

    def check_pdf(section: str, label: str, value: str) -> None:
        if internal:
            if value != INTERNAL_SOURCE:
                findings.append(f"ERROR {where} -> # {section}: {label} {value!r} must be {INTERNAL_SOURCE!r} in an Internal folder")
            return
        if value == INTERNAL_SOURCE:
            findings.append(f"ERROR {where} -> # {section}: {label} {INTERNAL_SOURCE!r} is allowed only in a folder whose Account Type is Internal")
            return
        if not ORDER_PDF_RE.match(value):
            findings.append(f"ERROR {where} -> # {section}: {label} {value!r} must be a file name <YYYY-MM-DD>-<name>.pdf")
            return
        cited.add(value)
        if value not in stored:
            findings.append(f"ERROR {where} -> # {section}: {label} {value!r} is not in order-forms/")

    for section, columns in (("Contracted Products", CONTRACTED_COLUMNS), ("Ended Products", ENDED_COLUMNS)):
        text = sec_map[section].strip()
        if text == "None":
            continue
        for row in parse_table(text, columns, findings, f"{where} -> # {section}") or []:
            values = dict(zip(columns, row))
            label = f"{where} -> # {section}: {values['Product']!r}"
            product = values["Product"]
            if product != "None" and product not in active and product not in retired:
                findings.append(f"ERROR {label} is not a product in system/products/ or archive/products/")
            spec = values["Specification"]
            if spec == "None" or not spec:
                findings.append(f"ERROR {label} Specification is required")
            quantity, ceiling = values["Quantity"], values["Ceiling"]
            if quantity != "None" and not NUMBER_RE.match(quantity):
                findings.append(f"ERROR {label} Quantity must be a number or None")
            if ceiling not in {"—", "None"}:
                if not NUMBER_RE.match(ceiling):
                    findings.append(f"ERROR {label} Ceiling must be a number, — or None")
                elif NUMBER_RE.match(quantity) and float(ceiling) < float(quantity):
                    findings.append(f"ERROR {label} Ceiling {ceiling} is below Quantity {quantity}")
            unit_price = values["Unit Price"]
            bills_from = values["Bills From"]
            if bills_from not in BILLS_FROM_WORDS and not valid_date(bills_from):
                findings.append(f"ERROR {label} Bills From {bills_from!r} must be Starts, On Confirmation, or YYYY-MM-DD")
            if internal:
                if spec.startswith(DISCOUNT_SPEC_PREFIX):
                    findings.append(f"ERROR {label} an Internal folder has no default discount row")
                if not PRICE_RE.match(unit_price) or float(unit_price.split(" ")[0]) != 0:
                    findings.append(f"ERROR {label} Unit Price {unit_price!r} must be '0.00 <CODE>' in an Internal folder")
                if values["Agreement"] != "None":
                    findings.append(f"ERROR {label} Agreement must be None in an Internal folder")
            elif spec.startswith(DISCOUNT_SPEC_PREFIX):
                if not DISCOUNT_CONDITION_RE.match(spec[len(DISCOUNT_SPEC_PREFIX):]):
                    findings.append(f"ERROR {label} default discount Specification {spec!r} must be 'Default discount: Term of at least <N> months'")
                if product == "None":
                    findings.append(f"ERROR {label} a default discount row must name its product")
                if unit_price != "None" and not NEGATIVE_PRICE_RE.match(unit_price):
                    findings.append(f"ERROR {label} default discount Unit Price must be '-<amount> <CODE>' or None")
            elif unit_price != "None" and not PRICE_RE.match(unit_price):
                if NEGATIVE_PRICE_RE.match(unit_price):
                    findings.append(f"ERROR {label} a negative Unit Price is allowed only on a default discount row")
                else:
                    findings.append(f"ERROR {label} Unit Price must be '<amount> <CODE>' or None")
            elif section == "Contracted Products" and PRICE_RE.match(unit_price) and float(unit_price.split(" ")[0]) == 0 and product not in included:
                findings.append(f"ERROR {label} Unit Price {unit_price!r} is allowed only on an included product (Standard Price 0.00)")
            if values["Frequency"] not in FREQUENCIES | {"None"}:
                findings.append(f"ERROR {label} Frequency {values['Frequency']!r} is not a frequency")
            if values["Renewal"] not in RENEWAL_TERMS | {"None"}:
                findings.append(f"ERROR {label} Renewal {values['Renewal']!r} is not a renewal term")
            for field in ("Starts", "Ends"):
                if values[field] != "None" and not valid_date(values[field]):
                    findings.append(f"ERROR {label} {field} must be YYYY-MM-DD or None")
            if values["Notice Days"] != "None" and not WHOLE_RE.match(values["Notice Days"]):
                findings.append(f"ERROR {label} Notice Days must be a whole number or None")
            check_pdf(section, "Source", values["Source"])
            agreement = values["Agreement"]
            if agreement != "None":
                match = AGREEMENT_RE.match(agreement)
                if not match:
                    findings.append(f"ERROR {label} Agreement {agreement!r} must be 'Release N', 'Release N Pinned', or None")
                elif int(match.group(1)) > releases:
                    findings.append(f"ERROR {label} Agreement {agreement!r} names a release not recorded in system/legal/publications.md")
            if section == "Ended Products":
                if not valid_date(values["Ended"]):
                    findings.append(f"ERROR {label} Ended must be YYYY-MM-DD")
                if values["Ended By"] != "Term End":
                    check_pdf(section, "Ended By", values["Ended By"])
    check_order_forms(folder, cited, findings)


def check_order_forms(folder: Path, cited: set[str], findings: list[str]) -> None:
    pdf_dir = folder / "order-forms"
    if not pdf_dir.is_dir():
        return
    for path in sorted(pdf_dir.iterdir()):
        if path.name.startswith("."):
            continue
        if not path.is_file() or not ORDER_PDF_RE.match(path.name):
            findings.append(f"ERROR {rel(path)}: order-forms/ holds only signed PDFs named <YYYY-MM-DD>-<name>.pdf")
        elif path.name not in cited:
            findings.append(f"ERROR {rel(path)}: no row of contracted-products.md cites this signed PDF")


def lint_backlog(body: str, findings: list[str], where: str, user_status: dict[str, str] | None = None) -> None:
    user_status = user_status or {}
    parsed = records(body, findings, where)
    if not parsed:
        return
    graph: dict[str, list[str]] = {}
    for heading, subs in parsed.items():
        if not re.fullmatch(r"APP-\d{4}", heading):
            findings.append(f"ERROR {where} -> # {heading}: backlog heading must look like APP-0001")
        got = fields_of(subs, BACKLOG_FIELDS, findings, f"{where} -> # {heading}")
        if got is None:
            continue
        if got["Title"] == "None":
            findings.append(f"ERROR {where} -> # {heading}: Title is required")
        request_where = f"{where} -> # {heading} -> ## Request"
        open_points = "None"
        if not got["Request"].startswith("### Statement"):
            findings.append(f"ERROR {request_where}: must open directly with '### Statement'")
        request = fields_of(parse_sections(got["Request"], 3), BACKLOG_REQUEST_FIELDS, findings, request_where)
        if request is not None:
            for name in BACKLOG_REQUIRED_REQUEST_FIELDS:
                if request[name] == "None":
                    findings.append(f"ERROR {request_where} -> ### {name}: required and cannot be None")
            bullets(request["Open Points"], findings, f"{request_where} -> ### Open Points")
            open_points = request["Open Points"]
        if got["Status"] in {"Ready", "In Progress"} and open_points != "None":
            findings.append(f"ERROR {request_where} -> ### Open Points: must be None once status is {got['Status']}")
        if got["Status"] not in BACKLOG_STATUSES:
            findings.append(f"ERROR {where} -> # {heading} -> ## Status: {got['Status']!r} is not a backlog status")
        if not valid_date(got["Opened"]):
            findings.append(f"ERROR {where} -> # {heading} -> ## Opened: must be YYYY-MM-DD")
        if got["Kind"] not in BACKLOG_KINDS:
            findings.append(f"ERROR {where} -> # {heading} -> ## Kind: {got['Kind']!r} is not a backlog kind")
        owner = got["Owner"]
        if not EMAIL_RE.match(owner):
            findings.append(f"ERROR {where} -> # {heading} -> ## Owner: must be an email address, never None")
        elif got["Status"] in {"Proposed", "Ready", "In Progress"} and user_status:
            if owner not in user_status:
                findings.append(f"ERROR {where} -> # {heading} -> ## Owner: {owner!r} is not a user in system/users.md")
            elif user_status[owner] != "Active":
                findings.append(f"WARN  {where} -> # {heading} -> ## Owner: {owner!r} is Retired; reassign the open item")
        if got["Status"] in {"Ready", "In Progress"}:
            for name in ("Refined Requirement", "Acceptance Criteria", "Plan"):
                if got[name] == "None":
                    findings.append(f"ERROR {where} -> # {heading} -> ## {name}: required once status is {got['Status']}")
        if got["Status"] in {"Done", "Cancelled"} and got["Resolution"] == "None":
            findings.append(f"ERROR {where} -> # {heading} -> ## Resolution: required once status is {got['Status']}")
        deps = bullets(got["Dependencies"], findings, f"{where} -> # {heading} -> ## Dependencies") or []
        graph[heading] = deps
        for dep in deps:
            if dep == heading:
                findings.append(f"ERROR {where} -> # {heading}: a backlog item cannot depend on itself")
            elif not re.fullmatch(r"APP-\d{4}", dep):
                findings.append(f"ERROR {where} -> # {heading} -> ## Dependencies: {dep!r} is not a backlog heading")
        # A Done or Cancelled item's plan is history; a path it names may since have been retired.
        for plan_path in re.findall(r"`([^`]+)`", got["Plan"]) if got["Status"] not in {"Done", "Cancelled"} else []:
            if "/" in plan_path or plan_path.endswith(".md"):
                if not (ROOT / plan_path).exists():
                    findings.append(f"ERROR {where} -> # {heading} -> ## Plan: missing path {plan_path!r}")
    for heading, deps in graph.items():
        for dep in deps:
            if dep not in graph and re.fullmatch(r"APP-\d{4}", dep):
                findings.append(f"ERROR {where} -> # {heading} -> ## Dependencies: unknown item {dep!r}")
    visiting: set[str] = set()
    visited: set[str] = set()

    def cyclic(item: str) -> bool:
        if item in visiting:
            return True
        if item in visited or item not in graph:
            return False
        visiting.add(item)
        if any(cyclic(dep) for dep in graph[item]):
            return True
        visiting.remove(item)
        visited.add(item)
        return False

    if any(cyclic(item) for item in list(graph)):
        findings.append(f"ERROR {where}: backlog dependencies contain a cycle")


def lint_journal(body: str, findings: list[str], where: str) -> None:
    secs = parse_sections(body, 1)
    if [heading for heading, _ in secs] != ["Open", "Closed"]:
        findings.append(f"ERROR {where}: # sections must be ['Open', 'Closed']")
        return
    processes, skills = reference_sets()
    seen: set[int] = set()
    for name, value in secs:
        columns = (
            ["#", "Asked", "Question", "Skill", "Process", "Task", "LLM"]
            if name == "Open"
            else ["#", "Asked", "Closed", "Question", "Skill", "Process", "Task", "LLM", "Change"]
        )
        rows = parse_table(value, columns, findings, f"{where} -> # {name}")
        if not rows:
            continue
        for row in rows:
            try:
                number = int(row[0])
                if number <= 0 or number in seen:
                    raise ValueError
                seen.add(number)
            except ValueError:
                findings.append(f"ERROR {where} -> # {name}: issue # {row[0]!r} is duplicate or not a positive integer")
            if not valid_date(row[1]):
                findings.append(f"ERROR {where} -> # {name}: Asked must be YYYY-MM-DD")
            if name == "Closed" and not valid_date(row[2]):
                findings.append(f"ERROR {where} -> # Closed: Closed must be YYYY-MM-DD")
            skill = row[3] if name == "Open" else row[4]
            process = row[4] if name == "Open" else row[5]
            if skill != EM_DASH and skill not in skills:
                findings.append(f"ERROR {where} -> # {name}: unknown skill {skill!r}")
            if process != EM_DASH and process not in processes:
                findings.append(f"ERROR {where} -> # {name}: unknown process {process!r}")
            if name == "Closed" and (not row[8] or row[8] == EM_DASH):
                findings.append(f"ERROR {where} -> # Closed: Change must name the absorbing change")


def lint_system(versions: dict[str, int], findings: list[str], headers: dict[str, dict[str, str]]) -> int:
    count = 0
    bodies: dict[str, str] = {}
    if not SYSTEM_DIR.is_dir():
        findings.append("ERROR system/: directory missing")
        return 0
    for filename, format_id in SYSTEM_FILES.items():
        path = SYSTEM_DIR / filename
        if not path.is_file():
            findings.append(f"ERROR {rel(path)}: required system record is missing")
            continue
        count += 1
        header, body = header_and_body(path, format_id, versions, findings, None)
        headers[rel(path)] = header
        bodies[filename] = body
    count += lint_product_catalog(versions, findings, headers)
    legal_count, any_approved = lint_legal(versions, findings, headers)
    count += legal_count
    if "organization.md" in bodies:
        lint_organization(bodies["organization.md"], any_approved, findings, "system/organization.md")
    domain = None
    if "organization.md" in bodies:
        found = re.search(r"^## Public Domain\n(.+)$", bodies["organization.md"], re.M)
        domain = found.group(1).strip() if found and found.group(1).strip() != "None" else None
    count += lint_publications(versions, domain, findings, headers)
    role_status = lint_roles(bodies.get("user-roles.md", "None"), findings, "system/user-roles.md")
    user_status = lint_users(bodies.get("users.md", "None"), role_status, findings, "system/users.md")
    lint_external(bodies.get("external-systems.md", "None"), set(user_status), findings, "system/external-systems.md", role_status)
    check_booking_links(bodies.get("users.md", "None"), bodies.get("external-systems.md", "None"), findings, "system/users.md")
    if "external-systems.md" in bodies:
        findings.extend(agent_settings_findings(ROOT, bodies["external-systems.md"]))
    lint_backlog(bodies.get("application-backlog.md", "None"), findings, "system/application-backlog.md", user_status)
    if "proactive-runs.md" in bodies:
        lint_proactive_runs(bodies["proactive-runs.md"], findings, "system/proactive-runs.md")
    if "source-backlog-reviews.md" in bodies:
        backlog_headings = {heading for heading, _ in parse_sections(bodies.get("application-backlog.md", "None"), 1)}
        lint_source_backlog_reviews(bodies["source-backlog-reviews.md"], backlog_headings, findings, "system/source-backlog-reviews.md")
    if "work-layer.md" in bodies:
        lint_work_layer(bodies["work-layer.md"], findings, "system/work-layer.md")
    if "management-checklist.md" in bodies:
        lint_checklist(bodies["management-checklist.md"], findings, "system/management-checklist.md")
    if "question-journal.md" in bodies:
        lint_journal(bodies["question-journal.md"], findings, "system/question-journal.md")
    if user_status:
        known = set(user_status)
        for path_text, header in headers.items():
            for key in ("created_by", "updated_by"):
                email = header.get(key, "")
                if email and email not in known:
                    findings.append(f"WARN  {path_text}: {key} {email!r} is not a record in system/users.md")
    return count


def validate_client_body(body: str, where: str, findings: list[str]) -> str:
    expected = ["General Information", "Business Overview", "Business Problem", "Solution", "Pause", "Exit", "Notes", "Client Handling Notes"]
    secs = parse_sections(body, 1)
    if [heading for heading, _ in secs] != expected:
        findings.append(f"ERROR {where}: # sections must be {expected}, got {[heading for heading, _ in secs]}")
    sec_map = dict(secs)
    for heading, value in secs:
        if not value.strip():
            findings.append(f"ERROR {where} -> # {heading}: section cannot be empty (use None if unknown)")
    general = parse_sections(sec_map.get("General Information", ""), 2)
    expected_general = ["Name", "Organization", "Website", "Time Zone", "Engagement Started", "Contact", "Owner Role", "Team", "Engagement Status", "Account Type"]
    if [heading for heading, _ in general] != expected_general:
        findings.append(f"ERROR {where} -> # General Information: ## sections must be {expected_general}")
    general_map = dict(general)
    account_type = general_map.get("Account Type", "").strip()
    if "Account Type" in general_map and account_type not in ACCOUNT_TYPES:
        findings.append(f"ERROR {where} -> ## Account Type: {account_type!r} is not an account type (Client or Internal)")
    started = general_map.get("Engagement Started", "").strip()
    if started and started != "None" and not valid_date(started):
        findings.append(f"ERROR {where} -> ## Engagement Started: must be YYYY-MM-DD or None")
    contact = general_map.get("Contact", "").strip()
    if contact and contact != "None":
        lines = [line.strip() for line in contact.splitlines() if line.strip()]
        if (
            len(lines) != 2
            or not lines[0].startswith("- Name: ")
            or not lines[1].startswith("- Email: ")
            or not EMAIL_RE.match(lines[1][len("- Email: "):].strip())
        ):
            findings.append(f"ERROR {where} -> ## Contact: must be '- Name: ...' and '- Email: <valid-email>' or None")
    if "Client Handling Notes" in sec_map:
        validate_handling_notes(sec_map["Client Handling Notes"], f"{where} -> # Client Handling Notes", findings)
    return general_map.get("Owner Role", "").strip()


HANDLING_NOTE_RE = re.compile(r"^(?P<role>[^,]+), (?P<date>\d{4}-\d{2}-\d{2}): \S")


def role_display_names() -> set[str]:
    """Display Names of every role in system/user-roles.md, Active or Retired."""
    body = read_system_body("user-roles.md")
    names: set[str] = set()
    for _, subs in ((records(body, [], "") or {}).items() if body is not None else []):
        name = dict(subs).get("Display Name", "").strip()
        if name and name != "None":
            names.add(name)
    return names


def validate_handling_notes(text: str, where: str, findings: list[str]) -> None:
    """# Client Handling Notes: None or bullets '- <Role Display Name>, YYYY-MM-DD: <note>', internal only."""
    notes = bullets(text, findings, where)
    if not notes:
        return
    roles = role_display_names()
    for note in notes:
        match = HANDLING_NOTE_RE.match(note)
        if not match:
            findings.append(f"ERROR {where}: each note must open '<Role Display Name>, YYYY-MM-DD: ', got {note[:60]!r}")
            continue
        if match.group("role") not in roles:
            findings.append(f"ERROR {where}: {match.group('role')!r} is not a role Display Name in system/user-roles.md")
        date = match.group("date")
        if not valid_date(date):
            findings.append(f"ERROR {where}: {date!r} is not a valid YYYY-MM-DD date")
        elif dt.date.fromisoformat(date) > today():
            findings.append(f"ERROR {where}: {date} is after today")
        if CONTACT_EMAIL_RE.search(note) or has_secret(note) or CARD_RE.search(note) or AMOUNT_RE.search(note):
            findings.append(f"ERROR {where}: a note must not hold an email address, credential, card or bank number, or amount")


ENGAGEMENT_STATUSES = {"Active", "Paused"}
ACCOUNT_TYPES = {"Client", "Internal"}
INTERNAL_SOURCE = "Internal"
BILLS_FROM_WORDS = {"Starts", "On Confirmation"}
BILLING_ROW_LABELS = ("Fee change:", "Billing starts", "Third-party cost approved:")
BILLING_STARTS_RE = re.compile(r"^Billing starts (?P<date>\d{4}-\d{2}-\d{2}): \S.*, order form (?P<pdf>\S+\.pdf)\.?$")
BILLING_POSITIONS = {"Billing Paused", "Billing Continues", "Per Order Form"}
EXIT_INITIATORS = {"Client", "Us"}
EXIT_REASONS = {"Budget", "Results", "Changed Needs", "Moved In-House", "Service Concerns", "Other (as stated)", "No Reason Given"}
PAUSE_FIELDS = ["Started", "Resumes", "Stops", "Continues", "Continuing Processes", "Billing", "Stated Reason", "Decision"]
EXIT_FIELDS = ["Initiated By", "Stated Reason", "Reason Detail", "Contract End", "Last Day of Service", "Decision"]
DECISION_REF_RE = re.compile(r"^decision #([1-9]\d*)$")
AMOUNT_RE = re.compile(r"(?:[$€£¥]\s?\d|\b\d[\d,]*(?:\.\d+)?\s?(?:USD|EUR|GBP|CAD|AUD|JPY)\b)")


def decision_numbers(body: str | None) -> set[int]:
    numbers: set[int] = set()
    for line in (body or "").splitlines():
        cells = split_table_row(line)
        if line.startswith("|") and cells and cells[0].isdigit():
            numbers.add(int(cells[0]))
    return numbers


def validate_engagement(body: str, where: str, decisions: set[int], findings: list[str]) -> None:
    """Engagement Status, # Pause, and # Exit in client.md."""
    sec_map = dict(parse_sections(body, 1))
    general = dict(parse_sections(sec_map.get("General Information", ""), 2))
    status = general.get("Engagement Status", "").strip()
    if "Engagement Status" in general and status not in ENGAGEMENT_STATUSES:
        findings.append(f"ERROR {where} -> ## Engagement Status: {status!r} is not an engagement status")
    processes = process_map()

    def decision_ok(section: str, value: str) -> None:
        match = DECISION_REF_RE.match(value)
        if not match:
            findings.append(f"ERROR {where} -> # {section} -> ## Decision: must be 'decision #<n>'")
        elif int(match.group(1)) not in decisions:
            findings.append(f"ERROR {where} -> # {section} -> ## Decision: decision #{match.group(1)} is not a row in decision-log.md")

    def date_ok(section: str, field: str, value: str, allow_none: bool = False) -> None:
        if not (allow_none and value == "None") and not valid_date(value):
            findings.append(f"ERROR {where} -> # {section} -> ## {field}: must be YYYY-MM-DD{' or None' if allow_none else ''}")

    pause = sec_map.get("Pause", "").strip()
    if status == "Paused" and pause == "None":
        findings.append(f"ERROR {where} -> # Pause: a Paused client must record its pause terms")
    if status == "Active" and pause not in {"", "None"}:
        findings.append(f"ERROR {where} -> # Pause: must be None while the client is Active")
    if pause not in {"", "None"}:
        got = fields_of(parse_sections(pause, 2), PAUSE_FIELDS, findings, f"{where} -> # Pause")
        if got:
            date_ok("Pause", "Started", got["Started"])
            date_ok("Pause", "Resumes", got["Resumes"])
            if valid_date(got["Started"]) and valid_date(got["Resumes"]) and got["Resumes"] <= got["Started"]:
                findings.append(f"ERROR {where} -> # Pause -> ## Resumes: must be after Started")
            if got["Billing"] not in BILLING_POSITIONS:
                findings.append(f"ERROR {where} -> # Pause -> ## Billing: {got['Billing']!r} is not a billing position")
            for name in bullets(got["Continuing Processes"], findings, f"{where} -> # Pause -> ## Continuing Processes") or []:
                if name not in processes:
                    findings.append(f"ERROR {where} -> # Pause -> ## Continuing Processes: {name!r} is not a process in process/")
            if got["Stops"] == "None" or got["Stated Reason"] == "None":
                findings.append(f"ERROR {where} -> # Pause: Stops and Stated Reason are required (Stated Reason may be 'No Reason Given')")
            decision_ok("Pause", got["Decision"])
        if CARD_RE.search(pause) or AMOUNT_RE.search(pause):
            findings.append(f"ERROR {where} -> # Pause: must not contain an amount, card, or bank number")
    exit_text = sec_map.get("Exit", "").strip()
    if exit_text not in {"", "None"}:
        got = fields_of(parse_sections(exit_text, 2), EXIT_FIELDS, findings, f"{where} -> # Exit")
        if got:
            if got["Initiated By"] not in EXIT_INITIATORS:
                findings.append(f"ERROR {where} -> # Exit -> ## Initiated By: {got['Initiated By']!r} is not Client or Us")
            if got["Stated Reason"] not in EXIT_REASONS:
                findings.append(f"ERROR {where} -> # Exit -> ## Stated Reason: {got['Stated Reason']!r} is not an exit reason")
            other = got["Stated Reason"] == "Other (as stated)"
            if other == (got["Reason Detail"] == "None"):
                findings.append(f"ERROR {where} -> # Exit -> ## Reason Detail: holds the client's words exactly when the reason is Other (as stated), otherwise None")
            date_ok("Exit", "Contract End", got["Contract End"], allow_none=True)
            date_ok("Exit", "Last Day of Service", got["Last Day of Service"])
            decision_ok("Exit", got["Decision"])
        if CARD_RE.search(exit_text) or AMOUNT_RE.search(exit_text):
            findings.append(f"ERROR {where} -> # Exit: must not contain an amount, card, or bank number")


def assigned_users(slug: str) -> dict[str, tuple[str, list[str]]]:
    """Users whose Assigned Clients name this client: email -> (Status, Roles). Reads only this slug."""
    body = read_system_body("users.md")
    found: dict[str, tuple[str, list[str]]] = {}
    for email, subs in (records(body, [], "") or {}).items() if body is not None else []:
        fields = dict(subs)
        clients = [line.strip()[2:].strip() for line in fields.get("Assigned Clients", "").splitlines() if line.strip().startswith("- ")]
        if slug in clients:
            found[email] = (fields.get("Status", "").strip(), user_roles(fields.get("Roles", "")))
    return found


def all_user_headings() -> set[str]:
    body = read_system_body("users.md")
    return set(records(body, [], "") or {}) if body is not None else set()


def team_rows(team: str, slug: str, where: str, findings: list[str]) -> dict[str, str]:
    """Validate client.md ## Team and return role -> user. Reads only this client's slug in users' Assigned Clients."""
    team_where = f"{where} -> ## Team"
    rows = parse_table(team, TEAM_COLUMNS, findings, team_where)
    if rows is None:
        return {}
    if rows and slug.startswith(PRACTICE_PREFIX):
        findings.append(f"ERROR {team_where}: a practice client's Team is always None")
        return {}
    statuses = role_statuses()
    assigned = assigned_users(slug)
    known = all_user_headings()
    team: dict[str, str] = {}
    for role, user in rows:
        if role in team:
            findings.append(f"ERROR {team_where}: role {role!r} has more than one row")
            continue
        team[role] = user
        if role not in statuses:
            findings.append(f"ERROR {team_where}: {role!r} is not a role in system/user-roles.md")
        elif statuses[role] != "Active":
            findings.append(f"ERROR {team_where}: {role!r} is not an Active role")
        if user not in known:
            findings.append(f"ERROR {team_where}: {user!r} is not a user heading in system/users.md")
            continue
        status, roles = assigned.get(user, ("", []))
        if user not in assigned:
            findings.append(f"ERROR {team_where}: {user!r} is not assigned to client {slug!r} in system/users.md")
        elif status != "Active":
            findings.append(f"ERROR {team_where}: {user!r} is not an Active user")
        elif role not in roles:
            findings.append(f"ERROR {team_where}: {user!r} does not hold the role {role!r}")
    return team


def account_owners(slug: str, owner_role: str) -> list[str]:
    """Active users assigned to this client who hold the Owner Role in any position. Reads only this slug."""
    return sorted(email for email, (status, roles) in assigned_users(slug).items() if status == "Active" and owner_role in roles)


OWNER_SKILLS = ("update-client-owner", "update-client-engagement")


def skill_front_roles(name: str) -> set[str]:
    """The role slugs in a skill's front matter `roles`, or an empty set when the skill or its roles are missing."""
    path = SKILLS_DIR / name / "SKILL.md"
    if not path.is_file():
        return set()
    value = front_fields(path.read_text(encoding="utf-8")).get("roles", "")
    return {slug.strip() for slug in value.split(",") if slug.strip()}


def allowed_owner_roles() -> list[str]:
    """Active roles in the front matter roles of every owner skill (formats/clients/client.md, ## Owner Role)."""
    statuses = role_statuses()
    allowed = set.intersection(*(skill_front_roles(name) for name in OWNER_SKILLS))
    return sorted(slug for slug in allowed if statuses.get(slug) == "Active")


def check_account_owner(slug: str, owner_role: str, where: str, findings: list[str], team: dict[str, str] | None = None) -> None:
    if not owner_role:
        return
    status = role_statuses().get(owner_role)
    if status is None:
        findings.append(f"ERROR {where} -> ## Owner Role: {owner_role!r} is not a role in system/user-roles.md")
        return
    if status != "Active":
        findings.append(f"ERROR {where} -> ## Owner Role: {owner_role!r} is not an Active role")
        return
    allowed = allowed_owner_roles()
    if owner_role not in allowed:
        findings.append(
            f"ERROR {where} -> ## Owner Role: {owner_role!r} cannot run {' and '.join(OWNER_SKILLS)}; "
            f"allowed owner roles: {', '.join(allowed) or 'None'}"
        )
        return
    if team and owner_role in team:
        return  # the Team row names the account owner; team_rows() validated it
    owners = account_owners(slug, owner_role)
    if len(owners) > 1:
        findings.append(
            f"ERROR {where} -> ## Owner Role: client {slug!r} has {len(owners)} account owners with role {owner_role!r}: "
            f"{', '.join(owners)}; name one in ## Team"
        )
    elif not owners and not slug.startswith(PRACTICE_PREFIX):  # a practice client is never assigned, so it has no owner
        findings.append(f"WARN  {where} -> ## Owner Role: client {slug!r} has no Active user holding role {owner_role!r} assigned, so no account owner")


def validate_process_runs(body: str, findings: list[str], where: str, user_emails: set[str] | None) -> None:
    """Validate the two process-runs tables."""
    expected = ["In Flight", "Completed"]
    secs = parse_sections(body, 1)
    if [heading for heading, _ in secs] != expected:
        findings.append(f"ERROR {where}: # sections must be {expected}")
        return
    processes = process_map()
    all_ids: set[int] = set()
    columns = {"In Flight": IN_FLIGHT_COLUMNS, "Completed": COMPLETED_COLUMNS}
    for name, value in secs:
        table_where = f"{where} -> # {name}"
        rows = parse_table(value, columns[name], findings, table_where)
        if not rows:
            continue
        for row in rows:
            try:
                number = int(row[0])
                if number <= 0 or number in all_ids:
                    raise ValueError
            except ValueError:
                findings.append(f"ERROR {table_where}: # {row[0]!r} is duplicate across the file or not a positive integer")
                continue
            all_ids.add(number)
            if not valid_date(row[1]):
                findings.append(f"ERROR {table_where}: Opened must be YYYY-MM-DD")
            if name == "In Flight":
                _, _, process, task_name, responsible, updated, _ = row
                if not valid_date(updated):
                    findings.append(f"ERROR {table_where}: Updated must be YYYY-MM-DD")
                if process not in processes:
                    findings.append(f"ERROR {table_where}: row {number} names unknown process {process!r}")
                    continue
                if task_name not in processes[process]:
                    findings.append(f"ERROR {table_where}: row {number} names unknown task {task_name!r} of {process!r}")
                    continue
                task = processes[process][task_name]
                if task.type not in PERSON_TYPES:
                    if responsible != AGENT_RESPONSIBLE:
                        findings.append(
                            f"ERROR {table_where}: row {number} Responsible must be {AGENT_RESPONSIBLE} for {task_name!r}, "
                            f"a {task.type} task no person works on"
                        )
                elif responsible == AGENT_RESPONSIBLE:
                    findings.append(f"ERROR {table_where}: row {number} is {AGENT_RESPONSIBLE} but {task_name!r} is a person task ({task.type})")
                elif EMAIL_RE.match(responsible):
                    if user_emails is not None and responsible not in user_emails:
                        findings.append(f"ERROR {table_where}: row {number} Responsible {responsible!r} is not in system/users.md")
                elif not task.roles or responsible != task.roles[0]:
                    findings.append(
                        f"ERROR {table_where}: row {number} Responsible {responsible!r} is not the first Owner Role of {task_name!r}"
                    )
            else:
                if not valid_date(row[2]):
                    findings.append(f"ERROR {table_where}: Completed must be YYYY-MM-DD")
                if row[3] not in processes:
                    findings.append(f"ERROR {table_where}: row {number} names unknown process {row[3]!r}")


def validate_decision_log(body: str, findings: list[str], where: str, folder: Path | None = None) -> list[tuple[str, str]]:
    secs = parse_sections(body, 1)
    if [heading for heading, _ in secs] != ["Decisions"]:
        findings.append(f"ERROR {where}: # sections must be ['Decisions']")
        return []
    rows = parse_table(
        secs[0][1], ["#", "Date", "Area", "Decision", "Source"], findings, f"{where} -> # Decisions"
    )
    sources: list[tuple[str, str]] = []
    for position, row in enumerate(rows or [], start=1):
        if not re.fullmatch(r"[1-9]\d*", row[0]) or int(row[0]) != position:
            findings.append(
                f"ERROR {where}: decision # {row[0]!r} must be {position}; rows are numbered 1 through the row count with no gap or repeat"
            )
        if not valid_date(row[1]):
            findings.append(f"ERROR {where}: Date must be YYYY-MM-DD")
        if row[2] not in ISSUE_AREAS:
            findings.append(f"ERROR {where}: Area {row[2]!r} is not a known area")
        if not row[3]:
            findings.append(f"ERROR {where}: Decision cannot be empty")
        check_billing_row(row[0], row[2], row[3], folder, findings, where)
        sources.append((row[0], row[4]))
    return sources


def check_billing_row(number: str, area: str, decision: str, folder: Path | None, findings: list[str], where: str) -> None:
    """A Fee change, Billing starts, or Third-party cost approved row: Area Contracted Products, no amount, and for
    Billing starts a real date and a signed PDF in order-forms/."""
    if not decision.startswith(BILLING_ROW_LABELS):
        return
    label = f"{where}: decision #{number}"
    if area != "Contracted Products":
        findings.append(f"ERROR {label} is a billing row and must have Area 'Contracted Products'")
    if AMOUNT_RE.search(decision) or CARD_RE.search(decision):
        findings.append(f"ERROR {label} is a billing row and must not hold an amount, card, or bank number")
    if decision.startswith("Billing starts"):
        match = BILLING_STARTS_RE.match(decision)
        if not match or not valid_date(match.group("date")):
            findings.append(f"ERROR {label} must read 'Billing starts <YYYY-MM-DD>: <line>, order form <file>.pdf'")
        elif folder is not None and not (folder / "order-forms" / match.group("pdf")).is_file():
            findings.append(f"ERROR {label} names order form {match.group('pdf')!r}, which is not in order-forms/")


def check_decision_sources(sources: list[tuple[str, str]], findings: list[str], where: str) -> None:
    """Each Source is `operator` or `issue #<n>`, and no issue is cited twice. GitHub is not read."""
    cited: dict[int, str] = {}
    for decision_number, source in sources:
        if source == "operator":
            continue
        match = ISSUE_SOURCE_RE.fullmatch(source)
        if not match:
            findings.append(f"ERROR {where}: decision #{decision_number} source {source!r} must be operator or issue #<n>")
            continue
        issue = int(match.group(1))
        if issue in cited:
            findings.append(f"ERROR {where}: issue #{issue} is cited by decisions #{cited[issue]} and #{decision_number}; cite an issue at most once")
        else:
            cited[issue] = decision_number


def lint_client_folder(
    folder: Path, slug: str, versions: dict[str, int], findings: list[str], headers: dict[str, dict[str, str]]
) -> int:
    count = 0
    required = {
        "client.md": "clients/client",
        "process-runs.md": "clients/process-runs",
        "decision-log.md": "clients/decision-log",
    }
    users_body = read_system_body("users.md")
    user_emails = set(records(users_body, [], "") or {}) if users_body is not None else None
    bodies: dict[str, str] = {}
    for filename, format_id in required.items():
        path = folder / filename
        if not path.is_file():
            findings.append(f"ERROR {rel(path)}: required client document is missing")
            continue
        count += 1
        header, body = header_and_body(path, format_id, versions, findings, slug)
        headers[rel(path)] = header
        bodies[filename] = body
    if "client.md" in bodies:
        owner_role = validate_client_body(bodies["client.md"], rel(folder / "client.md"), findings)
        general = dict(parse_sections(dict(parse_sections(bodies["client.md"], 1)).get("General Information", ""), 2))
        team = team_rows(general["Team"], slug, rel(folder / "client.md"), findings) if "Team" in general else {}
        check_account_owner(slug, owner_role, rel(folder / "client.md"), findings, team)
        validate_engagement(bodies["client.md"], rel(folder / "client.md"), decision_numbers(bodies.get("decision-log.md")), findings)
    if "process-runs.md" in bodies:
        validate_process_runs(bodies["process-runs.md"], findings, rel(folder / "process-runs.md"), user_emails)
    if "decision-log.md" in bodies:
        sources = validate_decision_log(bodies["decision-log.md"], findings, rel(folder / "decision-log.md"), folder)
        check_decision_sources(sources, findings, rel(folder / "decision-log.md"))
    contracted_path = folder / "contracted-products.md"
    if contracted_path.is_file():
        count += 1
        header, body = header_and_body(contracted_path, "clients/contracted-products", versions, findings, slug)
        headers[rel(contracted_path)] = header
        active, retired = catalog_names()
        internal = account_type(bodies.get("client.md", "")) == "Internal"
        validate_contracted_products(body, rel(contracted_path), folder, active, retired, findings, internal)
    else:
        check_order_forms(folder, set(), findings)
    for stray in sorted(folder.glob("*.md")):
        if stray.name not in required and stray.name != "contracted-products.md":
            findings.append(f"ERROR {rel(stray)}: file name does not mirror a registered client format")
    if not slug.startswith(PRACTICE_PREFIX):
        for path in sorted(folder.rglob("*.md")):
            for practice in practice_slugs():
                if re.search(rf"(?<![\w-]){re.escape(practice)}(?![\w-])", path.read_text(encoding="utf-8")):
                    findings.append(f"ERROR {rel(path)}: a real client must not reference practice client {practice!r}")
    readme = CLIENTS_DIR / "README.md"
    if readme.is_file() and slug not in readme.read_text(encoding="utf-8"):
        findings.append(f"ERROR clients/README.md: inventory is missing client {slug!r}")
    return count


def account_type(client_body: str) -> str:
    """The Account Type in a client.md body, or '' when it is missing. Reports nothing."""
    general = dict(parse_sections(dict(parse_sections(client_body, 1)).get("General Information", ""), 2))
    return general.get("Account Type", "").strip()


def practice_slugs() -> list[str]:
    if not CLIENTS_DIR.is_dir():
        return []
    return sorted(path.name for path in CLIENTS_DIR.iterdir() if path.is_dir() and path.name.startswith(PRACTICE_PREFIX))


def check_staged_practice(findings: list[str]) -> None:
    """Practice clients are committed only by setup-application or improve-process; otherwise reset them."""
    lines = git_lines("diff", "--cached", "--name-only", "HEAD")
    if lines is None:
        return
    touched = sorted({line.split("/")[1] for line in lines if line.startswith(f"clients/{PRACTICE_PREFIX}")})
    for slug in touched:
        findings.append(
            f"WARN  clients/{slug}/: staged practice-client changes; commit them only from setup-application or "
            "improve-process, otherwise run scripts/reset-practice-clients.py"
        )


def check_staged_order_forms(findings: list[str]) -> None:
    """A stored signed order form PDF is never modified, renamed, or deleted."""
    lines = git_lines("diff", "--cached", "--name-status", "-M", "HEAD")
    if lines is None:
        findings.append("WARN  --staged: could not read git index for order-forms/")
        return
    for line in lines:
        parts = line.split("\t")
        status, paths = parts[0], parts[1:]
        old = paths[0] if paths else ""
        segments = old.split("/")
        if len(segments) == 4 and segments[0] == "clients" and segments[2] == "order-forms" and status[:1] in {"M", "D", "R"}:
            verb = {"M": "modified", "D": "deleted", "R": "renamed"}[status[:1]]
            findings.append(f"ERROR {old}: a stored signed order form is never {verb}")


def check_staged(headers: dict[str, dict[str, str]], findings: list[str]) -> None:
    try:
        staged = subprocess.run(
            ["git", "diff", "--cached", "--name-only", "--diff-filter=M"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
    except Exception as exc:
        findings.append(f"WARN  --staged: could not read git index ({exc})")
        return
    for path_text in staged:
        if path_text not in headers:
            continue
        try:
            old_text = subprocess.run(
                ["git", "show", f"HEAD:{path_text}"], cwd=ROOT, capture_output=True, text=True, check=True
            ).stdout
        except subprocess.CalledProcessError:
            continue
        old_match = FRONT_MATTER_RE.match(old_text)
        if not old_match:
            continue
        old_header: dict[str, str] = {}
        for line in old_match.group(1).splitlines():
            if ":" in line:
                key, _, value = line.partition(":")
                old_header[key.strip()] = value.strip()
        new_header = headers[path_text]
        if old_header.get("updated") == new_header.get("updated") and old_header.get("updated_by") == new_header.get(
            "updated_by"
        ):
            findings.append(f"ERROR {path_text}: modified in git index but updated/updated_by did not change")


def parse_args(argv: list[str]) -> tuple[Path, list[str], set[str]]:
    root = Path(__file__).resolve().parent.parent
    args: list[str] = []
    flags: set[str] = set()
    index = 0
    while index < len(argv):
        arg = argv[index]
        if arg == "--root" and index + 1 < len(argv):
            root = Path(argv[index + 1]).resolve()
            index += 2
            continue
        if arg == "--today":
            flags.add(f"--today={argv[index + 1] if index + 1 < len(argv) else ''}")
            index += 2
            continue
        if arg.startswith("--"):
            flags.add(arg)
        else:
            args.append(arg)
        index += 1
    return root, args, flags


WIDENING_PREFIXES = (
    "formats/clients/",
    "formats/system/",
    "formats/external/",
    "process/",
    "clients/README.md",
    "system/users.md",
    "system/user-roles.md",
    "system/products/",
    "archive/products/",
    "system/external-systems.md",
    "system/legal/publications.md",
    "scripts/check.py",
)


def git_lines(*args: str) -> list[str] | None:
    try:
        completed = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)
    except OSError:
        return None
    if completed.returncode != 0:
        return None
    return [line for line in completed.stdout.splitlines() if line]


def changed_clients(all_clients: list[str]) -> tuple[set[str] | None, str]:
    """Return the client slugs changed since the remote main branch, or None for every client, with a reason."""
    base = None
    for ref in ("origin/main", "origin/master"):
        found = git_lines("merge-base", "HEAD", ref)
        if found:
            base = found[0]
            break
    if base is None:
        return None, "no remote main branch to compare with"
    changed = git_lines("diff", "--name-only", base)
    untracked = git_lines("ls-files", "--others", "--exclude-standard")
    if changed is None or untracked is None:
        return None, "git could not list the changes"
    files = changed + untracked
    for name in files:
        if name.startswith(WIDENING_PREFIXES):
            return None, f"{name} changed and every client lints against it"
    slugs = {parts[1] for name in files if (parts := name.split("/")) and parts[0] == "clients" and len(parts) > 2}
    return slugs & set(all_clients), "changed since the remote main branch"


def print_tasks() -> int:
    """The task view (formats/system/process.md): one pipe-separated line per task. Runs no check."""
    if not PROCESS_DIR.is_dir():
        print("ERROR process/: directory missing")
        return 1
    entries = skill_entries()
    for path, name, body in process_sections():
        for task in process_tasks(body):
            if task.type == "Code":
                runs = task.code or "None"
            elif task.skill:
                runs = f"{task.skill} {task.mode}".strip()
            else:
                runs = "None"
            found = [entry_label(entry) for skill, entry in entries if skill == task.skill and entry_matches_task(entry, task)]
            print(" | ".join([rel(path), name, task.name, task.type, ", ".join(task.roles), runs, "; ".join(found) or EM_DASH]))
    return 0


def main(argv: list[str]) -> int:
    root, args, flags = parse_args(argv)
    configure(root)
    if "--tasks" in flags:
        return print_tasks()
    global TODAY_OVERRIDE
    try:
        for flag in flags:
            if flag.startswith("--today="):
                value = flag.partition("=")[2]
                if not DATE_RE.match(value):
                    raise ValueError(f"--today must be YYYY-MM-DD, got {value!r}")
                TODAY_OVERRIDE = dt.date.fromisoformat(value)
        today()
    except ValueError as exc:
        print(f"ERROR {exc}")
        return 1
    findings: list[str] = []
    headers: dict[str, dict[str, str]] = {}
    versions = load_formats(findings)
    checked = len(versions)

    all_clients = sorted(path.name for path in CLIENTS_DIR.iterdir() if path.is_dir()) if CLIENTS_DIR.is_dir() else []
    if args:
        for slug in args:
            if not (CLIENTS_DIR / slug).is_dir():
                print(f"ERROR clients/{slug}: no such client folder")
                return 1
        for slug in args:
            checked += lint_client_folder(CLIENTS_DIR / slug, slug, versions, findings, headers)
    else:
        checked += check_global_context(versions, findings)
        checked += check_processes(findings)
        checked += check_inventories(findings)
        checked += check_skills(findings)
        check_reserved(findings)
        check_stale_references(versions, findings)
        checked += lint_system(versions, findings, headers)
        if "--all" in flags:
            selected = all_clients
        elif "--framework" in flags:
            selected = []
        else:
            changed, reason = changed_clients(all_clients)
            selected = all_clients if changed is None else sorted(changed)
            print(f"scope: framework and {len(selected)} of {len(all_clients)} client folder(s) ({reason}); --all checks everything")
        for slug in selected:
            checked += lint_client_folder(CLIENTS_DIR / slug, slug, versions, findings, headers)

    if "--staged" in flags:
        check_staged(headers, findings)
        check_staged_order_forms(findings)
        check_staged_practice(findings)

    for finding in sorted(findings, key=lambda item: (not item.startswith("ERROR"), item)):
        print(finding)
    errors = sum(1 for finding in findings if finding.startswith("ERROR"))
    warnings = len(findings) - errors
    print(f"{checked} document(s) checked: {errors} error(s), {warnings} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
