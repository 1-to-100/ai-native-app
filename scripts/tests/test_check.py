#!/usr/bin/env python3
"""Regression tests for scripts/check.py against temporary repository copies."""
from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "scripts" / "check.py"


def load_check():
    import importlib.util
    import sys
    sys.path.insert(0, str(CHECK.parent))
    spec = importlib.util.spec_from_file_location("check", CHECK)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded
OPERATOR = "operator@example.com"


def run_check(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["python3", str(CHECK), "--root", str(repo), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def today() -> dt.date:
    """The tests' single clock: AINATIVE_TODAY when set, else the real date. No test reads the date any other way."""
    value = os.environ.get("AINATIVE_TODAY", "")
    return dt.date.fromisoformat(value) if value else dt.date.today()


def copy_repo(destination: Path) -> None:
    shutil.copytree(
        ROOT,
        destination,
        ignore=shutil.ignore_patterns(".git", "tmp", ".claude", "__pycache__", "*.pyc", ".DS_Store", "tests", "upgrades"),
        dirs_exist_ok=False,
    )
    # The agent permission settings are committed and checked, so the copy carries them (not the skill links).
    settings = ROOT / ".claude" / "settings.json"
    if settings.is_file():
        write(destination / ".claude" / "settings.json", settings.read_text(encoding="utf-8"))


def fmt_version(format_id: str) -> int:
    """The current version of a format contract, read from its title line."""
    first = (ROOT / "formats" / f"{format_id}.md").read_text(encoding="utf-8").splitlines()[0]
    return int(re.search(r"\(version (\d+)\)", first).group(1))


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def system_header(title: str, format_id: str, version: int = 1) -> str:
    return (
        "---\n"
        f"title: {title}\n"
        f"format: {format_id}\n"
        f"format_version: {version}\n"
        "created: 2026-10-22\n"
        f"created_by: {OPERATOR}\n"
        "updated: 2026-10-22\n"
        f"updated_by: {OPERATOR}\n"
        "---\n\n"
    )


def client_header(title: str, format_id: str, version: int) -> str:
    return (
        "---\n"
        f"title: {title}\n"
        f"format: {format_id}\n"
        f"format_version: {version}\n"
        "client: acme\n"
        "created: 2026-10-22\n"
        f"created_by: {OPERATOR}\n"
        "updated: 2026-10-22\n"
        f"updated_by: {OPERATOR}\n"
        "---\n\n"
    )


CLIENT_BODY = """# General Information
## Name
Acme
## Organization
None
## Website
None
## Time Zone
America/New_York
## Engagement Started
2026-10-22
## Contact
- Name: Ada
- Email: ada@example.com
## Owner Role
operator
## Team
None
## Engagement Status
Active
## Account Type
Client

# Business Overview
None

# Business Problem
None

# Solution
None

# Pause
None

# Exit
None

# Notes
None

# Client Handling Notes
None
"""


PRODUCT_BODY = """# Managed Onboarding

## Slug
managed-onboarding

## Description
Guided onboarding for new customers.

## Specification
Vendor provides guided onboarding. Weekly check-ins included.

## Pricing Model
Per Unit

## Contract Category
Subscription Services

## Pricing Unit
per month

## Standard Price
1500.00 USD Monthly

## Price Options
None

## Price Floor
None

## Floor Approver
None

## Default Discounts
None

## Convenience Exit Flexibility
No

## Deliverables
| Item | Frequency | Quantity | Definition |
| --- | --- | --- | --- |
| Check-in | Weekly | 1 | A 30-minute call. |

## Client Responsibilities
None

## Service Limits
- Up to 20 users.

## Exclusions
- Data migration.

## Onboarding
- Lead Qualification: Task 1: Qualify

## Internal Notes
None
"""

FIRST_PDF = "2026-10-01-first-order.pdf"
CHANGE_PDF = "2026-11-01-change-order.pdf"
CONTRACTED_BODY = """# Contracted Products
| Product | Specification | Quantity | Ceiling | Unit | Unit Price | Frequency | Starts | Bills From | Ends | Renewal | Notice Days | Source | Agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Managed Onboarding | Guided onboarding, weekly check-ins. | 2 | 4 | per month | 1500.00 USD | Monthly | 2026-11-01 | Starts | 2027-10-31 | Auto-Renew | 30 | 2026-11-01-change-order.pdf | None |

# Ended Products
| Product | Specification | Quantity | Ceiling | Unit | Unit Price | Frequency | Starts | Bills From | Ends | Renewal | Notice Days | Source | Agreement | Ended | Ended By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Managed Onboarding | Guided onboarding, weekly check-ins. | 1 | — | per month | 1500.00 USD | Monthly | 2026-10-01 | Starts | 2027-09-30 | Auto-Renew | 30 | 2026-10-01-first-order.pdf | None | 2026-11-01 | 2026-11-01-change-order.pdf |

# Notes
None
"""


BACKLOG_REQUEST = """### Statement
Keep this for later.
### Problem and Trigger
Something is missing.
### Desired Outcome
It works and can be checked.
### In Scope
The example change.
### Out of Scope
None
### Mechanisms and Records Affected
One skill.
### Constraints
None
### Why Held
None
### Open Points
None
"""


def backlog_row(heading: str, status: str, request: str = BACKLOG_REQUEST, dependencies: str = "None") -> str:
    later = "None" if status == "Proposed" else "Something concrete."
    return (
        f"# {heading}\n## Title\nExample\n## Kind\nFeature\n## Owner\n{OPERATOR}\n## Status\n{status}\n## Opened\n2026-10-22\n"
        f"## Request\n{request}## Refined Requirement\n{later}\n## Acceptance Criteria\n{later}\n"
        f"## Plan\n{later}\n## Dependencies\n{dependencies}\n## Resolution\nNone\n"
    )


def backlog_file(*rows: str) -> str:
    return system_header("Application Backlog", "system/application-backlog", fmt_version("system/application-backlog")) + "\n".join(rows)


def task(
    number: int, name: str, owner: str, kind: str = "Agent Interactive", skills: str = "`setup-client`", code: str | None = None,
) -> str:
    text = (
        f"### Task {number}: {name}\n#### Type\n{kind}\n"
        f"#### Owner Role\n{owner}\n#### Description\nDo the work.\n#### Graduation Criteria\ncheck.py passes.\n"
        f"#### Branching and Terminal Paths\nDone: the run completes.\n#### Skill\n{skills}\n"
    )
    return text + (f"#### Code\n{code}\n" if code is not None else "")


def process(name: str, tasks: str, supervisor: str = "operator") -> str:
    return (
        f"# {name}\n## Purpose\nQualify work.\n## Scope\nFrom lead to order.\n## Target Scope\nClient\n## Supervisor Role\n{supervisor}\n"
        "## Cadence\nOn demand.\n## Default Cadence\nOn Demand\n## System of Record\n### Mode\nRepository Markdown\n### Location\n"
        "`clients/<slug>/process-runs.md`\n## Inputs\n- client.md\n## Tasks\n"
        f"{tasks}## Outputs\n- contracted-products.md\n## Rules\n- None invented.\n## Related\n- `clients/process-runs`\n"
    )


LIFECYCLE = (
    "# Lifecycle Stage: sales (version 1)\n\n"
    + process(
        "Lead Qualification",
        task(1, "Qualify", "- operator") + task(2, "Confirm", "- operator", "Agent On Demand"),
    )
    + "\n"
    + process("Order Preparation", task(1, "Draft", "- operator\n- reviewer"))
)

PROCESS_RUNS = """# In Flight
| # | Opened | Process | Task | Responsible | Updated | Status Notes |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 2026-10-22 | Lead Qualification | Task 1: Qualify | operator | 2026-10-22 | Started. |
| 3 | 2026-10-22 | Lead Qualification | Task 2: Confirm | Agent | 2026-10-22 | Queued. |
| 4 | 2026-10-22 | Order Preparation | Task 1: Draft | operator@example.com | 2026-10-22 | Drafting. |

# Completed
| # | Opened | Completed | Process | Outcome | Status Notes |
| --- | --- | --- | --- | --- | --- |
| 5 | 2026-10-01 | 2026-10-20 | Order Preparation | Done | Signed. |
"""


def populate(repo: Path) -> None:
    write(
        repo / "system" / "user-roles.md",
        system_header("User Roles", "system/user-roles", fmt_version("system/user-roles"))
        + """# operator
## Display Name
Operator
## Purpose
Runs the application.
## Core Tasks
Configure shared records.
## Processes
None
## Status
Active

# reviewer
## Display Name
Reviewer
## Purpose
Backs up the operator.
## Core Tasks
Review drafts.
## Processes
None
## Status
Active

# system-administrator
## Display Name
system-administrator
## Purpose
Fixture role.
## Core Tasks
Fixture work.
## Processes
None
## Status
Active

# sales
## Display Name
sales
## Purpose
Fixture role.
## Core Tasks
Fixture work.
## Processes
None
## Status
Active

# customer-success-manager
## Display Name
customer-success-manager
## Purpose
Fixture role.
## Core Tasks
Fixture work.
## Processes
None
## Status
Active

# onboarding
## Display Name
onboarding
## Purpose
Fixture role.
## Core Tasks
Fixture work.
## Processes
None
## Status
Active
""",
    )
    write(repo / "process" / "sales.md", LIFECYCLE)
    process_readme = repo / "process" / "README.md"
    process_readme.write_text(
        process_readme.read_text(encoding="utf-8").replace(
            "| [`management.md`](management.md)",
            "| [`sales.md`](sales.md) | Lead Qualification | operator | On demand | Repository Markdown |\n| [`management.md`](management.md)",
        ),
        encoding="utf-8",
    )
    write(
        repo / "system" / "users.md",
        system_header("Users", "system/users", fmt_version("system/users"))
        + f"""# {OPERATOR}
## Name
Example Operator
## Roles
- operator
## Assigned Clients
- acme
## Booking Links
- 15: None
- 30: None
- 60: None
## Status
Active
## Notes
None
""",
    )
    write(
        repo / "system" / "external-systems.md",
        system_header("External Systems", "system/external-systems", fmt_version("system/external-systems"))
        + f"""# jira
## Display Name
Jira
## Category
Work Management
## Status
Active
## Purpose
Track work the operator named.
## Coordination Guidance
Keep decisions in the repository.
## Data Mapping
None
## System Administration
The operator completed the shared installation.
## User Connection
The user approves the connection in the agent environment.
## Agent Permissions
None
## User Setup
| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| Watch the operator board. | All | The board shows as watched. | — |
## Owner
{OPERATOR}
""",
    )
    # The fixture registry grants nothing, so its settings keep the shipped deny list and an empty allow list.
    settings_path = repo / ".claude" / "settings.json"
    if settings_path.is_file():
        settings = json.loads(settings_path.read_text(encoding="utf-8"))
        settings["permissions"]["allow"] = []
        write(settings_path, json.dumps(settings, indent=2) + "\n")
    write(
        repo / "system" / "application-backlog.md",
        backlog_file(backlog_row("APP-0001", "Proposed")),
    )
    write(
        repo / "clients" / "acme" / "client.md",
        client_header("Acme", "clients/client", fmt_version("clients/client")) + CLIENT_BODY,
    )
    write(
        repo / "clients" / "acme" / "process-runs.md",
        client_header("Acme — Process Runs", "clients/process-runs", fmt_version("clients/process-runs")) + PROCESS_RUNS,
    )
    write(
        repo / "clients" / "acme" / "decision-log.md",
        client_header("Acme — Decision Log", "clients/decision-log", fmt_version("clients/decision-log"))
        + """# Decisions
| # | Date | Area | Decision | Source |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-22 | Client | Website remains unknown. | issue #1 |
""",
    )
    readme = repo / "clients" / "README.md"
    readme.write_text(readme.read_text(encoding="utf-8").replace("| --- | --- | --- |\n", "| --- | --- | --- |\n| `acme` | Acme | Active |\n", 1), encoding="utf-8")
    # The fixture's clients are owned by operator or reviewer, so both owner skills list them among their roles
    # (formats/clients/client.md derives the allowed Owner Roles from those skills' front matter).
    for name in ("update-client-owner", "update-client-engagement"):
        owner_skill = repo / ".agents" / "skills" / name / "SKILL.md"
        if owner_skill.is_file():
            text = owner_skill.read_text(encoding="utf-8")
            owner_skill.write_text(re.sub(r"\nroles: ([^\n]*)\n", r"\nroles: \1, operator, reviewer\n", text, count=1), encoding="utf-8")
    # The fixture's process/sales.md names the shared setup-client as its only Task Skill, so under the Skill
    # groups rule the fixture's copy takes the stage group `sales`.
    skill = repo / ".agents" / "skills" / "setup-client" / "SKILL.md"
    if skill.is_file():
        text = skill.read_text(encoding="utf-8")
        if "\ngroup:" not in text.split("\n---\n", 1)[0]:
            skill.write_text(re.sub(r"(\nroles: [^\n]*\n)", r"\1group: sales\n", text, count=1), encoding="utf-8")


class CheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name) / "repo"
        copy_repo(self.repo)
        # Start every test from an empty source backlog review log; the live log cites live backlog rows.
        write(
            self.repo / "system" / "source-backlog-reviews.md",
            system_header("Source Backlog Reviews", "system/source-backlog-reviews") + "# Reviews\nNone\n\n# Dispositions\nNone\n",
        )
        subprocess.run(["git", "init"], cwd=self.repo, check=True, capture_output=True)

    def tearDown(self) -> None:
        self.temp.cleanup()

    @unittest.skipUnless(os.environ.get("CHECK_FULL") == "1", "live-tree test: run scripts/run-tests.py --full")
    def test_real_repository_passes(self) -> None:
        result = subprocess.run(["python3", str(CHECK)], text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 error(s)", result.stdout)

    def test_nested_format_is_discovered(self) -> None:
        write(self.repo / "formats" / "system" / "extra.md", "# Format: wrong (version 1)\n")
        result = run_check(self.repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("formats/system/extra.md", result.stdout)
        self.assertIn("system/extra.md", result.stdout)

    def test_external_format_is_discovered_and_inventoried(self) -> None:
        write(self.repo / "formats" / "external" / "design-page.md", "# Format: external/design-page (version 1)\n")
        result = run_check(self.repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("formats/external/design-page.md", result.stdout)
        self.assertIn("external/design-page.md", result.stdout)

    def test_external_system_categories_include_the_default_stack(self) -> None:
        path = self.repo / "system" / "external-systems.md"
        text = path.read_text(encoding="utf-8")
        for category in ("Messaging", "Meetings", "Signatures"):
            self.assertIn(f"## Category\n{category}\n", text)
        result = run_check(self.repo)
        self.assertNotIn("is not a category", result.stdout)
        path.write_text(text.replace("## Category\nMessaging\n", "## Category\nChat\n", 1), encoding="utf-8")
        result = run_check(self.repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("'Chat' is not a category", result.stdout)

    def _set_booking(self, fifteen: str = "None", roles: str | None = None) -> str:
        populate(self.repo)
        users = self.repo / "system" / "users.md"
        users.write_text(users.read_text(encoding="utf-8").replace("- 15: None", f"- 15: {fifteen}", 1), encoding="utf-8")
        if roles is not None:
            ext = self.repo / "system" / "external-systems.md"
            ext.write_text(ext.read_text(encoding="utf-8").replace(
                "| Watch the operator board. | All | The board shows as watched. | — |",
                f"| Create booking pages. | {roles} | Each page opens. | Booking Links |", 1), encoding="utf-8")
        return run_check(self.repo).stdout

    def test_booking_link_must_be_a_google_calendar_booking_page(self) -> None:
        self.assertIn("0 error(s)", self._set_booking("https://calendar.app.google/AbC123"))
        out = self._set_booking("https://calendly.com/someone/15min")
        self.assertIn("the 15-minute link must be a Google Calendar booking page URL", out)

    def test_booking_links_need_three_bullets_in_order(self) -> None:
        populate(self.repo)
        users = self.repo / "system" / "users.md"
        users.write_text(users.read_text(encoding="utf-8").replace("- 30: None\n- 60: None", "- 60: None\n- 30: None", 1), encoding="utf-8")
        self.assertIn("must be exactly the bullets", run_check(self.repo).stdout)

    def test_missing_booking_link_warns_only_for_a_due_role(self) -> None:
        out = self._set_booking("None", "operator")
        self.assertIn("no 15, 30, 60-minute booking link yet", out)
        self.assertIn("0 error(s)", out)

    def test_missing_booking_link_warns_for_a_second_held_role(self) -> None:
        out = self._set_booking("None", "reviewer")
        self.assertNotIn("booking link yet", out)
        users = self.repo / "system" / "users.md"
        users.write_text(users.read_text(encoding="utf-8").replace("## Roles\n- operator\n", "## Roles\n- operator\n- reviewer\n", 1), encoding="utf-8")
        self.assertIn("no 15, 30, 60-minute booking link yet", run_check(self.repo).stdout)

    def test_user_setup_roles_must_resolve_and_other_roles_are_not_warned(self) -> None:
        out = self._set_booking("None", "nobody-role")
        self.assertIn("Roles 'nobody-role' is not a role", out)
        self.assertNotIn("booking link yet", out)

    def test_user_setup_fills_must_be_a_user_field(self) -> None:
        populate(self.repo)
        ext = self.repo / "system" / "external-systems.md"
        ext.write_text(ext.read_text(encoding="utf-8").replace("| The board shows as watched. | — |", "| The board shows as watched. | Phone |", 1), encoding="utf-8")
        self.assertIn("Fills 'Phone' must be", run_check(self.repo).stdout)

    def test_stale_setup_my_integrations_reference(self) -> None:
        path = self.repo / "README.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nRun setup-my-integrations first.\n", encoding="utf-8")
        self.assertIn("stale skill reference 'setup-my-integrations'", run_check(self.repo).stdout)

    def test_stale_setup_my_integrations_allowed_in_history(self) -> None:
        backlog = self.repo / "system" / "application-backlog.md"
        backlog.write_text(backlog.read_text(encoding="utf-8") + "\nFormerly setup-my-integrations.\n", encoding="utf-8")
        write(self.repo / "archive" / "old" / "ARCHIVED.md", "Ran setup-my-integrations.\n")
        self.assertNotIn("stale skill reference 'setup-my-integrations'", run_check(self.repo).stdout)

    def test_booking_link_rejects_plain_http(self) -> None:
        out = self._set_booking("http://calendar.app.google/AbC123")
        self.assertIn("the 15-minute link must be a Google Calendar booking page URL", out)

    def test_retired_user_is_not_warned_for_booking_links(self) -> None:
        populate(self.repo)
        users = self.repo / "system" / "users.md"
        users.write_text(users.read_text(encoding="utf-8").replace("## Assigned Clients\n- acme\n", "## Assigned Clients\nNone\n", 1).replace("## Status\nActive", "## Status\nRetired", 1), encoding="utf-8")
        ext = self.repo / "system" / "external-systems.md"
        ext.write_text(ext.read_text(encoding="utf-8").replace("| Watch the operator board. | All |", "| Create booking pages. | All |", 1).replace("| — |\n## Owner", "| Booking Links |\n## Owner", 1), encoding="utf-8")
        self.assertNotIn("booking link yet", run_check(self.repo).stdout)

    def test_user_setup_role_must_be_active(self) -> None:
        populate(self.repo)
        roles = self.repo / "system" / "user-roles.md"
        roles.write_text(roles.read_text(encoding="utf-8").replace("## Processes\nNone\n## Status\nActive\n\n# customer-success-manager", "## Processes\nNone\n## Status\nRetired\n\n# customer-success-manager", 1), encoding="utf-8")
        ext = self.repo / "system" / "external-systems.md"
        ext.write_text(ext.read_text(encoding="utf-8").replace("| Watch the operator board. | All |", "| Watch the operator board. | sales |", 1), encoding="utf-8")
        self.assertIn("Roles 'sales' is not an Active role", run_check(self.repo).stdout)

    def test_user_setup_columns_must_match(self) -> None:
        populate(self.repo)
        ext = self.repo / "system" / "external-systems.md"
        ext.write_text(ext.read_text(encoding="utf-8").replace("| Step | Roles | Check | Fills |", "| Step | Check | Roles | Fills |", 1), encoding="utf-8")
        self.assertIn("table columns must be ['Step', 'Roles', 'Check', 'Fills']", run_check(self.repo).stdout)

    def test_practice_clients_pass_and_skip_the_account_owner_check(self) -> None:
        out = run_check(self.repo, "--all").stdout
        self.assertIn("0 error(s)", out, out)
        self.assertNotIn("practice-new-client' has no Active user", out)

    def test_practice_client_owner_role_must_still_be_a_role(self) -> None:
        path = self.repo / "clients" / "practice-new-client" / "client.md"
        path.write_text(path.read_text(encoding="utf-8").replace("## Owner Role\ncustomer-success-manager", "## Owner Role\nghost-role", 1), encoding="utf-8")
        self.assertIn("'ghost-role' is not a role in system/user-roles.md", run_check(self.repo, "practice-new-client").stdout)

    def test_practice_slug_is_never_assigned_to_a_user(self) -> None:
        populate(self.repo)
        users = self.repo / "system" / "users.md"
        users.write_text(users.read_text(encoding="utf-8").replace("## Assigned Clients\n- acme\n", "## Assigned Clients\n- acme\n- practice-new-client\n", 1), encoding="utf-8")
        self.assertIn("'practice-new-client' is a practice client and is never assigned", run_check(self.repo).stdout)

    def test_real_client_must_not_reference_a_practice_client(self) -> None:
        populate(self.repo)
        path = self.repo / "clients" / "acme" / "client.md"
        path.write_text(path.read_text(encoding="utf-8").replace("# Notes\nNone", "# Notes\nLike practice-established-client.", 1), encoding="utf-8")
        self.assertIn("a real client must not reference practice client 'practice-established-client'", run_check(self.repo, "acme").stdout)

    def _git_repo(self) -> None:
        for args in (["init", "-q"], ["add", "-A"], ["-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", "base"]):
            subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True)

    def test_staged_practice_change_warns(self) -> None:
        self._git_repo()
        path = self.repo / "clients" / "practice-new-client" / "client.md"
        path.write_text(path.read_text(encoding="utf-8").replace("America/Chicago", "America/New_York"), encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True)
        self.assertIn("staged practice-client changes", run_check(self.repo, "--staged").stdout)

    def test_reset_restores_only_practice_clients(self) -> None:
        populate(self.repo)
        self._git_repo()
        kept = {}
        for name in ("clients/acme/client.md", "system/users.md"):
            path = self.repo / name
            path.write_text(path.read_text(encoding="utf-8") + "\nkept edit\n", encoding="utf-8")
            kept[path] = path.read_bytes()
        added = self.repo / "clients" / "acme" / "new-file.txt"
        added.write_text("kept\n", encoding="utf-8")
        kept[added] = added.read_bytes()
        removed = self.repo / "clients" / "practice-established-client"
        shutil.rmtree(removed)
        practice = self.repo / "clients" / "practice-new-client" / "client.md"
        original = practice.read_text(encoding="utf-8")
        practice.write_text(original + "\nedited\n", encoding="utf-8")
        extra = self.repo / "clients" / "practice-new-client" / "stray.md"
        extra.write_text("stray\n", encoding="utf-8")
        other = self.repo / "README.md"
        other.write_text(other.read_text(encoding="utf-8") + "\nkept\n", encoding="utf-8")
        result = subprocess.run(["python3", str(ROOT / "scripts" / "reset-practice-clients.py"), "--root", str(self.repo)],
                                text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(practice.read_text(encoding="utf-8"), original)
        self.assertFalse(extra.exists())
        self.assertTrue(other.read_text(encoding="utf-8").endswith("kept\n"))
        self.assertTrue((self.repo / "tmp" / "practice-issues" / "practice-new-client.json").is_file())
        self.assertTrue((removed / "client.md").is_file())
        for path, data in kept.items():
            self.assertEqual(path.read_bytes(), data, path)

    def test_practice_issues_use_the_local_store_without_github(self) -> None:
        env = dict(os.environ, GH_BIN="/nonexistent/gh")
        def issues(*args: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(["python3", str(ROOT / "scripts" / "client-issues.py"), *args, "--root", str(self.repo)],
                                  text=True, capture_output=True, check=False, env=env)
        listed = issues("list", "--client", "practice-new-client")
        self.assertEqual(listed.returncode, 0, listed.stdout)
        self.assertIn("Business Overview not yet captured", listed.stdout)
        opened = issues("open", "--client", "practice-new-client", "--kind", "Gap", "--area", "Client",
                        "--summary", "Time zone unconfirmed", "--issue", "Time zone is a guess.", "--next-step", "customer-success-manager asks")
        self.assertEqual(opened.returncode, 0, opened.stdout)
        self.assertIn("issue #7", opened.stdout)
        closed = issues("close", "--client", "practice-new-client", "--number", "7", "--resolution", "No website.", "--no-decision")
        self.assertEqual(closed.returncode, 0, closed.stdout)
        store = json.loads((self.repo / "tmp" / "practice-issues" / "practice-new-client.json").read_text(encoding="utf-8"))
        self.assertEqual(store[-1]["state"], "CLOSED")
        refused = issues("list", "--client", "acme")
        self.assertIn("REFUSED", refused.stdout)
        self.assertIn("needs --due and --default", issues("open", "--client", "practice-new-client", "--kind", "Client Ask", "--area", "Client",
                                                          "--summary", "x", "--issue", "y", "--next-step", "z").stdout)
        self.assertIn("has no Due or Default", issues("open", "--client", "practice-new-client", "--kind", "Gap", "--area", "Client",
                                                      "--summary", "x", "--issue", "y", "--next-step", "z", "--due", "2026-12-20").stdout)
        self.assertIn("contact detail", issues("open", "--client", "practice-new-client", "--kind", "Gap", "--area", "Client",
                                               "--summary", "x", "--issue", "mail x@example.com", "--next-step", "z").stdout)
        self.assertIn("is not an issue of client", issues("close", "--client", "practice-established-client", "--number", "7",
                                                          "--resolution", "x", "--no-decision").stdout)
        unseeded = self.repo / "clients" / "practice-unseeded"
        shutil.copytree(self.repo / "clients" / "practice-new-client", unseeded)
        self.assertIn("has no issue seed", issues("list", "--client", "practice-unseeded").stdout)
        self.assertFalse((self.repo / "tmp" / "practice-issues" / "practice-unseeded.json").exists())
        risk = issues("open", "--client", "practice-new-client", "--kind", "Risk", "--area", "Client", "--signal", "Missed Meeting",
                      "--summary", "Missed kickoff", "--issue", "The kickoff was missed and not rebooked.", "--next-step", "Owner rebooks.")
        self.assertEqual(risk.returncode, 0, risk.stdout)
        self.assertIn("| Risk | Client | Open | — | Missed Meeting |", issues("list", "--client", "practice-new-client", "--kind", "Risk").stdout)

    def test_sync_skips_practice_clients(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        runs = self.repo / "clients" / "practice-new-client" / "process-runs.md"
        runs.write_text(runs.read_text(encoding="utf-8").replace(
            "# In Flight\nNone",
            "# In Flight\n| # | Opened | Process | Task | Responsible | Updated | Status Notes |\n| --- | --- | --- | --- | --- | --- | --- |\n"
            "| 1 | 2026-12-09 | Lead Qualification | Task 1: Qualify | operator | 2026-12-09 | Practice. |", 1), encoding="utf-8")
        self.assertIn("0 error(s)", run_check(self.repo, "practice-new-client").stdout)
        log, _ = self._fake_gh()
        result = self._sync()
        self.assertEqual(result.returncode, 0, result.stdout)
        calls = log.read_text(encoding="utf-8")
        self.assertNotIn("practice-", calls)
        self.assertIn("[acme #2]", calls)

    def test_external_system_requires_data_mapping(self) -> None:
        path = self.repo / "system" / "external-systems.md"
        record = (
            "# jira\n## Display Name\nJira\n## Category\nWork Management\n## Status\nPlanned\n"
            "## Purpose\nTrack work.\n## Coordination Guidance\nNone\n## System Administration\nNone\n"
            "## User Connection\nNone\n## Agent Permissions\nNone\n## User Setup\nNone\n## Owner\nNone\n"
        )
        path.write_text(path.read_text(encoding="utf-8").replace("\nNone\n", "\n" + record, 1), encoding="utf-8")
        result = run_check(self.repo)
        self.assertIn("Data Mapping", result.stdout)

    def test_system_header_rejects_client_key(self) -> None:
        path = self.repo / "system" / "users.md"
        path.write_text(path.read_text(encoding="utf-8").replace("format: system/users\n", "format: system/users\nclient: acme\n", 1), encoding="utf-8")
        result = run_check(self.repo)
        self.assertIn("header keys must be", result.stdout)

    def test_populated_records_and_client_decision_pass(self) -> None:
        populate(self.repo)
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_unknown_role_reference_fails(self) -> None:
        populate(self.repo)
        path = self.repo / "system" / "users.md"
        path.write_text(path.read_text(encoding="utf-8").replace("operator\n", "missing-role\n", 1), encoding="utf-8")
        result = run_check(self.repo)
        self.assertIn("unknown role", result.stdout)

    def test_unknown_assigned_client_fails(self) -> None:
        populate(self.repo)
        path = self.repo / "system" / "users.md"
        path.write_text(path.read_text(encoding="utf-8").replace("- acme\n", "- missing-client\n", 1), encoding="utf-8")
        result = run_check(self.repo)
        self.assertIn("does not exist", result.stdout)

    def test_retired_user_with_assigned_clients_fails(self) -> None:
        populate(self.repo)
        path = self.repo / "system" / "users.md"
        path.write_text(path.read_text(encoding="utf-8").replace("## Status\nActive", "## Status\nRetired", 1), encoding="utf-8")
        result = run_check(self.repo)
        self.assertIn("Retired user must have Assigned Clients of None", result.stdout)

    def test_decision_citing_an_issue_passes(self) -> None:
        populate(self.repo)
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_issue_cited_twice_fails(self) -> None:
        populate(self.repo)
        out = self._decision_log(
            "| 1 | 2026-10-22 | Client | Website remains unknown. | issue #1 |\n"
            "| 2 | 2026-10-23 | Client | Again. | issue #1 |\n"
        )
        self.assertIn("issue #1 is cited by decisions #1 and #2", out)

    def test_decision_source_must_be_operator_or_issue(self) -> None:
        populate(self.repo)
        out = self._decision_log("| 1 | 2026-10-22 | Client | Website remains unknown. | ticket 1 |\n")
        self.assertIn("must be operator or issue #<n>", out)

    def test_open_items_file_is_not_a_client_document(self) -> None:
        populate(self.repo)
        write(self.repo / "clients" / "acme" / "open-items.md", client_header("Acme", "clients/client", fmt_version("clients/client")) + CLIENT_BODY)
        self.assertIn("file name does not mirror a registered client format", run_check(self.repo).stdout)

    def _backlog_edit(self, old: str, new: str) -> str:
        populate(self.repo)
        path = self.repo / "system" / "application-backlog.md"
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")
        return run_check(self.repo).stdout

    def test_backlog_kind_must_be_in_vocabulary(self) -> None:
        out = self._backlog_edit("## Kind\nFeature", "## Kind\nWish")
        self.assertIn("is not a backlog kind", out)

    def test_backlog_owner_cannot_be_none(self) -> None:
        out = self._backlog_edit(f"## Owner\n{OPERATOR}", "## Owner\nNone")
        self.assertIn("must be an email address, never None", out)

    def test_open_backlog_item_owner_must_be_a_user(self) -> None:
        out = self._backlog_edit(f"## Owner\n{OPERATOR}", "## Owner\nghost@example.com")
        self.assertIn("is not a user in system/users.md", out)

    def test_retired_owner_of_open_item_warns(self) -> None:
        populate(self.repo)
        users = self.repo / "system" / "users.md"
        users.write_text(
            users.read_text(encoding="utf-8").replace("## Assigned Clients\n- acme\n## Booking Links\n- 15: None\n- 30: None\n- 60: None\n## Status\nActive", "## Assigned Clients\nNone\n## Booking Links\n- 15: None\n- 30: None\n- 60: None\n## Status\nRetired", 1),
            encoding="utf-8",
        )
        out = run_check(self.repo).stdout
        self.assertIn("is Retired; reassign the open item", out)

    def _commit_baseline(self) -> None:
        populate(self.repo)
        git = ["git", "-c", "user.email=operator@example.com", "-c", "user.name=Operator"]
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True, capture_output=True)
        subprocess.run([*git, "commit", "-q", "-m", "baseline"], cwd=self.repo, check=True, capture_output=True)
        subprocess.run(["git", "update-ref", "refs/remotes/origin/main", "HEAD"], cwd=self.repo, check=True)

    def test_standard_run_skips_unchanged_clients(self) -> None:
        self._commit_baseline()
        out = run_check(self.repo).stdout
        self.assertIn("scope: framework and 0 of 4 client folder(s)", out)

    def test_standard_run_checks_changed_client_only_when_it_changes(self) -> None:
        self._commit_baseline()
        path = self.repo / "clients" / "acme" / "client.md"
        path.write_text(path.read_text(encoding="utf-8") + "\n# Stray\n", encoding="utf-8")
        standard = run_check(self.repo)
        self.assertIn("1 of 4 client folder(s)", standard.stdout)
        self.assertEqual(standard.returncode, 1)
        self.assertEqual(run_check(self.repo, "--framework").returncode, 0)
        self.assertEqual(run_check(self.repo, "--all").returncode, 1)
        self.assertEqual(run_check(self.repo, "acme").returncode, 1)

    def test_shared_input_change_widens_to_every_client(self) -> None:
        self._commit_baseline()
        path = self.repo / "formats" / "clients" / "decision-log.md"
        path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        out = run_check(self.repo).stdout
        self.assertIn("4 of 4 client folder(s) (formats/clients/decision-log.md changed and every client lints against it)", out)

    def test_all_run_prints_no_scope_line(self) -> None:
        populate(self.repo)
        out = run_check(self.repo, "--all").stdout
        self.assertNotIn("scope:", out)
        self.assertIn("document(s) checked", out)

    def test_today_variable_empty_counts_as_unset(self) -> None:
        populate(self.repo)
        result = subprocess.run(
            ["python3", str(CHECK), "--root", str(self.repo), "--framework"],
            text=True, capture_output=True, check=False, env=dict(os.environ, AINATIVE_TODAY=""),
        )
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_malformed_today_variable_exits_with_one_line_error(self) -> None:
        populate(self.repo)
        result = subprocess.run(
            ["python3", str(CHECK), "--root", str(self.repo), "--framework"],
            text=True, capture_output=True, check=False, env=dict(os.environ, AINATIVE_TODAY="2026-13-40"),
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(result.stdout.strip().splitlines()), 1)
        self.assertIn("AINATIVE_TODAY must be YYYY-MM-DD", result.stdout)

    def test_today_option_wins_over_the_variable(self) -> None:
        populate(self.repo)
        result = subprocess.run(
            ["python3", str(CHECK), "--root", str(self.repo), "--framework", "--today", "2027-01-31"],
            text=True, capture_output=True, check=False, env=dict(os.environ, AINATIVE_TODAY="not-a-date"),
        )
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_malformed_today_option_fails(self) -> None:
        result = run_check(self.repo, "--today", "yesterday")
        self.assertEqual(result.returncode, 1)
        self.assertIn("--today must be YYYY-MM-DD", result.stdout)

    def test_tests_read_the_date_only_through_the_clock(self) -> None:
        source = Path(__file__).read_text(encoding="utf-8")
        self.assertEqual(source.count("dt.date" + ".today("), 1)

    def _skill_path(self, name: str = "setup-client") -> Path:
        return self.repo / ".agents" / "skills" / name / "SKILL.md"

    def _set_skill_roles(self, line: str | None, name: str = "setup-client") -> str:
        path = self._skill_path(name)
        text = path.read_text(encoding="utf-8")
        import re as _re
        text = _re.sub(r"\nroles: [^\n]*\n", "\n" + (f"{line}\n" if line is not None else ""), text, count=1)
        path.write_text(text, encoding="utf-8")
        return run_check(self.repo).stdout

    def test_skill_roles_missing_fails(self) -> None:
        populate(self.repo)
        self.assertIn("front matter roles is missing or empty", self._set_skill_roles(None))

    def test_skill_roles_empty_fails(self) -> None:
        populate(self.repo)
        self.assertIn("front matter roles is missing or empty", self._set_skill_roles("roles:"))

    def test_skill_roles_unknown_role_fails(self) -> None:
        populate(self.repo)
        self.assertIn("unknown role 'ghost'", self._set_skill_roles("roles: ghost"))

    def test_skill_roles_retired_role_fails(self) -> None:
        populate(self.repo)
        roles = self.repo / "system" / "user-roles.md"
        roles.write_text(
            roles.read_text(encoding="utf-8").replace("# sales\n## Display Name\nsales\n## Purpose\nFixture role.\n## Core Tasks\nFixture work.\n## Processes\nNone\n## Status\nActive", "# sales\n## Display Name\nsales\n## Purpose\nFixture role.\n## Core Tasks\nFixture work.\n## Processes\nNone\n## Status\nRetired"),
            encoding="utf-8",
        )
        self.assertIn("role 'sales', which is not Active", self._set_skill_roles("roles: sales"))

    def test_skill_without_owning_role_warns(self) -> None:
        populate(self.repo)
        out = self._set_skill_roles("roles: sales")
        self.assertIn("Lead Qualification -> 'Task 1: Qualify' names it, but its Owner Role 'operator' is not in its roles", out)

    def test_every_task_owner_role_is_checked_against_skill_roles(self) -> None:
        populate(self.repo)
        out = self._set_skill_roles("roles: sales, operator")
        self.assertIn("Order Preparation -> 'Task 1: Draft' names it, but its Owner Role 'reviewer' is not in its roles", out)
        self.assertNotIn("Owner Role 'operator' is not in its roles", out)

    def test_retired_stage_fields_fail(self) -> None:
        populate(self.repo)
        retired = [
            ("#### Skill\n`setup-client`", "#### Implementing Skills\n`setup-client`", "'#### Implementing Skills' is retired"),
            ("#### Skill\n`setup-client`", "#### Stage Skill\n`setup-client`", "'#### Stage Skill' is retired"),
            ("#### Type\nAgent Interactive\n", "#### Entry Criteria\nThe folder exists.\n#### Type\nAgent Interactive\n", "'#### Entry Criteria' is retired"),
            ("#### Owner Role\n- operator\n", "#### Owner\n- operator\n", "'#### Owner' is retired"),
            ("#### Owner Role\n- operator\n", "#### Owner Role\nAutomation: On-Demand\n", "an 'Automation:' owner is retired"),
            ("#### Skill\n`setup-client`", "#### Skill\nManual (Gap)", "'Manual (Gap)' and 'External (...)' are retired"),
            ("### Task 1: Qualify", "### Stage 1: Qualify", "'### Stage N:' is retired"),
            ("## Tasks\n", "## Stages\n", "## Stages: retired; convert the process to '## Tasks'"),
        ]
        original = (self.repo / "process" / "sales.md").read_text(encoding="utf-8")
        for old, new, message in retired:
            with self.subTest(message=message):
                (self.repo / "process" / "sales.md").write_text(original, encoding="utf-8")
                out = self._edit("process/sales.md", old, new)
                self.assertIn(message, out)
                self.assertIn("ERROR", out)

    def test_task_skill_must_name_one_skill(self) -> None:
        populate(self.repo)
        out = self._edit("process/sales.md", "#### Skill\n`setup-client`", "#### Skill\n`setup-client` `train-me` `extra`")
        self.assertIn("names exactly one skill in backticks", out)

    def _set_task(self, old_type: str, new_type: str, skill: str, code: str | None = None) -> str:
        """Retype the fixture's Lead Qualification -> Task 2: Confirm and set its #### Skill (and #### Code)."""
        populate(self.repo)
        old = task(2, "Confirm", "- operator", old_type)
        self.assertIn(old, LIFECYCLE)
        path = self.repo / "process" / "sales.md"
        path.write_text(path.read_text(encoding="utf-8").replace(old, task(2, "Confirm", "- operator", new_type, skill, code), 1), encoding="utf-8")
        runs = self.repo / "clients" / "acme" / "process-runs.md"
        if new_type in ("Manual", "Agent Interactive"):
            runs.write_text(runs.read_text(encoding="utf-8").replace("| Task 2: Confirm | Agent |", "| Task 2: Confirm | operator |"), encoding="utf-8")
        return run_check(self.repo).stdout

    def test_each_task_type_skill_and_code_rule(self) -> None:
        cases = [
            ("Manual", "`setup-client`", None, "a Manual task names no skill; write None"),
            ("Code", "`setup-client`", "`scripts/check.py`", "a Code task names no skill; write None"),
            ("Agent Interactive", "None", None, "an Agent Interactive task names exactly one skill"),
            ("Agent On Demand", "None", None, "an Agent On Demand task names exactly one skill"),
            ("Agent Review", "None", None, "an Agent Review task names exactly one skill"),
            ("Agent Scheduled", "`setup-client`", None, "an Agent Scheduled task names its skill's mode"),
            ("Agent Triggered", "`setup-client`", None, "an Agent Triggered task names its skill's mode"),
            ("Code", "None", None, "#### sections must be"),
            ("Agent On Demand", "`setup-client`", "`scripts/check.py`", "only a Code task has '#### Code'"),
            ("Whenever", "`setup-client`", None, "'Whenever' is not a task type"),
        ]
        for kind, skill, code, message in cases:
            with self.subTest(kind=kind, message=message):
                out = self._set_task("Agent On Demand", kind, skill, code)
                self.assertIn(message, out)
                self.assertIn("ERROR", out)
        for kind, skill, code in (
            ("Manual", "None", None), ("Agent Review", "`setup-client`", None), ("Agent Interactive", "`setup-client`", None),
            ("Code", "None", "`scripts/check.py --tasks`"), ("Code", "None", "`.github/workflows/sync-github.yml`"),
        ):
            with self.subTest(kind=kind, valid=True):
                out = self._set_task("Agent On Demand", kind, skill, code)
                self.assertNotIn("ERROR", out)

    def test_code_task_path_must_exist(self) -> None:
        out = self._set_task("Agent On Demand", "Code", "None", "`scripts/missing.py run`")
        self.assertIn("'scripts/missing.py' does not exist", out)
        out = self._set_task("Agent On Demand", "Code", "None", "`run the thing`")
        self.assertIn("#### Code: must be `scripts/<file>.py <subcommand>`", out)

    def test_task_mode_the_skill_never_names_warns(self) -> None:
        out = self._set_task("Agent On Demand", "Agent Interactive", "`setup-client` `zz-unnamed-mode`")
        self.assertIn("WARN", out)
        self.assertIn("mode 'zz-unnamed-mode' does not appear in backticks in setup-client/SKILL.md", out)
        self.assertNotIn("ERROR", out)

    def _make_process_skill(self, body: str) -> None:
        name = "run-lead-qualification"
        write(
            self._skill_path(name),
            f"---\nname: {name}\ndescription: Track lead qualification runs.\nroles: operator\nsummary: Track lead qualification runs.\n---\n\n# {name}\n\n"
            "## When to use\nx\n## Inputs\nx\n## Reads\nx\n## Procedure\nx\n## Writes\nx\n## Stops when\nx\n## Never\nx\n" + body,
        )
        readme = self.repo / ".agents" / "skills" / "README.md"
        readme.write_text(
            readme.read_text(encoding="utf-8").replace("| [`setup-client`]", f"| [`{name}`]({name}/SKILL.md) | x | x | x | x | x |\n| [`setup-client`]", 1),
            encoding="utf-8",
        )
        process_file = self.repo / "process" / "sales.md"
        text = process_file.read_text(encoding="utf-8")
        process_file.write_text(text.replace("\n## Related\n- `clients/process-runs`\n", f"\n## Related\n- `clients/process-runs`\n\n## Process Skill\n`{name}`\n", 1), encoding="utf-8")

    def test_process_skill_with_modes_and_progress_record_passes(self) -> None:
        populate(self.repo)
        self._make_process_skill("## Modes\n`open`, `resume`, and `status`.\n## Progress Record\nIn process-runs.md.\n")
        out = run_check(self.repo).stdout
        self.assertNotIn("ERROR", out)

    def test_process_skill_without_progress_record_fails(self) -> None:
        populate(self.repo)
        self._make_process_skill("## Modes\n`open`, `resume`, and `status`.\n")
        self.assertIn("must have a '## Progress Record' section", run_check(self.repo).stdout)

    def test_process_skill_without_a_mode_fails(self) -> None:
        populate(self.repo)
        self._make_process_skill("## Modes\n`open` and `status`.\n## Progress Record\nIn process-runs.md.\n")
        self.assertIn("'## Modes' must name `resume`", run_check(self.repo).stdout)

    def _set_skill_summary(self, line: str | None) -> str:
        path = self._skill_path()
        text = path.read_text(encoding="utf-8")
        import re as _re
        text = _re.sub(r"\nsummary: [^\n]*\n", "\n" + (f"{line}\n" if line is not None else ""), text, count=1)
        path.write_text(text, encoding="utf-8")
        return run_check(self.repo).stdout

    def test_skill_summary_missing_fails(self) -> None:
        self.assertIn("front matter summary is missing or empty", self._set_skill_summary(None))

    def test_skill_summary_empty_fails(self) -> None:
        self.assertIn("front matter summary is missing or empty", self._set_skill_summary("summary:"))

    def test_skill_summary_over_25_words_fails(self) -> None:
        out = self._set_skill_summary("summary: " + " ".join(["word"] * 26))
        self.assertIn("summary is 26 words; the limit is 25", out)

    def test_skill_summary_of_25_words_passes(self) -> None:
        out = self._set_skill_summary("summary: " + " ".join(["word"] * 25))
        self.assertNotIn("summary", out)

    def test_my_skills_is_read_only(self) -> None:
        text = (ROOT / ".agents" / "skills" / "list-my-skills" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("## Writes\n\nNone.", text)

    def _add_skill_named(self, name: str, group: str | None = None, roles: str | None = None) -> str:
        """Copy setup-client as a new skill, shared unless a group is given, then run check.py."""
        source = self.repo / ".agents" / "skills" / "setup-client"
        target = self.repo / ".agents" / "skills" / name
        shutil.copytree(source, target)
        skill = target / "SKILL.md"
        text = skill.read_text(encoding="utf-8").replace("name: setup-client", f"name: {name}", 1)
        if "\ngroup:" not in text.split("\n---\n", 1)[0]:
            text = re.sub(r"(\nroles: [^\n]*\n)", r"\1group: placeholder\n", text, count=1)
        text = re.sub(r"\ngroup: [^\n]*\n", "\n" + (f"group: {group}\n" if group is not None else ""), text, count=1)
        if roles is not None:
            text = re.sub(r"\nroles: [^\n]*\n", f"\nroles: {roles}\n", text, count=1)
        skill.write_text(text, encoding="utf-8")
        readme = self.repo / ".agents" / "skills" / "README.md"
        readme.write_text(
            readme.read_text(encoding="utf-8").replace("| [`setup-client`]", f"| [`{name}`]({name}/SKILL.md) | x | x | x | x | x |\n| [`setup-client`]", 1),
            encoding="utf-8",
        )
        return run_check(self.repo).stdout

    def test_skill_name_with_unlisted_verb_warns(self) -> None:
        populate(self.repo)
        out = self._add_skill_named("whats-next")
        self.assertIn("skill name 'whats-next' should be <verb>-<object>", out)
        self.assertNotIn("ERROR", out)

    def test_skill_name_without_object_warns(self) -> None:
        populate(self.repo)
        self.assertIn("skill name 'review' should be", self._add_skill_named("review"))

    def test_skill_name_with_five_words_warns(self) -> None:
        populate(self.repo)
        self.assertIn("should be <verb>-<object>", self._add_skill_named("review-all-the-open-issues"))

    def test_conforming_skill_name_does_not_warn(self) -> None:
        populate(self.repo)
        self.assertNotIn("skill name", self._add_skill_named("review-open-notes"))

    def _set_skill_group(self, line: str | None, name: str = "setup-client") -> str:
        path = self._skill_path(name)
        text = path.read_text(encoding="utf-8")
        if "\ngroup:" not in text.split("\n---\n", 1)[0]:
            text = re.sub(r"(\nroles: [^\n]*\n)", r"\1group: placeholder\n", text, count=1)
        text = re.sub(r"\ngroup: [^\n]*\n", "\n" + (f"{line}\n" if line is not None else ""), text, count=1)
        path.write_text(text, encoding="utf-8")
        return run_check(self.repo).stdout

    def _add_role(self, slug: str) -> None:
        roles = self.repo / "system" / "user-roles.md"
        roles.write_text(
            roles.read_text(encoding="utf-8").rstrip("\n")
            + f"\n\n# {slug}\n## Display Name\n{slug}\n## Purpose\nFixture role.\n## Core Tasks\nFixture work.\n## Processes\nNone\n## Status\nActive\n",
            encoding="utf-8",
        )

    def test_shipped_skills_have_no_group_findings(self) -> None:
        out = run_check(self.repo, "--framework").stdout
        self.assertNotIn("group", out)
        populate(self.repo)
        self.assertNotIn("group", run_check(self.repo).stdout)

    def test_existing_names_are_frozen(self) -> None:
        shipped = {path.name for path in (ROOT / ".agents" / "skills").iterdir() if (path / "SKILL.md").is_file()}
        self.assertTrue(shipped >= set(load_check().EXISTING_SKILL_NAMES))

    def test_new_skill_with_unknown_group_fails(self) -> None:
        populate(self.repo)
        out = self._add_skill_named("ghost-review-notes", group="ghost")
        self.assertIn("ERROR .agents/skills/ghost-review-notes/SKILL.md: group 'ghost' is not a stage group", out)

    def test_existing_skill_with_unknown_group_warns(self) -> None:
        populate(self.repo)
        out = self._set_skill_group("group: ghost")
        self.assertIn("WARN  .agents/skills/setup-client/SKILL.md: group 'ghost' is not a stage group", out)
        self.assertNotIn("ERROR", out)

    def test_retired_role_is_not_a_group(self) -> None:
        populate(self.repo)
        roles = self.repo / "system" / "user-roles.md"
        roles.write_text(
            roles.read_text(encoding="utf-8").replace("# reviewer\n## Display Name\nReviewer\n## Purpose\nBacks up the operator.\n## Core Tasks\nReview drafts.\n## Processes\nNone\n## Status\nActive", "# reviewer\n## Display Name\nReviewer\n## Purpose\nBacks up the operator.\n## Core Tasks\nReview drafts.\n## Processes\nNone\n## Status\nRetired"),
            encoding="utf-8",
        )
        self._edit("process/sales.md", "- operator\n- reviewer", "- operator")
        out = self._add_skill_named("reviewer-review-notes", group="reviewer", roles="operator")
        self.assertIn("group 'reviewer' is not a stage group", out)

    def test_empty_group_fails_for_new_and_warns_for_existing(self) -> None:
        populate(self.repo)
        self.assertIn("WARN  .agents/skills/setup-client/SKILL.md: front matter group is empty", self._set_skill_group("group:"))
        out = self._add_skill_named("review-open-notes", group="")
        self.assertIn("ERROR .agents/skills/review-open-notes/SKILL.md: front matter group is empty", out)

    def test_new_stage_group_skill_named_outside_its_stage_file_fails(self) -> None:
        populate(self.repo)
        self._add_skill_named("management-review-notes", group="management", roles="operator")
        out = self._edit("process/sales.md", "#### Skill\n`setup-client`", "#### Skill\n`management-review-notes`")
        self.assertIn(
            "ERROR .agents/skills/management-review-notes/SKILL.md: in stage group 'management' but named as a Task Skill or Process Skill by process/sales.md",
            out,
        )

    def test_existing_stage_group_skill_named_outside_its_stage_file_warns(self) -> None:
        populate(self.repo)
        out = self._edit("process/sales.md", "#### Skill\n`setup-client`", "#### Skill\n`review-application-health`")
        self.assertIn("WARN  .agents/skills/review-application-health/SKILL.md: in stage group 'management' but named", out)
        self.assertNotIn("ERROR", out)

    def test_stage_group_counts_a_process_skill(self) -> None:
        populate(self.repo)
        self._make_process_skill("## Modes\n`open`, `resume`, and `status`.\n## Progress Record\nIn process-runs.md.\n")
        out = self._set_skill_group("group: management", name="run-lead-qualification")
        self.assertIn("in stage group 'management' but named as a Task Skill or Process Skill by process/sales.md", out)

    def test_stage_group_ignores_a_skill_backticked_in_a_description(self) -> None:
        populate(self.repo)
        self._add_skill_named("management-review-notes", group="management", roles="operator")
        out = self._edit("process/sales.md", "#### Description\nDo the work.", "#### Description\nDo the work, as `management-review-notes` explains.")
        self.assertNotIn("management-review-notes/SKILL.md: in stage group", out)

    def test_new_role_group_skill_without_its_role_fails(self) -> None:
        populate(self.repo)
        out = self._add_skill_named("operator-review-notes", group="operator", roles="customer-success-manager")
        self.assertIn("ERROR .agents/skills/operator-review-notes/SKILL.md: in role group 'operator' but its roles do not hold 'operator'", out)

    def test_existing_role_group_skill_without_its_role_warns(self) -> None:
        populate(self.repo)
        out = self._set_skill_roles("roles: operator", name="update-product")
        self.assertIn("WARN  .agents/skills/update-product/SKILL.md: in role group 'system-administrator' but its roles do not hold", out)
        self.assertNotIn("ERROR", out)

    def test_new_grouped_skill_without_prefix_fails(self) -> None:
        populate(self.repo)
        out = self._add_skill_named("review-open-notes", group="customer-success-manager")
        self.assertIn(
            "ERROR .agents/skills/review-open-notes/SKILL.md: a new skill in group 'customer-success-manager' is named 'customer-success-manager-<verb>-<object>'",
            out,
        )

    def test_existing_grouped_skill_keeps_its_name(self) -> None:
        populate(self.repo)
        self.assertNotIn("is named 'customer-success-manager-<verb>-<object>'", run_check(self.repo).stdout)

    def test_prefixed_new_skill_passes_the_verb_check(self) -> None:
        populate(self.repo)
        out = self._add_skill_named("customer-success-manager-review-open-notes", group="customer-success-manager")
        self.assertNotIn("customer-success-manager-review-open-notes", out)

    def test_prefixed_new_skill_word_count_leaves_the_prefix_out(self) -> None:
        populate(self.repo)
        out = self._add_skill_named("operator-review-all-the-open-notes", group="operator", roles="operator")
        self.assertIn("skill name 'operator-review-all-the-open-notes' should be <verb>-<object>", out)

    def test_new_shared_skill_with_group_prefix_fails(self) -> None:
        populate(self.repo)
        out = self._add_skill_named("operator-review-notes", roles="operator, reviewer")
        self.assertIn("ERROR .agents/skills/operator-review-notes/SKILL.md: a shared skill's name starts with the group prefix 'operator-'", out)

    def test_existing_shared_skill_with_group_prefix_warns(self) -> None:
        populate(self.repo)
        self._add_role("train")
        out = run_check(self.repo).stdout
        self.assertIn("WARN  .agents/skills/train-me/SKILL.md: a shared skill's name starts with the group prefix 'train-'", out)
        self.assertNotIn("ERROR", out)

    def test_ungrouped_skill_fitting_a_role_group_warns(self) -> None:
        populate(self.repo)
        out = self._add_skill_named("review-open-notes", roles="operator")
        self.assertIn("WARN  .agents/skills/review-open-notes/SKILL.md: ungrouped, but fits the role group 'operator'", out)
        self.assertNotIn("ERROR", out)

    def test_ungrouped_skill_fitting_stage_and_role_takes_the_stage_group(self) -> None:
        populate(self.repo)
        # setup-client is the Task Skill of process/sales.md; give it one role so it also fits a role group.
        self._set_skill_roles("roles: customer-success-manager")
        out = self._set_skill_group(None)
        self.assertIn("WARN  .agents/skills/setup-client/SKILL.md: ungrouped, but fits the stage group 'sales'", out)
        self.assertNotIn("fits the role group", out)

    def test_slug_of_both_a_stage_file_and_a_role_is_a_stage_group(self) -> None:
        populate(self.repo)
        # The fixture has a role `sales` and a lifecycle stage file process/sales.md: `sales` is a stage group only.
        out = self._add_skill_named("sales-review-notes", group="sales", roles="customer-success-manager")
        self.assertNotIn("sales-review-notes", out)
        out = self._add_skill_named("review-sales-notes", roles="sales")
        self.assertNotIn("fits the role group 'sales'", out)

    def test_skills_readme_lists_stage_then_role_then_shared_groups(self) -> None:
        readme = (ROOT / ".agents" / "skills" / "README.md").read_text(encoding="utf-8")
        headings = re.findall(r"^## (Stage group: `[a-z0-9-]+`|Role group: `[a-z0-9-]+`|Shared skills)$", readme, re.M)
        kinds = [heading.split(":")[0] for heading in headings]
        self.assertEqual(kinds, sorted(kinds, key=["Stage group", "Role group", "Shared skills"].index))
        self.assertEqual(kinds[-1], "Shared skills")
        listed = 0
        for heading, body in re.findall(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", readme, re.M | re.S):
            if heading not in headings:
                continue
            want = re.search(r"`([a-z0-9-]+)`", heading).group(1) if heading != "Shared skills" else None
            for name in re.findall(r"^\| \[`([a-z0-9-]+)`\]", body, re.M):
                front = (ROOT / ".agents" / "skills" / name / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
                got = re.search(r"^group: (\S+)$", front, re.M)
                self.assertEqual(got.group(1) if got else None, want, name)
                listed += 1
        self.assertEqual(listed, len([path for path in (ROOT / ".agents" / "skills").iterdir() if (path / "SKILL.md").is_file()]))

    def test_invalid_target_scope_fails(self) -> None:
        populate(self.repo)
        out = self._edit("process/sales.md", "## Target Scope\nClient", "## Target Scope\nEverything")
        self.assertIn("'Everything' is not a target scope", out)

    def test_invalid_default_cadence_fails(self) -> None:
        populate(self.repo)
        out = self._edit("process/sales.md", "## Default Cadence\nOn Demand", "## Default Cadence\nFortnightly")
        self.assertIn("'Fortnightly' is not a default cadence", out)

    def test_management_process_outside_management_file_fails(self) -> None:
        populate(self.repo)
        out = self._edit("process/sales.md", "## Target Scope\nClient", "## Target Scope\nManagement")
        self.assertIn("must live in process/management.md", out)

    def test_client_process_in_management_file_fails(self) -> None:
        out = self._edit_management("## Target Scope\nManagement", "## Target Scope\nClient")
        self.assertIn("holds only Management processes", out)

    def _edit_management(self, old: str, new: str) -> str:
        populate(self.repo)
        return self._edit("process/management.md", old, new)

    def test_management_process_requires_reporting(self) -> None:
        out = self._edit_management("\n## Reporting\n- Recipient: system-administrator\n- Record: `system/management-checklist.md`\n", "\n")
        self.assertIn("requires a '## Reporting' section", out)

    def test_management_reporting_recipient_must_be_active_role(self) -> None:
        out = self._edit_management("- Recipient: system-administrator", "- Recipient: nobody")
        self.assertIn("recipient 'nobody' is not an Active role", out)

    def test_management_reporting_record_must_exist(self) -> None:
        out = self._edit_management("`system/management-checklist.md`\n", "`system/missing.md`\n")
        self.assertIn("record 'system/missing.md' does not exist", out)

    def test_management_process_needs_exactly_one_skill(self) -> None:
        out = self._edit_management("#### Skill\n`review-application-health`\n\n## Outputs", "#### Skill\n`train-me`\n\n## Outputs")
        self.assertIn("completed by exactly one skill", out)

    def test_management_reminders_are_skill_front_matter_entries(self) -> None:
        populate(self.repo)
        out = run_check(self.repo).stdout
        self.assertNotIn("ERROR", out)
        for name, owner in (("review-application-health", "system-administrator"), ("management-review-billing", "customer-success-manager")):
            front = self._skill_path(name).read_text(encoding="utf-8").split("\n---\n", 1)[0]
            self.assertIn(f"schedule:\n  - mode: ", front)
            self.assertIn(f"    cadence: Monthly\n    action: Remind\n    owner: {owner}", front)
        self.assertNotIn("Automation", (self.repo / "process" / "management.md").read_text(encoding="utf-8"))

    def test_management_remind_cadence_must_match_default_cadence(self) -> None:
        populate(self.repo)
        path = self._skill_path("review-application-health")
        path.write_text(path.read_text(encoding="utf-8").replace("    cadence: Monthly\n", "    cadence: Weekly\n", 1), encoding="utf-8")
        out = run_check(self.repo).stdout
        self.assertIn("reminds about a Management process whose Default Cadence is Monthly, not 'Weekly'", out)

    def _log_completion(self, row: str) -> str:
        populate(self.repo)
        path = self.repo / "system" / "management-checklist.md"
        text = path.read_text(encoding="utf-8")
        text = text.replace("# Completions\nNone\n", "# Completions\n| # | Process | Period | Completed | Completed By | Report |\n| --- | --- | --- | --- | --- | --- |\n" + row + "\n")
        path.write_text(text, encoding="utf-8")
        return run_check(self.repo).stdout

    def test_valid_checklist_row_passes(self) -> None:
        out = self._log_completion(f"| 1 | Application Health Review | 2026-12 | 2026-12-02 | {OPERATOR} | None |")
        self.assertNotIn("ERROR", out)

    def test_billing_review_is_a_management_process_with_a_checklist_row(self) -> None:
        out = self._log_completion(f"| 1 | Billing Review | 2026-12 | 2026-12-18 | {OPERATOR} | None |")
        self.assertNotIn("ERROR", out)
        self.assertIn("Completed  Billing Review (Monthly, 2026-12)", self._run_checklist("--today", "2026-12-20"))

    def test_checklist_row_for_unknown_process_fails(self) -> None:
        out = self._log_completion(f"| 1 | Imaginary Review | 2026-12 | 2026-12-02 | {OPERATOR} | None |")
        self.assertIn("'Imaginary Review' is not a Management process", out)

    def test_checklist_period_must_match_cadence(self) -> None:
        out = self._log_completion(f"| 1 | Application Health Review | 2026-W49 | 2026-12-02 | {OPERATOR} | None |")
        self.assertIn("does not match the Monthly cadence", out)

    def _run_checklist(self, *args: str) -> str:
        return subprocess.run(
            ["python3", str(ROOT / "scripts" / "management-checklist.py"), "--root", str(self.repo), *args],
            text=True, capture_output=True, check=False,
        ).stdout

    def test_checklist_script_shows_due_then_completed(self) -> None:
        self._log_completion(f"| 1 | Application Health Review | 2026-12 | 2026-12-02 | {OPERATOR} | None |")
        self.assertIn("Completed  Application Health Review (Monthly, 2026-12)", self._run_checklist("--today", "2026-12-20"))
        self.assertIn("Due        Application Health Review (Monthly, 2027-01)", self._run_checklist("--today", "2027-01-01"))

    def test_checklist_script_rejects_a_bad_date(self) -> None:
        populate(self.repo)
        self.assertIn("--today must be YYYY-MM-DD", self._run_checklist("--today", "tomorrow"))

    def _fake_gh(self, issues: list[dict] | None = None) -> tuple[Path, Path]:
        log = Path(self.temp.name) / "gh.log"
        data = Path(self.temp.name) / "issues.json"
        data.write_text(json.dumps(issues or []), encoding="utf-8")
        script = Path(self.temp.name) / "fake-gh"
        script.write_text(
            "#!/usr/bin/env python3\nimport os, sys\n"
            "open(os.environ['FAKE_GH_LOG'], 'a').write(' '.join(sys.argv[1:]) + '\\n')\n"
            "if sys.argv[1:3] == ['issue', 'list']:\n    print(open(os.environ['FAKE_GH_ISSUES']).read())\n",
            encoding="utf-8",
        )
        script.chmod(0o755)
        self.gh_env = dict(os.environ, GH_BIN=str(script), FAKE_GH_LOG=str(log), FAKE_GH_ISSUES=str(data))
        return log, data

    def _enable_work_layer(self) -> None:
        path = self.repo / "system" / "work-layer.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("## Status\nDisabled\n\n## Repository\nNone", "## Status\nEnabled\n\n## Repository\nacme-org/work", 1), encoding="utf-8")

    def _sync(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["python3", str(ROOT / "scripts" / "sync-github.py"), "--root", str(self.repo), *args],
            text=True, capture_output=True, check=False, env=self.gh_env,
        )

    def test_disabled_work_layer_does_nothing(self) -> None:
        populate(self.repo)
        log, _ = self._fake_gh()
        result = self._sync()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("Disabled", result.stdout)
        self.assertFalse(log.exists())

    def test_enabled_sync_creates_an_issue_per_open_item_and_never_deletes(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        log, _ = self._fake_gh()
        result = self._sync()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        calls = log.read_text(encoding="utf-8")
        self.assertIn("issue create --repo acme-org/work --title [acme #2]", calls)
        self.assertIn("[APP-0001] Example", calls)
        self.assertNotIn("delete", calls)
        self.assertIn("created  run:acme:2", result.stdout)

    def test_run_issue_is_titled_and_labelled_by_its_task(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        log, _ = self._fake_gh()
        result = self._sync()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        calls = log.read_text(encoding="utf-8")
        # The fake gh logs each call's arguments joined by spaces, so a multi-line body spans log lines.
        create = {chunk.split(" --body")[0]: chunk for chunk in calls.split("issue create --repo acme-org/work --title ")[1:]}
        qualify = create["[acme #2] Lead Qualification: Task 1: Qualify"]
        self.assertIn("Task: Task 1: Qualify", qualify)
        self.assertIn("--label role:operator", qualify)
        # An Agent On Demand task is labelled with its first Owner Role too; role:automation is retired.
        confirm = create["[acme #3] Lead Qualification: Task 2: Confirm"]
        self.assertIn("--label role:operator", confirm)
        self.assertNotIn("role:automation", calls)
        self.assertNotIn("Stage:", calls)
        # A Completed row never creates an issue.
        self.assertFalse(any(title.startswith("[acme #5]") for title in create))

    def test_agent_only_process_gets_no_run_issue(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        path = self.repo / "process" / "sales.md"
        old = task(1, "Draft", "- operator\n- reviewer")
        path.write_text(path.read_text(encoding="utf-8").replace(old, task(1, "Draft", "- operator\n- reviewer", "Agent On Demand"), 1), encoding="utf-8")
        log, _ = self._fake_gh()
        result = self._sync()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        calls = log.read_text(encoding="utf-8")
        self.assertNotIn("[acme #4]", calls)
        self.assertIn("[acme #2] Lead Qualification: Task 1: Qualify", calls)

    def test_unmirrored_open_run_issue_is_closed_with_a_comment(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        path = self.repo / "process" / "sales.md"
        old = task(1, "Draft", "- operator\n- reviewer")
        path.write_text(path.read_text(encoding="utf-8").replace(old, task(1, "Draft", "- operator\n- reviewer", "Code", "None", "`scripts/check.py`"), 1), encoding="utf-8")
        existing = {"number": 31, "title": "[acme #4] Order Preparation: Stage 1: Draft", "state": "OPEN",
                    "body": "<!-- ainative-key: run:acme:4 -->\nold", "labels": [{"name": "ai-native"}, {"name": "type:in-flight-run"}]}
        log, _ = self._fake_gh([existing])
        result = self._sync()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        calls = log.read_text(encoding="utf-8")
        self.assertIn("issue comment 31 --repo acme-org/work --body Its process needs no person, so its run is no longer mirrored. Closed by sync-github.py; never deleted.", calls)
        self.assertIn("issue close 31 --repo acme-org/work", calls)
        self.assertNotIn("issue delete", calls)
        self.assertIn("closed   run:acme:4 (process no longer mirrored)", result.stdout)

    def test_stale_role_label_is_removed_and_title_follows_the_task(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        existing = {"number": 32, "title": "[acme #2] Lead Qualification: Stage 1: Qualify", "state": "OPEN",
                    "body": "<!-- ainative-key: run:acme:2 -->\nStage: Stage 1: Qualify",
                    "labels": [{"name": "ai-native"}, {"name": "type:in-flight-run"}, {"name": "role:automation"}, {"name": "role:reviewer"}]}
        log, _ = self._fake_gh([existing])
        result = self._sync()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        calls = log.read_text(encoding="utf-8")
        edit = calls[calls.index("issue edit 32"):]
        self.assertIn("--title [acme #2] Lead Qualification: Task 1: Qualify", edit)
        self.assertIn("--add-label role:operator", edit)
        self.assertIn("--remove-label role:automation", edit)
        self.assertIn("--remove-label role:reviewer", edit)

    def test_dry_run_changes_nothing(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        log, _ = self._fake_gh()
        result = self._sync("--dry-run")
        self.assertIn("DRY-RUN gh issue create", result.stdout)
        self.assertNotIn("issue create", log.read_text(encoding="utf-8"))

    def test_backlog_owner_label_is_the_primary_role(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        users = self.repo / "system" / "users.md"
        users.write_text(users.read_text(encoding="utf-8").replace("## Roles\n- operator\n", "## Roles\n- reviewer\n- operator\n", 1), encoding="utf-8")
        log, _ = self._fake_gh()
        result = self._sync()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        calls = log.read_text(encoding="utf-8")
        start = calls.index("--title [APP-0001] Example")
        end = calls.find("issue create", start)
        backlog_create = calls[start:end if end != -1 else len(calls)]
        self.assertIn("role:reviewer", backlog_create)
        self.assertNotIn("role:operator", backlog_create)

    def test_existing_issue_is_edited_and_closed_issue_is_closed(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        stale = {
            "number": 7, "title": "old title", "state": "OPEN",
            "body": "<!-- ainative-key: run:acme:5 -->\nstale", "labels": [{"name": "ai-native"}, {"name": "type:in-flight-run"}],
        }
        log, _ = self._fake_gh([stale])
        result = self._sync()
        calls = log.read_text(encoding="utf-8")
        self.assertIn("issue edit 7 --repo acme-org/work --title [acme #5] Order Preparation", calls)
        self.assertIn("issue close 7 --repo acme-org/work", calls)
        self.assertIn("updated  run:acme:5", result.stdout)
        self.assertIn("closed   run:acme:5", result.stdout)

    def test_item_with_contact_detail_is_skipped(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        path = self.repo / "system" / "application-backlog.md"
        path.write_text(path.read_text(encoding="utf-8").replace("## Title\nExample", "## Title\nCall pat@example.com", 1), encoding="utf-8")
        log, _ = self._fake_gh()
        result = self._sync()
        self.assertIn("SKIP backlog:APP-0001", result.stdout)
        self.assertNotIn("pat@example.com", log.read_text(encoding="utf-8"))

    def test_dates_are_not_mistaken_for_phone_numbers(self) -> None:
        import importlib.util
        spec = importlib.util.spec_from_file_location("sync_github", ROOT / "scripts" / "sync-github.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertFalse(module.contact_detail("Completed: 2026-12-02"))
        self.assertTrue(module.contact_detail("Call 555-123-4567"))

    def test_disabled_work_layer_ignores_a_repo_override(self) -> None:
        populate(self.repo)
        log, _ = self._fake_gh()
        result = self._sync("--repo", "acme-org/work")
        self.assertIn("Disabled", result.stdout)
        self.assertFalse(log.exists())

    def test_sync_never_writes_a_repository_file(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        self._fake_gh()
        before = {p: p.read_bytes() for p in (self.repo / "system").glob("*.md")}
        self._sync()
        self.assertEqual(before, {p: p.read_bytes() for p in (self.repo / "system").glob("*.md")})

    def test_enabled_work_layer_requires_a_repository(self) -> None:
        populate(self.repo)
        path = self.repo / "system" / "work-layer.md"
        path.write_text(path.read_text(encoding="utf-8").replace("## Status\nDisabled", "## Status\nEnabled", 1), encoding="utf-8")
        self.assertIn("an Enabled work layer must name owner/name", run_check(self.repo).stdout)

    def test_work_layer_requires_the_three_issue_types(self) -> None:
        populate(self.repo)
        path = self.repo / "system" / "work-layer.md"
        path.write_text(path.read_text(encoding="utf-8").replace("| Backlog Item | `system/application-backlog.md` | `[APP-NNNN] <Title>` | The status is `Done` or `Cancelled`. |\n", ""), encoding="utf-8")
        self.assertIn("rows must be", run_check(self.repo).stdout)

    def test_work_layer_rejects_the_old_open_issue_type(self) -> None:
        populate(self.repo)
        path = self.repo / "system" / "work-layer.md"
        text = path.read_text(encoding="utf-8")
        old = "| Client Issue | GitHub (system of record), through `scripts/client-issues.py` | `[<slug>] <Kind>: <Area> - <summary>` | `client-issues.py close` posts the Resolution comment. |"
        self.assertIn(old, text)
        path.write_text(text.replace(old, "| Open Issue | `clients/<slug>/open-items.md` `# Open` | `[<slug> #<id>] <Area>` | The row moves to `# Closed`. |", 1), encoding="utf-8")
        self.assertIn("rows must be exactly ['Client Issue', 'In Flight Run', 'Backlog Item']", run_check(self.repo).stdout)

    def test_missing_process_runs_fails(self) -> None:
        populate(self.repo)
        (self.repo / "clients" / "acme" / "process-runs.md").unlink()
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 1)
        self.assertIn("clients/acme/process-runs.md: required client document is missing", result.stdout)

    def test_sync_creates_no_open_issue_with_or_without_open_items(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        for with_open_items in (False, True):
            if with_open_items:
                write(
                    self.repo / "clients" / "acme" / "open-items.md",
                    client_header("Acme", "clients/open-items", 5)
                    + "# Open\n| # | Opened | Area | Issue | Next Step |\n| --- | --- | --- | --- | --- |\n"
                    + "| 9 | 2026-10-22 | Client | Website unknown. | Ask. |\n",
                )
            log, _ = self._fake_gh()
            log.unlink(missing_ok=True)
            result = self._sync()
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            calls = log.read_text(encoding="utf-8")
            self.assertIn("type:in-flight-run", calls)
            self.assertIn("type:backlog-item", calls)
            self.assertNotIn("type:open-issue", calls)
            self.assertNotIn("[acme #9]", calls)
            self.assertNotIn("open:acme", result.stdout)

    def _add_entries(self, block: str, name: str = "setup-client") -> None:
        """Append schedule or trigger lines to a skill's front matter."""
        path = self._skill_path(name)
        text = path.read_text(encoding="utf-8")
        end = text.index("\n---\n", 4)
        path.write_text(text[:end] + "\n" + block.rstrip("\n") + text[end:], encoding="utf-8")

    @staticmethod
    def _entry(kind: str = "schedule", mode: str = "weekly", detail: str = "Weekly", action: str = "Run", owner: str = "operator") -> str:
        key = "cadence" if kind == "schedule" else "event"
        return f"{kind}:\n  - mode: {mode}\n    {key}: {detail}\n    action: {action}\n    owner: {owner}\n"

    def _schedule_task(self, kind: str = "Agent Scheduled", entry: str | None = None) -> str:
        """Make Lead Qualification -> Task 2: Confirm an unattended task of setup-client in mode `weekly`, with its entry."""
        populate(self.repo)
        path = self.repo / "process" / "sales.md"
        old = task(2, "Confirm", "- operator", "Agent On Demand")
        path.write_text(path.read_text(encoding="utf-8").replace(old, task(2, "Confirm", "- operator", kind, "`setup-client` `weekly`"), 1), encoding="utf-8")
        if entry is None:
            entry = self._entry("schedule" if kind == "Agent Scheduled" else "trigger", detail="Weekly" if kind == "Agent Scheduled" else "A transcript is saved for a client call")
        if entry:
            self._add_entries(entry)
        return run_check(self.repo).stdout

    def _log_runs(self, rows: str) -> str:
        path = self.repo / "system" / "proactive-runs.md"
        text = path.read_text(encoding="utf-8")
        header = "# Runs\n| # | Date | Process | Task | Skill | Trigger | Outcome | Proposal |\n| --- | --- | --- | --- | --- | --- | --- | --- |\n"
        path.write_text(text.replace("# Runs\nNone\n", header + rows), encoding="utf-8")
        return run_check(self.repo).stdout

    RUN = "| {n} | {day} | Lead Qualification | Task 2: Confirm | setup-client | weekly schedule | {outcome} | {proposal} |\n"

    def test_triggered_task_with_its_run_entry_passes(self) -> None:
        self.assertIn("0 error(s)", self._schedule_task("Agent Triggered"))

    def test_scheduled_task_without_its_entry_fails(self) -> None:
        out = self._schedule_task(entry="")
        self.assertIn(
            "Task 2: Confirm: an Agent Scheduled task needs a schedule entry in the front matter of 'setup-client' "
            "with mode 'weekly', action Run, and owner 'operator'",
            out,
        )

    def test_triggered_task_with_only_a_schedule_entry_fails(self) -> None:
        out = self._schedule_task("Agent Triggered", self._entry("schedule"))
        self.assertIn("an Agent Triggered task needs a trigger entry", out)
        self.assertIn("has action Run but no Agent Scheduled task names this skill", out)

    def test_run_entry_owner_must_be_the_first_owner_role(self) -> None:
        out = self._schedule_task(entry=self._entry(owner="reviewer"))
        self.assertIn("an Agent Scheduled task needs a schedule entry", out)
        self.assertIn("no Agent Scheduled task names this skill in mode 'weekly' with first Owner Role 'reviewer'", out)

    def test_orphan_run_entry_fails(self) -> None:
        populate(self.repo)
        self._add_entries(self._entry())
        out = run_check(self.repo).stdout
        self.assertIn("ERROR .agents/skills/setup-client/SKILL.md: schedule entry (mode 'weekly') has action Run but no Agent Scheduled task", out)

    def test_run_entry_needs_a_real_mode(self) -> None:
        populate(self.repo)
        self._add_entries(self._entry(mode="None"))
        self.assertIn("a Run entry names a real mode of the skill", run_check(self.repo).stdout)

    def test_orphan_remind_entry_warns_unless_all_users(self) -> None:
        populate(self.repo)
        self._add_entries(self._entry(mode="None", action="Remind", owner="operator"), name="train-me")
        out = run_check(self.repo).stdout
        self.assertIn("WARN  .agents/skills/train-me/SKILL.md: schedule entry (mode 'None') has action Remind but no task names this skill", out)
        self.assertNotIn("ERROR", out)
        path = self._skill_path("train-me")
        path.write_text(path.read_text(encoding="utf-8").replace("    owner: operator\n", "    owner: All users\n"), encoding="utf-8")
        out = run_check(self.repo).stdout
        self.assertNotIn("train-me/SKILL.md: schedule entry", out)

    def test_propose_entry_named_in_a_description_does_not_warn(self) -> None:
        populate(self.repo)
        self._add_entries(self._entry(kind="trigger", mode="None", detail="A file lands in a client folder", action="Propose"), name="train-me")
        self.assertIn("has action Propose but no task names this skill", run_check(self.repo).stdout)
        out = self._edit("process/sales.md", "#### Description\nDo the work.", "#### Description\nApply the branch `train-me` proposed.")
        self.assertNotIn("has action Propose but no task names this skill", out)

    def test_all_users_only_on_remind(self) -> None:
        out = self._schedule_task(entry=self._entry(owner="All users"))
        self.assertIn("owner 'All users' is allowed only with action Remind", out)

    def test_malformed_entries_fail(self) -> None:
        cases = [
            ("schedule:\n  - mode: weekly\n    action: Run\n    cadence: Weekly\n    owner: operator\n", "keys must be mode, cadence, action, owner"),
            (self._entry(detail="Fortnightly"), "cadence 'Fortnightly' is not one of"),
            (self._entry(action="Maybe"), "action 'Maybe' is not one of"),
            (self._entry(owner="nobody"), "owner 'nobody' is not an Active role slug"),
            (self._entry(kind="trigger", detail="New file: in a folder"), "event must be plain text"),
            (self._entry(kind="trigger", detail="'Quoted event'"), "event must be plain text"),
            (self._entry(kind="trigger", detail="Mail from pat@example.com"), "event must be plain text"),
            ("schedule: Weekly\n", "front matter schedule must be empty"),
            ("schedule:\n  mode: weekly\n", "malformed schedule entry line"),
            ("notes:\n  - something\n", "is outside a schedule or trigger list"),
        ]
        populate(self.repo)
        original = self._skill_path("train-me").read_text(encoding="utf-8")
        for block, message in cases:
            with self.subTest(message=message):
                self._skill_path("train-me").write_text(original, encoding="utf-8")
                self._add_entries(block, name="train-me")
                out = run_check(self.repo).stdout
                self.assertIn(message, out)
                self.assertIn("ERROR .agents/skills/train-me/SKILL.md", out)

    def test_nested_front_matter_keeps_top_level_keys_and_skill_loading(self) -> None:
        out = self._schedule_task()
        self.assertNotIn("front matter roles", out)
        self.assertNotIn("front matter name", out)
        import importlib.util
        import sys as _sys
        _sys.path.insert(0, str(ROOT / "scripts"))
        spec = importlib.util.spec_from_file_location("setup_scripts", ROOT / "scripts" / "setup-scripts.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.ROOT = self.repo
        module.SKILLS_SRC = self.repo / ".agents" / "skills"
        names, problems = module.discover_skills()
        self.assertIn("setup-client", names)
        self.assertEqual(problems, [])

    def test_valid_run_rows_pass(self) -> None:
        self._schedule_task()
        out = self._log_runs(
            self.RUN.format(n=1, day="2026-12-01", outcome="Completed", proposal="010145b")
            + self.RUN.format(n=2, day="2026-12-02", outcome="Failed", proposal="None")
        )
        self.assertNotIn("ERROR", out)

    def test_run_for_an_on_demand_task_fails(self) -> None:
        populate(self.repo)
        out = self._log_runs(self.RUN.format(n=1, day="2026-12-01", outcome="Completed", proposal="010145b"))
        self.assertIn("is not an Agent Scheduled or Agent Triggered task", out)

    def test_completed_run_needs_a_commit_hash(self) -> None:
        self._schedule_task()
        for proposal in ("None", "proactive/setup-client", "abc"):
            with self.subTest(proposal=proposal):
                path = self.repo / "system" / "proactive-runs.md"
                path.write_text(path.read_text(encoding="utf-8").split("# Runs")[0] + "# Runs\nNone\n", encoding="utf-8")
                out = self._log_runs(self.RUN.format(n=1, day="2026-12-01", outcome="Completed", proposal=proposal))
                self.assertIn("a Completed run's Proposal is the hash of the commit it started from", out)

    def test_failed_run_has_no_proposal(self) -> None:
        self._schedule_task()
        out = self._log_runs(self.RUN.format(n=1, day="2026-12-01", outcome="Failed", proposal="010145b"))
        self.assertIn("a Failed run's Proposal is None", out)

    def test_retired_outcome_only_on_historic_stage_rows(self) -> None:
        self._schedule_task()
        out = self._log_runs(self.RUN.format(n=1, day="2026-12-01", outcome="Proposed", proposal="branch-1"))
        self.assertIn("Outcome 'Proposed' is not Completed or Failed (retired", out)
        path = self.repo / "system" / "proactive-runs.md"
        path.write_text(path.read_text(encoding="utf-8").split("# Runs")[0] + "# Runs\nNone\n", encoding="utf-8")
        historic = "| 1 | 2026-11-01 | Lead Qualification | Stage 2: Confirm | setup-client | weekly schedule | Accepted | branch-1 |\n"
        out = self._log_runs(historic)
        self.assertNotIn("ERROR", out)

    def test_historic_stage_row_still_rejects_an_email(self) -> None:
        self._schedule_task()
        row = "| 1 | 2026-11-01 | Lead Qualification | Stage 2: Confirm | setup-client | asked by pat@example.com | Proposed | branch-1 |\n"
        self.assertIn("must not hold a credential or an email address", self._log_runs(row))

    def test_run_row_rejects_an_email_in_the_trigger(self) -> None:
        self._schedule_task()
        row = "| 1 | 2026-12-01 | Lead Qualification | Task 2: Confirm | setup-client | asked by pat@example.com | Completed | 010145b |\n"
        self.assertIn("must not hold a credential or an email address", self._log_runs(row))

    def test_tasks_view_prints_every_task(self) -> None:
        self._schedule_task()
        result = run_check(self.repo, "--tasks")
        self.assertEqual(result.returncode, 0, result.stdout)
        lines = result.stdout.splitlines()
        self.assertIn("process/sales.md | Lead Qualification | Task 1: Qualify | Agent Interactive | operator | setup-client | —", lines)
        self.assertIn("process/sales.md | Lead Qualification | Task 2: Confirm | Agent Scheduled | operator | setup-client weekly | schedule Weekly Run (operator)", lines)
        self.assertIn("process/sales.md | Order Preparation | Task 1: Draft | Agent Interactive | operator, reviewer | setup-client | —", lines)
        self.assertIn(
            "process/management.md | Billing Review | Task 1: Prepare Billing Review | Agent Interactive | customer-success-manager | "
            "management-review-billing review | schedule Monthly Remind (customer-success-manager)",
            lines,
        )
        self.assertFalse(any(line.startswith(("ERROR", "WARN")) for line in lines))
        shutil.rmtree(self.repo / "process")
        self.assertEqual(run_check(self.repo, "--tasks").returncode, 1)

    def test_tasks_view_shows_code(self) -> None:
        self._set_task("Agent On Demand", "Code", "None", "`scripts/check.py --tasks`")
        self.assertIn("| Task 2: Confirm | Code | operator | scripts/check.py --tasks | —", run_check(self.repo, "--tasks").stdout)

    def _log_reviews(self, reviews: str, dispositions: str) -> str:
        path = self.repo / "system" / "source-backlog-reviews.md"
        text = path.read_text(encoding="utf-8")
        if reviews:
            header = "# Reviews\n| # | Date | Application | Rows Read | Rows Offered | Rows Unparsed |\n| --- | --- | --- | --- | --- | --- |\n"
            text = text.replace("# Reviews\nNone\n", header + reviews)
        if dispositions:
            header = (
                "# Dispositions\n| Review | Application | Source Heading | Source Status | Fingerprint | Verdict | Reference |\n"
                "| --- | --- | --- | --- | --- | --- | --- |\n"
            )
            text = text.replace("# Dispositions\nNone\n", header + dispositions)
        path.write_text(text, encoding="utf-8")
        return run_check(self.repo).stdout

    REVIEW = "| 1 | 2026-12-09 | maintenance | 4 | 4 | 0 |\n"
    DISPOSITION = "| {review} | {app} | {heading} | Done | {prints} | {verdict} | {reference} |\n"

    def _disposition(self, verdict: str, reference: str, review: str = "1", app: str = "maintenance", prints: str = "0123456789ab", heading: str = "APP-0007") -> str:
        return self.DISPOSITION.format(review=review, app=app, heading=heading, prints=prints, verdict=verdict, reference=reference)

    def test_valid_source_backlog_reviews_pass(self) -> None:
        rows = (
            self._disposition("Adopt", "APP-0001", heading="APP-0001")
            + self._disposition("Not Applicable", "—", heading="APP-0002")
            + self._disposition("Already Covered", "scripts/check.py", heading="APP-0003")
            + self._disposition("Defer", "—", heading="APP-0004")
        )
        self.assertNotIn("ERROR system/source-backlog-reviews.md", self._log_reviews(self.REVIEW, rows))

    def test_source_disposition_rejects_unknown_verdict(self) -> None:
        self.assertIn("is not a source verdict", self._log_reviews(self.REVIEW, self._disposition("Maybe", "—")))

    def test_source_adopt_must_name_an_existing_backlog_heading(self) -> None:
        self.assertIn("an Adopt Reference must be a heading", self._log_reviews(self.REVIEW, self._disposition("Adopt", "APP-9999")))

    def test_source_already_covered_needs_a_reference(self) -> None:
        self.assertIn("must name what covers the row", self._log_reviews(self.REVIEW, self._disposition("Already Covered", "—")))

    def test_source_defer_reference_must_be_a_dash(self) -> None:
        self.assertIn("a Defer Reference must be —", self._log_reviews(self.REVIEW, self._disposition("Defer", "APP-0001")))

    def test_source_disposition_needs_an_existing_review(self) -> None:
        self.assertIn("is not a # Reviews row", self._log_reviews(self.REVIEW, self._disposition("Defer", "—", review="2")))

    def test_source_disposition_application_matches_its_review(self) -> None:
        self.assertIn("differs from Review 1", self._log_reviews(self.REVIEW, self._disposition("Defer", "—", app="other")))

    def test_source_disposition_rejects_a_bad_fingerprint(self) -> None:
        self.assertIn("12 lowercase hexadecimal", self._log_reviews(self.REVIEW, self._disposition("Defer", "—", prints="XYZ")))

    def test_source_backlog_reviews_reject_an_email(self) -> None:
        out = self._log_reviews(self.REVIEW, self._disposition("Already Covered", "asked pat@example.com"))
        self.assertIn("must not hold a credential or an email address", out)

    def test_source_review_number_is_unique(self) -> None:
        self.assertIn("is duplicate or not a positive integer", self._log_reviews(self.REVIEW + self.REVIEW, ""))

    def test_source_heading_appears_once_per_review(self) -> None:
        row = self._disposition("Defer", "—")
        self.assertIn("appears twice in Review 1", self._log_reviews(self.REVIEW, row + row))

    def test_source_review_application_has_no_path(self) -> None:
        out = self._log_reviews("| 1 | 2026-12-09 | /Users/someone/app | 1 | 1 | 0 |\n", "")
        self.assertIn("short name with no '/'", out)

    SOURCE = (
        "---\ntitle: Application Backlog\n---\n\n"
        "# APP-0001\n## Title\nFirst\n\n## Status\nDone\n\n## Request\n```\n# not a heading\n```\n\n"
        "# APP-0002\n## Title\nSecond\n\n## Status\nProposed\n\n"
        "# APP-0003\n## Title\nThird\n\n## Status\nDone\n\n"
        "# APP-0004\n## Title\nNo status here\n\n"
    )

    def _source(self, text: str | None = None) -> Path:
        path = Path(self.temp.name) / "other" / "system" / "application-backlog.md"
        write(path, text if text is not None else self.SOURCE)
        return path

    def _read_source(self, path: Path, application: str = "maintenance") -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["python3", str(ROOT / "scripts" / "source-backlog.py"), "--root", str(self.repo), "--source", str(path), "--application", application],
            text=True, capture_output=True, check=False,
        )

    @staticmethod
    def _states(out: str) -> dict[str, tuple[str, str, str]]:
        found = {}
        for line in out.splitlines():
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) == 5 and cells[0].startswith("APP-"):
                found[cells[0]] = (cells[1], cells[2], cells[3])
        return found

    def test_source_backlog_reports_new_rows_and_unparsed_without_writing(self) -> None:
        import hashlib
        path = self._source()
        before = path.read_bytes()
        result = self._read_source(path)
        self.assertEqual(result.returncode, 0, result.stdout)
        states = self._states(result.stdout)
        self.assertEqual(sorted(states), ["APP-0001", "APP-0002", "APP-0003"])
        self.assertTrue(all(state == "New" for _, _, state in states.values()))
        row = "# APP-0001\n## Title\nFirst\n\n## Status\nDone\n\n## Request\n```\n# not a heading\n```"
        self.assertEqual(states["APP-0001"][1], hashlib.sha256(row.encode("utf-8")).hexdigest()[:12])
        self.assertIn("UNPARSED APP-0004", result.stdout)
        self.assertIn("Rows Read: 3  Rows Offered: 3  Rows Unparsed: 1", result.stdout)
        self.assertEqual(path.read_bytes(), before)

    def test_source_backlog_offers_only_deferred_and_changed_rows_after_review(self) -> None:
        path = self._source()
        states = self._states(self._read_source(path).stdout)
        rows = (
            self._disposition("Adopt", "APP-0001", heading="APP-0001", prints=states["APP-0001"][1])
            + self.DISPOSITION.format(review="1", app="maintenance", heading="APP-0002", prints=states["APP-0002"][1], verdict="Defer", reference="—").replace("| Done |", "| Proposed |")
            + self._disposition("Not Applicable", "—", heading="APP-0003", prints=states["APP-0003"][1])
        )
        self.assertNotIn("ERROR system/source-backlog-reviews.md", self._log_reviews("| 1 | 2026-12-09 | maintenance | 3 | 3 | 1 |\n", rows))
        again = self._read_source(path)
        self.assertEqual({k: v[2] for k, v in self._states(again.stdout).items()}, {"APP-0001": "Unchanged", "APP-0002": "Deferred", "APP-0003": "Unchanged"})
        self.assertIn("Rows Offered: 1", again.stdout)
        self._source(self.SOURCE.replace("Third", "Third, revised"))
        self.assertEqual(self._states(self._read_source(path).stdout)["APP-0003"][2], "Changed")
        self.assertEqual(self._states(self._read_source(path, "another").stdout)["APP-0001"][2], "New")

    def test_source_backlog_refuses_this_repositorys_own_backlog(self) -> None:
        result = self._read_source(self.repo / "system" / "application-backlog.md")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("this repository's own backlog", result.stdout)

    def test_source_backlog_reports_an_unreadable_path(self) -> None:
        result = self._read_source(Path(self.temp.name) / "missing.md")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("cannot read the source backlog", result.stdout)

    def _proactive(self) -> str:
        return subprocess.run(
            ["python3", str(ROOT / "scripts" / "proactive-runs.py"), "--root", str(self.repo)],
            text=True, capture_output=True, check=False,
        ).stdout

    def test_proactive_runs_lists_scheduled_tasks_and_recent_runs(self) -> None:
        self._schedule_task()
        rows = "".join(self.RUN.format(n=n, day=f"2026-12-0{n}", outcome="Completed", proposal="010145b") for n in range(1, 8))
        self._log_runs(rows)
        out = self._proactive()
        self.assertIn(
            "Lead Qualification / Task 2: Confirm (Agent Scheduled; owner operator; skill setup-client weekly; schedule Weekly)", out
        )
        self.assertIn("#7 2026-12-07 Completed 010145b", out)
        self.assertIn("#3 2026-12-03 Completed", out)
        self.assertNotIn("#2 2026-12-02", out)  # only the last 5 runs
        self.assertNotIn("ligible", out)  # no eligibility verdict

    def test_proactive_runs_without_unattended_tasks(self) -> None:
        populate(self.repo)
        self.assertIn("No Agent Scheduled or Agent Triggered task is defined in process/.", self._proactive())

    def test_backlog_dependency_cycle_fails(self) -> None:
        populate(self.repo)
        write(
            self.repo / "system" / "application-backlog.md",
            backlog_file(
                backlog_row("APP-0001", "Proposed", dependencies="- APP-0002"),
                backlog_row("APP-0002", "Proposed", dependencies="- APP-0001"),
            ),
        )
        result = run_check(self.repo)
        self.assertIn("cycle", result.stdout)

    def test_backlog_request_missing_subsection_fails(self) -> None:
        populate(self.repo)
        request = BACKLOG_REQUEST.replace("### Constraints\nNone\n", "")
        write(self.repo / "system" / "application-backlog.md", backlog_file(backlog_row("APP-0001", "Proposed", request)))
        result = run_check(self.repo)
        self.assertIn("## Request", result.stdout)
        self.assertNotEqual(result.returncode, 0)

    def test_backlog_required_request_subsection_cannot_be_none(self) -> None:
        populate(self.repo)
        request = BACKLOG_REQUEST.replace("### Desired Outcome\nIt works and can be checked.\n", "### Desired Outcome\nNone\n")
        write(self.repo / "system" / "application-backlog.md", backlog_file(backlog_row("APP-0001", "Proposed", request)))
        result = run_check(self.repo)
        self.assertIn("### Desired Outcome: required and cannot be None", result.stdout)

    def test_backlog_ready_item_with_open_points_fails(self) -> None:
        populate(self.repo)
        request = BACKLOG_REQUEST.replace("### Open Points\nNone\n", "### Open Points\n- Who owns it?\n")
        write(self.repo / "system" / "application-backlog.md", backlog_file(backlog_row("APP-0001", "Ready", request)))
        result = run_check(self.repo)
        self.assertIn("### Open Points: must be None once status is Ready", result.stdout)

    def test_stale_inventory_link_fails(self) -> None:
        readme = self.repo / "formats" / "README.md"
        readme.write_text(
            readme.read_text(encoding="utf-8") + "\n| [`missing.md`](missing.md) | Nothing | System header | repository |\n",
            encoding="utf-8",
        )
        result = run_check(self.repo)
        self.assertIn("missing.md", result.stdout)
        self.assertIn("not on disk", result.stdout)

    def test_renamed_skill_reference_fails(self) -> None:
        path = self.repo / "process" / "sample-workflow.md"
        path.write_text("# Lifecycle Stage: sample-workflow (version 1)\n\n`create-application`\n", encoding="utf-8")
        result = run_check(self.repo)
        self.assertIn("create-application", result.stdout)

    def test_flat_format_path_fails(self) -> None:
        path = self.repo / "process" / "README.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nSee formats/client.md.\n", encoding="utf-8")
        result = run_check(self.repo)
        self.assertIn("stale flat format path", result.stdout)

    def test_staged_attribution_fails(self) -> None:
        populate(self.repo)
        git = ["git", "-c", "user.email=operator@example.com", "-c", "user.name=Operator"]
        subprocess.run([*git, "init"], cwd=self.repo, check=True, capture_output=True)
        subprocess.run([*git, "add", "."], cwd=self.repo, check=True, capture_output=True)
        subprocess.run([*git, "commit", "-m", "initial"], cwd=self.repo, check=True, capture_output=True)
        target = self.repo / "system" / "users.md"
        target.write_text(target.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        subprocess.run([*git, "add", "system/users.md"], cwd=self.repo, check=True, capture_output=True)
        result = run_check(self.repo, "--staged")
        self.assertIn("updated/updated_by did not change", result.stdout)

    def test_removed_handoff_flag_is_not_special(self) -> None:
        populate(self.repo)
        result = run_check(self.repo, "--handoff", "x.md")
        self.assertNotIn("handoff", result.stdout.lower())

    def test_entitlements_section_is_rejected(self) -> None:
        populate(self.repo)
        path = self.repo / "clients" / "acme" / "client.md"
        path.write_text(path.read_text(encoding="utf-8").replace("# Notes", "# Entitlements\nNone\n\n# Notes"), encoding="utf-8")
        result = run_check(self.repo)
        self.assertIn("# sections must be", result.stdout)

    def _add_product(self, body: str = PRODUCT_BODY, slug: str = "managed-onboarding", name: str = "Managed Onboarding", folder: str = "system/products") -> Path:
        path = self.repo / folder / f"{slug}.md"
        write(path, system_header(name, "system/product", fmt_version("system/product")) + body)
        if folder == "system/products":
            readme = self.repo / "system" / "products" / "README.md"
            readme.write_text(readme.read_text(encoding="utf-8").replace("| `None` | — |", f"| [`{slug}.md`]({slug}.md) | {name} |"), encoding="utf-8")
        return path

    def _contracted(self, body: str = CONTRACTED_BODY, pdfs: tuple[str, ...] = (FIRST_PDF, CHANGE_PDF)) -> Path:
        folder = self.repo / "clients" / "acme"
        for name in pdfs:
            (folder / "order-forms").mkdir(parents=True, exist_ok=True)
            (folder / "order-forms" / name).write_bytes(b"%PDF-1.4 signed " + name.encode())
        path = folder / "contracted-products.md"
        write(path, client_header("Acme — Contracted Products", "clients/contracted-products", fmt_version("clients/contracted-products")) + body)
        return path

    def test_catalog_is_optional_and_validated(self) -> None:
        populate(self.repo)
        self.assertEqual(run_check(self.repo).returncode, 0)
        path = self._add_product()
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 0, result.stdout)
        path.write_text(path.read_text(encoding="utf-8").replace("| Weekly |", "| Fortnightly |"), encoding="utf-8")
        self.assertIn("'Fortnightly' is not a frequency", run_check(self.repo).stdout)

    PRICE_GATE = (
        "## Price Options\n| Label | Price |\n| --- | --- |\n| Annual prepay | 1350.00 USD Monthly |\n\n"
        "## Price Floor\n1200.00 USD Monthly\n\n## Floor Approver\nsales"
    )
    NO_PRICE_GATE = "## Price Options\nNone\n\n## Price Floor\nNone\n\n## Floor Approver\nNone"

    def _price_gate_errors(self, *changes: tuple[str, str]) -> str:
        """Add a product with options and a floor, apply the changes to its body, and return check.py's output."""
        populate(self.repo)
        body = PRODUCT_BODY.replace(self.NO_PRICE_GATE, self.PRICE_GATE)
        for old, new in changes:
            self.assertIn(old, body)
            body = body.replace(old, new)
        self._add_product(body)
        return run_check(self.repo).stdout

    def test_price_options_and_floor_pass(self) -> None:
        populate(self.repo)
        self._add_product(PRODUCT_BODY.replace(self.NO_PRICE_GATE, self.PRICE_GATE))
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("## Price", result.stdout)
        self.assertNotIn("## Floor Approver", result.stdout)

    def test_price_option_below_the_floor_is_an_error(self) -> None:
        out = self._price_gate_errors(("| Annual prepay | 1350.00 USD Monthly |", "| Annual prepay | 1199.99 USD Monthly |"))
        self.assertIn("## Price Floor: option 'Annual prepay' (1199.99 USD Monthly) is below the floor '1200.00 USD Monthly'", out)

    def test_price_option_at_the_floor_passes(self) -> None:
        out = self._price_gate_errors(("| Annual prepay | 1350.00 USD Monthly |", "| Annual prepay | 1200.00 USD Monthly |"))
        self.assertNotIn("below the floor", out)

    def test_price_currency_mismatch_is_an_error(self) -> None:
        out = self._price_gate_errors(("| Annual prepay | 1350.00 USD Monthly |", "| Annual prepay | 1350.00 EUR Monthly |"))
        self.assertIn("## Price Floor: the options, the floor, and the Standard Price must share one currency and Frequency, got EUR Monthly, USD Monthly", out)

    def test_price_frequency_mismatch_is_an_error(self) -> None:
        out = self._price_gate_errors(("## Price Floor\n1200.00 USD Monthly", "## Price Floor\n1200.00 USD Annual"))
        self.assertIn("must share one currency and Frequency, got USD Annual, USD Monthly", out)

    def test_price_floor_without_an_approver_is_an_error(self) -> None:
        out = self._price_gate_errors(("## Floor Approver\nsales", "## Floor Approver\nNone"))
        self.assertIn("## Floor Approver: is required when there is a Price Floor", out)

    def test_floor_approver_without_a_floor_is_an_error(self) -> None:
        out = self._price_gate_errors(("## Price Floor\n1200.00 USD Monthly", "## Price Floor\nNone"))
        self.assertIn("## Floor Approver: 'sales' must be None when there is no Price Floor", out)

    def test_floor_approver_that_is_retired_is_an_error(self) -> None:
        populate(self.repo)
        roles = self.repo / "system" / "user-roles.md"
        roles.write_text(roles.read_text(encoding="utf-8") + "\n# pricing-desk\n## Display Name\nPricing Desk\n## Purpose\nFixture role.\n## Core Tasks\nFixture work.\n## Processes\nNone\n## Status\nRetired\n", encoding="utf-8")
        self._add_product(PRODUCT_BODY.replace(self.NO_PRICE_GATE, self.PRICE_GATE.replace("## Floor Approver\nsales", "## Floor Approver\npricing-desk")))
        self.assertIn("## Floor Approver: 'pricing-desk' is not an Active role in system/user-roles.md", run_check(self.repo).stdout)

    def test_floor_approver_that_is_unknown_is_an_error(self) -> None:
        out = self._price_gate_errors(("## Floor Approver\nsales", "## Floor Approver\ncfo"))
        self.assertIn("## Floor Approver: 'cfo' is not an Active role in system/user-roles.md", out)

    def test_standard_price_below_the_floor_is_an_error(self) -> None:
        out = self._price_gate_errors(("## Standard Price\n1500.00 USD Monthly", "## Standard Price\n1000.00 USD Monthly"))
        self.assertIn("## Price Floor: Standard Price (1000.00 USD Monthly) is below the floor '1200.00 USD Monthly'", out)

    def test_placeholder_standard_price_is_not_compared_to_the_floor(self) -> None:
        out = self._price_gate_errors(("## Standard Price\n1500.00 USD Monthly", "## Standard Price\n1000.00 EUR Monthly (placeholder)"))
        self.assertNotIn("below the floor", out)
        self.assertNotIn("must share one currency", out)

    def test_duplicate_price_option_label_is_an_error(self) -> None:
        out = self._price_gate_errors(("| Annual prepay | 1350.00 USD Monthly |", "| Annual prepay | 1350.00 USD Monthly |\n| Annual prepay | 1400.00 USD Monthly |"))
        self.assertIn("## Price Options: Label 'Annual prepay' must be present and unique", out)

    def test_placeholder_on_a_price_option_or_floor_is_an_error(self) -> None:
        out = self._price_gate_errors(
            ("| Annual prepay | 1350.00 USD Monthly |", "| Annual prepay | 1350.00 USD Monthly (placeholder) |"),
            ("## Price Floor\n1200.00 USD Monthly", "## Price Floor\n1200.00 USD Monthly (placeholder)"),
        )
        self.assertIn("## Price Options: Annual prepay: '1350.00 USD Monthly (placeholder)' must be '<amount> <CODE> <Frequency>' with no placeholder", out)
        self.assertIn("## Price Floor: '1200.00 USD Monthly (placeholder)' must be '<amount> <CODE> <Frequency>' with no placeholder", out)

    def test_escaped_pipe_in_a_price_option_label_is_still_an_error(self) -> None:
        out = self._price_gate_errors(("| Annual prepay | 1350.00 USD Monthly |", "| Annual \\| prepay | 1350.00 USD Monthly |"))
        self.assertIn("## Price Options: Label 'Annual | prepay' must not hold a pipe", out)
        self.assertNotIn("malformed row", out)

    def test_split_table_row_honours_escaped_pipes(self) -> None:
        check = load_check()
        self.assertEqual(check.split_table_row("| a \\| b | c |"), ["a | b", "c"])
        self.assertEqual(check.split_table_row("| a | b |"), ["a", "b"])
        self.assertEqual(check.split_table_row("| a | ends \\| |"), ["a", "ends |"])

    def test_unescaped_extra_pipe_is_still_a_malformed_row(self) -> None:
        check = load_check()
        findings: list[str] = []
        rows = check.parse_table("| A | B |\n| --- | --- |\n| x | y | z |", ["A", "B"], findings, "t")
        self.assertEqual(rows, [])
        self.assertTrue(any("malformed row" in f for f in findings))

    def test_escaped_pipe_keeps_the_column_count(self) -> None:
        check = load_check()
        findings: list[str] = []
        rows = check.parse_table("| A | B |\n| --- | --- |\n| x \\| y | z |", ["A", "B"], findings, "t")
        self.assertEqual(rows, [["x | y", "z"]])
        self.assertEqual(findings, [])

    def test_malformed_price_option_is_an_error(self) -> None:
        out = self._price_gate_errors(("| Annual prepay | 1350.00 USD Monthly |", "| Annual prepay | 1,350 USD Monthly |"))
        self.assertIn("## Price Options: Annual prepay: '1,350 USD Monthly' must be", out)

    DISCOUNTS = "## Default Discounts\n| Condition | Discount |\n| --- | --- |\n| Term of at least 12 months | 10% |\n| Term of at least 24 months | 15% |"
    INCLUDED_PRICE = "## Standard Price\n0.00 USD Monthly"

    def test_default_discounts_pass_and_are_validated(self) -> None:
        out = self._price_gate_errors(("## Default Discounts\nNone", self.DISCOUNTS))
        self.assertNotIn("## Default Discounts", out)
        self.assertNotIn("ERROR", out)
        for bad, message in (
            ("| Term of at least 12 months | 10% |", None),
            ("| Term of at least 0 months | 10% |", "Condition 'Term of at least 0 months' must be 'Term of at least <N> months'"),
            ("| Minimum spend of 5000 | 10% |", "Condition 'Minimum spend of 5000' must be 'Term of at least <N> months'"),
            ("| Term of at least 12 months | 10.5% |", "Discount '10.5%' must be a whole-number percentage from 1% to 99%"),
            ("| Term of at least 12 months | 100% |", "Discount '100%' must be a whole-number percentage from 1% to 99%"),
            ("| Term of at least 12 months | 150 USD |", "Discount '150 USD' must be a whole-number percentage"),
            ("| Term of at least 24 months | 10% |", "Condition 'Term of at least 24 months' is listed more than once"),
        ):
            out = self._price_gate_errors(("## Default Discounts\nNone", self.DISCOUNTS.replace("| Term of at least 12 months | 10% |", bad)))
            if message:
                self.assertIn(f"## Default Discounts: {message}", out)
            (self.repo / "system" / "products" / "managed-onboarding.md").unlink()
            readme = self.repo / "system" / "products" / "README.md"
            readme.write_text(readme.read_text(encoding="utf-8").replace("| [`managed-onboarding.md`](managed-onboarding.md) | Managed Onboarding |", "| `None` | — |"), encoding="utf-8")

    def test_default_discounts_need_a_standard_price(self) -> None:
        populate(self.repo)
        self._add_product(PRODUCT_BODY.replace("## Standard Price\n1500.00 USD Monthly", "## Standard Price\nNone").replace("## Default Discounts\nNone", self.DISCOUNTS))
        self.assertIn("## Default Discounts: must be None when the Standard Price is None", run_check(self.repo).stdout)

    def test_included_product_passes(self) -> None:
        populate(self.repo)
        self._add_product(PRODUCT_BODY.replace("## Standard Price\n1500.00 USD Monthly", self.INCLUDED_PRICE))
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("## Standard Price", result.stdout)

    def test_included_product_carries_no_price_gate_or_discount(self) -> None:
        populate(self.repo)
        body = PRODUCT_BODY.replace(self.NO_PRICE_GATE, self.PRICE_GATE).replace("## Default Discounts\nNone", self.DISCOUNTS)
        self._add_product(body.replace("## Standard Price\n1500.00 USD Monthly", self.INCLUDED_PRICE + " (placeholder)"))
        out = run_check(self.repo).stdout
        self.assertIn("## Standard Price: 0.00 marks an included product and cannot be a placeholder", out)
        for field in ("Price Options", "Price Floor", "Floor Approver", "Default Discounts"):
            self.assertIn(f"## {field}: must be None on an included product (Standard Price 0.00)", out)

    def test_zero_price_option_or_floor_is_an_error(self) -> None:
        out = self._price_gate_errors(
            ("| Annual prepay | 1350.00 USD Monthly |", "| Annual prepay | 0.00 USD Monthly |"),
            ("## Price Floor\n1200.00 USD Monthly", "## Price Floor\n0.00 USD Monthly"),
        )
        self.assertIn("## Price Options: Annual prepay: '0.00 USD Monthly' must not be 0.00; only an included product's Standard Price is 0.00", out)
        self.assertIn("## Price Floor: '0.00 USD Monthly' must not be 0.00", out)

    FLEXIBLE = ("## Convenience Exit Flexibility\nNo", "## Convenience Exit Flexibility\nYes")

    def test_flexibility_product_passes(self) -> None:
        out = self._price_gate_errors(self.FLEXIBLE)
        self.assertNotIn("ERROR", out)
        self.assertNotIn("Convenience Exit", out)

    def test_flexibility_mark_is_yes_or_no(self) -> None:
        out = self._price_gate_errors(("## Convenience Exit Flexibility\nNo", "## Convenience Exit Flexibility\nMaybe"))
        self.assertIn("## Convenience Exit Flexibility: 'Maybe' must be Yes or No", out)

    def test_flexibility_product_needs_a_set_price_a_floor_and_no_discounts(self) -> None:
        populate(self.repo)
        body = PRODUCT_BODY.replace(*self.FLEXIBLE).replace("## Default Discounts\nNone", self.DISCOUNTS)
        self._add_product(body.replace("## Standard Price\n1500.00 USD Monthly", "## Standard Price\n1500.00 USD Monthly (placeholder)"))
        out = run_check(self.repo).stdout
        self.assertIn("## Standard Price: the convenience exit flexibility product needs a set Standard Price that is not a placeholder or 0.00", out)
        self.assertIn("## Price Floor: is required on the convenience exit flexibility product", out)
        self.assertIn("## Default Discounts: must be None on the convenience exit flexibility product", out)
        for price in ("None", "0.00 USD Monthly"):
            self._add_product(PRODUCT_BODY.replace(*self.FLEXIBLE).replace("## Standard Price\n1500.00 USD Monthly", f"## Standard Price\n{price}"))
            self.assertIn("the convenience exit flexibility product needs a set Standard Price", run_check(self.repo).stdout)

    def test_at_most_one_active_flexibility_product(self) -> None:
        body = PRODUCT_BODY.replace(self.NO_PRICE_GATE, self.PRICE_GATE).replace(*self.FLEXIBLE)
        populate(self.repo)
        self._add_product(body)
        archived = body.replace("## Slug\nmanaged-onboarding", "## Slug\nold-flexibility")
        self._add_product(archived, "old-flexibility", "Old Flexibility", "archive/products")
        result = run_check(self.repo)
        self.assertNotIn("at most one product", result.stdout)
        self._add_product(body.replace("## Slug\nmanaged-onboarding", "## Slug\nexit-flexibility"), "exit-flexibility", "Exit Flexibility")
        readme = self.repo / "system" / "products" / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8").replace("| Managed Onboarding |\n", "| Managed Onboarding |\n| [`exit-flexibility.md`](exit-flexibility.md) | Exit Flexibility |\n"), encoding="utf-8")
        out = run_check(self.repo).stdout
        self.assertIn("at most one product may have ## Convenience Exit Flexibility Yes, got system/products/exit-flexibility.md, system/products/managed-onboarding.md", out)

    DISCOUNT_ROW = "| Managed Onboarding | Default discount: Term of at least 12 months | 2 | — | per month | -150.00 USD | Monthly | 2026-11-01 | Starts | 2027-10-31 | Auto-Renew | 30 | 2026-11-01-change-order.pdf | None |"
    LINE_IN_FORCE = "| Managed Onboarding | Guided onboarding, weekly check-ins. | 2 | 4 | per month | 1500.00 USD | Monthly | 2026-11-01 | Starts | 2027-10-31 | Auto-Renew | 30 | 2026-11-01-change-order.pdf | None |"

    def _contracted_with(self, *rows: str) -> str:
        self.assertIn(self.LINE_IN_FORCE, CONTRACTED_BODY)
        self._contracted(CONTRACTED_BODY.replace(self.LINE_IN_FORCE, "\n".join((self.LINE_IN_FORCE,) + rows)))
        return run_check(self.repo).stdout

    def test_default_discount_row_passes(self) -> None:
        populate(self.repo)
        self._add_product()
        out = self._contracted_with(self.DISCOUNT_ROW)
        self.assertNotIn("ERROR", out)

    def test_default_discount_row_failures(self) -> None:
        populate(self.repo)
        self._add_product()
        label = "# Contracted Products: 'Managed Onboarding'"
        for old, new, message in (
            ("| -150.00 USD |", "| 150.00 USD |", f"{label} default discount Unit Price must be '-<amount> <CODE>' or None"),
            ("Term of at least 12 months", "Annual prepay", f"{label} default discount Specification 'Default discount: Annual prepay' must be"),
            ("| Managed Onboarding | Default", "| None | Default", "# Contracted Products: 'None' a default discount row must name its product"),
        ):
            self.assertIn(message, self._contracted_with(self.DISCOUNT_ROW.replace(old, new)))
        out = self._contracted_with(self.LINE_IN_FORCE.replace("| 1500.00 USD |", "| -1500.00 USD |"))
        self.assertIn(f"{label} a negative Unit Price is allowed only on a default discount row", out)

    def test_zero_unit_price_only_on_an_included_product(self) -> None:
        populate(self.repo)
        self._add_product()
        zero = self.LINE_IN_FORCE.replace("| 1500.00 USD |", "| 0.00 USD |")
        path = self._contracted(CONTRACTED_BODY.replace(self.LINE_IN_FORCE, zero))
        self.assertIn("# Contracted Products: 'Managed Onboarding' Unit Price '0.00 USD' is allowed only on an included product (Standard Price 0.00)", run_check(self.repo).stdout)
        product = self.repo / "system" / "products" / "managed-onboarding.md"
        product.write_text(product.read_text(encoding="utf-8").replace("## Standard Price\n1500.00 USD Monthly", self.INCLUDED_PRICE), encoding="utf-8")
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 0, result.stdout)
        (self.repo / "archive" / "products").mkdir(parents=True, exist_ok=True)
        product.rename(self.repo / "archive" / "products" / "managed-onboarding.md")
        readme = self.repo / "system" / "products" / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8").replace("| [`managed-onboarding.md`](managed-onboarding.md) | Managed Onboarding |", "| `None` | — |"), encoding="utf-8")
        self.assertNotIn("is allowed only on an included product", run_check(self.repo).stdout)
        self.assertTrue(path.is_file())

    def test_bills_from_values(self) -> None:
        populate(self.repo)
        self._add_product()
        for good in ("On Confirmation", "2026-12-01"):
            self.assertNotIn("Bills From", self._contracted_with(self.LINE_IN_FORCE.replace("| 2026-11-01 | Starts |", f"| 2026-11-01 | {good} |").replace("Guided onboarding, weekly", "Second line, weekly")))
        for bad in ("Later", "2026-13-01", "None"):
            out = self._contracted_with(self.LINE_IN_FORCE.replace("| 2026-11-01 | Starts |", f"| 2026-11-01 | {bad} |"))
            self.assertIn(f"Bills From {bad!r} must be Starts, On Confirmation, or YYYY-MM-DD", out)

    INTERNAL_BODY = """# Contracted Products
| Product | Specification | Quantity | Ceiling | Unit | Unit Price | Frequency | Starts | Bills From | Ends | Renewal | Notice Days | Source | Agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Managed Onboarding | Internal playbook sessions. | 1 | — | per month | 0.00 USD | Monthly | 2026-11-01 | Starts | None | None | None | Internal | None |

# Ended Products
| Product | Specification | Quantity | Ceiling | Unit | Unit Price | Frequency | Starts | Bills From | Ends | Renewal | Notice Days | Source | Agreement | Ended | Ended By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Managed Onboarding | Internal pilot sessions. | 1 | — | per month | 0.00 USD | Monthly | 2026-10-01 | Starts | None | None | None | Internal | None | 2026-11-01 | Internal |

# Notes
None
"""

    def _make_internal(self) -> None:
        path = self.repo / "clients" / "acme" / "client.md"
        path.write_text(path.read_text(encoding="utf-8").replace("## Account Type\nClient", "## Account Type\nInternal", 1), encoding="utf-8")

    def test_internal_folder_lines_are_zero_with_source_internal(self) -> None:
        populate(self.repo)
        self._add_product()
        self._contracted(self.INTERNAL_BODY, pdfs=())
        out = run_check(self.repo).stdout
        self.assertIn("Source 'Internal' is allowed only in a folder whose Account Type is Internal", out)
        self.assertIn("is allowed only on an included product", out)
        self._make_internal()
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 0, result.stdout)
        label = "# Contracted Products: 'Managed Onboarding'"
        line = "| 0.00 USD | Monthly | 2026-11-01 | Starts | None | None | None | Internal | None |"
        for new, message in (
            ("| 1500.00 USD | Monthly | 2026-11-01 | Starts | None | None | None | Internal | None |", f"{label} Unit Price '1500.00 USD' must be '0.00 <CODE>' in an Internal folder"),
            ("| None | Monthly | 2026-11-01 | Starts | None | None | None | Internal | None |", f"{label} Unit Price 'None' must be '0.00 <CODE>' in an Internal folder"),
            ("| 0.00 USD | Monthly | 2026-11-01 | Starts | None | None | None | 2026-11-01-change-order.pdf | None |", "Source '2026-11-01-change-order.pdf' must be 'Internal' in an Internal folder"),
        ):
            self._contracted(self.INTERNAL_BODY.replace(line, new, 1), pdfs=())
            self.assertIn(message, run_check(self.repo).stdout)
        self._contracted(self.INTERNAL_BODY, pdfs=(CHANGE_PDF,))
        self.assertIn("no row of contracted-products.md cites this signed PDF", run_check(self.repo).stdout)

    def test_account_type_is_required_and_checked(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/client.md", "## Account Type\nClient", "## Account Type\nPartner")
        self.assertIn("'Partner' is not an account type (Client or Internal)", out)
        out = self._edit("clients/acme/client.md", "## Account Type\nPartner\n", "")
        self.assertIn("# General Information: ## sections must be", out)

    def test_billing_decision_rows(self) -> None:
        populate(self.repo)
        self._add_product()
        self._contracted()
        path = self.repo / "clients" / "acme" / "decision-log.md"
        base = path.read_text(encoding="utf-8")

        def with_row(area: str, decision: str) -> str:
            path.write_text(base + f"| 2 | 2026-12-01 | {area} | {decision} | operator |\n", encoding="utf-8")
            return run_check(self.repo).stdout

        for good in (
            "Fee change: onboarding is provided at no charge for December, agreed in writing 2026-11-28.",
            "Billing starts 2026-12-05: Managed Onboarding, order form 2026-11-01-change-order.pdf.",
            "Third-party cost approved: a translation vendor for the onboarding guide, approved in writing 2026-11-30.",
        ):
            out = with_row("Contracted Products", good)
            self.assertNotIn("decision #2", out)
        self.assertIn("decision #2 is a billing row and must have Area 'Contracted Products'", with_row("Client", "Fee change: waived, agreed in writing 2026-11-28."))
        self.assertIn("decision #2 is a billing row and must not hold an amount", with_row("Contracted Products", "Fee change: reduced to 1200.00 USD, agreed in writing 2026-11-28."))
        self.assertIn("must read 'Billing starts <YYYY-MM-DD>: <line>, order form <file>.pdf'", with_row("Contracted Products", "Billing starts soon for onboarding."))
        self.assertIn("names order form '2026-12-01-missing.pdf', which is not in order-forms/", with_row("Contracted Products", "Billing starts 2026-12-05: Managed Onboarding, order form 2026-12-01-missing.pdf."))

    def test_product_slug_title_and_inventory_are_checked(self) -> None:
        populate(self.repo)
        path = self._add_product()
        path.write_text(path.read_text(encoding="utf-8").replace("## Slug\nmanaged-onboarding", "## Slug\nonboarding"), encoding="utf-8")
        self.assertIn("must be lowercase kebab-case and equal the filename", run_check(self.repo).stdout)
        path.write_text(path.read_text(encoding="utf-8").replace("title: Managed Onboarding", "title: Onboarding"), encoding="utf-8")
        self.assertIn("header title must equal the # heading", run_check(self.repo).stdout)
        readme = self.repo / "system" / "products" / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8").replace("[`managed-onboarding.md`](managed-onboarding.md)", "`None`"), encoding="utf-8")
        self.assertIn("inventory is missing entry for 'managed-onboarding.md'", run_check(self.repo).stdout)

    def test_product_name_and_slug_unique_across_archive(self) -> None:
        populate(self.repo)
        self._add_product()
        self._add_product(PRODUCT_BODY.replace("## Slug\nmanaged-onboarding", "## Slug\nold-onboarding"), "old-onboarding", "Managed Onboarding", "archive/products")
        self.assertIn("Name 'Managed Onboarding' is already used by archive/products/old-onboarding.md", run_check(self.repo).stdout)

    def test_product_requires_specification_and_known_onboarding(self) -> None:
        populate(self.repo)
        path = self._add_product(PRODUCT_BODY.replace("Vendor provides guided onboarding. Weekly check-ins included.", "None"))
        self.assertIn("## Specification: is required", run_check(self.repo).stdout)
        path.write_text(path.read_text(encoding="utf-8").replace("Lead Qualification: Task 1: Qualify", "Lead Qualification: Task 9: Nowhere"), encoding="utf-8")
        self.assertIn("is not a process or process task in process/", run_check(self.repo).stdout)
        path.write_text(path.read_text(encoding="utf-8").replace("Lead Qualification: Task 9: Nowhere", "Lead Qualification: Stage 1: Qualify"), encoding="utf-8")
        self.assertIn("'Lead Qualification: Stage 1: Qualify' is not a process or process task in process/", run_check(self.repo).stdout)

    def test_placeholder_price_warns(self) -> None:
        populate(self.repo)
        self._add_product(PRODUCT_BODY.replace("1500.00 USD Monthly", "1500.00 USD Monthly (placeholder)"))
        result = run_check(self.repo)
        self.assertIn("WARN  system/products/managed-onboarding.md -> ## Standard Price: is a placeholder", result.stdout)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_contracted_products_with_two_signed_forms_pass(self) -> None:
        populate(self.repo)
        self._add_product()
        self._contracted()
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_contracted_products_old_version_is_a_mismatch(self) -> None:
        populate(self.repo)
        self._add_product()
        path = self._contracted()
        current = fmt_version("clients/contracted-products")
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace(f"format_version: {current}\n", f"format_version: {current - 1}\n", 1), encoding="utf-8")
        result = run_check(self.repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(f"header format_version must be {current}, got '{current - 1}'", result.stdout)

    def test_contracted_products_agreement_column(self) -> None:
        populate(self.repo)
        self._add_product()
        path = self._contracted()
        text = path.read_text(encoding="utf-8")
        current, ended = "2026-11-01-change-order.pdf | None |", "2026-10-01-first-order.pdf | None |"

        def agreements(current_value: str, ended_value: str) -> str:
            path.write_text(
                text.replace(current, f"2026-11-01-change-order.pdf | {current_value} |", 1).replace(ended, f"2026-10-01-first-order.pdf | {ended_value} |", 1),
                encoding="utf-8",
            )
            return run_check(self.repo).stdout

        out = agreements("Release 1 Pinned", "Release 1")
        self.assertIn("# Contracted Products: 'Managed Onboarding' Agreement 'Release 1 Pinned' names a release not recorded in system/legal/publications.md", out)
        self.assertIn("# Ended Products: 'Managed Onboarding' Agreement 'Release 1' names a release not recorded in system/legal/publications.md", out)
        log = self.repo / "system" / "legal" / "publications.md"
        log.write_text(log.read_text(encoding="utf-8").replace("# Releases\nNone", "# Releases\n| Release | Published | Index URL | Commit |\n| --- | --- | --- | --- |\n| 1 | 2026-10-15 | https://example.com/trust/v1/ | abc1234 |"), encoding="utf-8")
        for current_value, ended_value in (("Release 1 Pinned", "Release 1"), ("Release 1", "None"), ("None", "Release 1 Pinned")):
            self.assertNotIn("Agreement", agreements(current_value, ended_value))
        out = agreements("Release 2", "Release 2 Pinned")
        self.assertIn("# Contracted Products: 'Managed Onboarding' Agreement 'Release 2' names a release not recorded", out)
        self.assertIn("# Ended Products: 'Managed Onboarding' Agreement 'Release 2 Pinned' names a release not recorded", out)
        for bad in ("v1", "release 1", "Release 1 pinned", "Release v1", "Release 0", "Release01", "Release1", "Pinned", "None Pinned", "Release 1  Pinned"):
            out = agreements(bad, bad)
            for section in ("Contracted Products", "Ended Products"):
                self.assertIn(f"# {section}: 'Managed Onboarding' Agreement {bad!r} must be 'Release N', 'Release N Pinned', or None", out)

    def test_product_contract_category_is_checked(self) -> None:
        populate(self.repo)
        for bad in ("Hardware", "None", "Subscription", "one-time services"):
            path = self._add_product(PRODUCT_BODY.replace("## Contract Category\nSubscription Services", f"## Contract Category\n{bad}"))
            self.assertIn(f"## Contract Category: {bad!r} is not a contract category", run_check(self.repo).stdout)
            path.unlink()
        self._add_product(PRODUCT_BODY.replace("## Contract Category\nSubscription Services\n\n", ""))
        result = run_check(self.repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("## sections must be", result.stdout)
        self.assertIn("'Contract Category'", result.stdout)

    def test_contracted_products_failures(self) -> None:
        populate(self.repo)
        self._add_product()
        path = self._contracted()
        cases = [
            ("| Managed Onboarding | Guided onboarding, weekly check-ins. | 2 |", "| Unknown Thing | Guided onboarding, weekly check-ins. | 2 |", "is not a product in system/products/"),
            ("| 2 | 4 |", "| 2 | 1 |", "Ceiling 1 is below Quantity 2"),
            ("| Auto-Renew | 30 | 2026-11-01-change-order.pdf |", "| Sometimes | 30 | 2026-11-01-change-order.pdf |", "'Sometimes' is not a renewal term"),
            ("Guided onboarding, weekly check-ins. | 2 |", "Card 4111 1111 1111 1111. | 2 |", "must not contain a card or bank number"),
        ]
        original = path.read_text(encoding="utf-8")
        for old, new, message in cases:
            self.assertIn(old, original)
            path.write_text(original.replace(old, new, 1), encoding="utf-8")
            self.assertIn(message, run_check(self.repo).stdout)
        path.write_text(original, encoding="utf-8")
        (self.repo / "clients" / "acme" / "order-forms" / CHANGE_PDF).unlink()
        self.assertIn("'2026-11-01-change-order.pdf' is not in order-forms/", run_check(self.repo).stdout)

    def test_uncited_or_misnamed_pdf_fails(self) -> None:
        populate(self.repo)
        self._add_product()
        self._contracted(pdfs=(FIRST_PDF, CHANGE_PDF, "2026-12-01-stray.pdf"))
        self.assertIn("no row of contracted-products.md cites this signed PDF", run_check(self.repo).stdout)
        folder = self.repo / "clients" / "acme" / "order-forms"
        (folder / "2026-12-01-stray.pdf").rename(folder / "Signed Form.pdf")
        self.assertIn("order-forms/ holds only signed PDFs", run_check(self.repo).stdout)

    def test_pdf_without_contracted_products_fails(self) -> None:
        populate(self.repo)
        (self.repo / "clients" / "acme" / "order-forms").mkdir(parents=True)
        (self.repo / "clients" / "acme" / "order-forms" / FIRST_PDF).write_bytes(b"%PDF")
        self.assertIn("no row of contracted-products.md cites this signed PDF", run_check(self.repo).stdout)

    def test_retired_product_may_stay_on_a_line(self) -> None:
        populate(self.repo)
        self._add_product(slug="managed-onboarding", folder="archive/products")
        self._contracted()
        result = run_check(self.repo)
        self.assertNotIn("is not a product", result.stdout)

    def test_stored_pdf_is_never_modified_or_deleted(self) -> None:
        populate(self.repo)
        self._add_product()
        self._contracted()
        git = ["git", "-c", "user.email=operator@example.com", "-c", "user.name=Operator"]
        subprocess.run(git + ["add", "-A"], cwd=self.repo, check=True, capture_output=True)
        subprocess.run(git + ["commit", "-qm", "base"], cwd=self.repo, check=True, capture_output=True)
        pdf = self.repo / "clients" / "acme" / "order-forms" / FIRST_PDF
        pdf.write_bytes(b"%PDF edited")
        subprocess.run(git + ["add", "-A"], cwd=self.repo, check=True, capture_output=True)
        self.assertIn(f"clients/acme/order-forms/{FIRST_PDF}: a stored signed order form is never modified", run_check(self.repo, "--staged").stdout)
        subprocess.run(git + ["rm", "-q", "--cached", str(pdf)], cwd=self.repo, check=True, capture_output=True)
        self.assertIn("is never deleted", run_check(self.repo, "--staged").stdout)

    def test_stored_pdf_is_never_renamed_and_new_pdf_is_allowed(self) -> None:
        populate(self.repo)
        self._add_product()
        self._contracted()
        git = ["git", "-c", "user.email=operator@example.com", "-c", "user.name=Operator"]
        subprocess.run(git + ["add", "-A"], cwd=self.repo, check=True, capture_output=True)
        subprocess.run(git + ["commit", "-qm", "base"], cwd=self.repo, check=True, capture_output=True)
        folder = self.repo / "clients" / "acme" / "order-forms"
        (folder / "2026-12-01-renewal.pdf").write_bytes(b"%PDF-1.4 signed renewal")
        subprocess.run(git + ["add", "-A"], cwd=self.repo, check=True, capture_output=True)
        self.assertNotIn("a stored signed order form is never", run_check(self.repo, "--staged").stdout)
        subprocess.run(git + ["rm", "-q", "--cached", "clients/acme/order-forms/2026-12-01-renewal.pdf"], cwd=self.repo, check=True, capture_output=True)
        subprocess.run(git + ["mv", f"clients/acme/order-forms/{FIRST_PDF}", "clients/acme/order-forms/2026-10-01-renamed.pdf"], cwd=self.repo, check=True, capture_output=True)
        self.assertIn(f"clients/acme/order-forms/{FIRST_PDF}: a stored signed order form is never renamed", run_check(self.repo, "--staged").stdout)

    def test_contracted_products_frequency_in_vocabulary(self) -> None:
        populate(self.repo)
        self._add_product()
        path = self._contracted()
        path.write_text(path.read_text(encoding="utf-8").replace("| 1500.00 USD | Monthly |", "| 1500.00 USD | Fortnightly |", 1), encoding="utf-8")
        self.assertIn("Frequency 'Fortnightly' is not a frequency", run_check(self.repo).stdout)

    def test_product_slug_unique_across_archive(self) -> None:
        populate(self.repo)
        self._add_product()
        self._add_product(PRODUCT_BODY.replace("# Managed Onboarding", "# Legacy Onboarding"), "managed-onboarding", "Legacy Onboarding", "archive/products")
        self.assertIn("slug 'managed-onboarding' is already used by archive/products/managed-onboarding.md", run_check(self.repo).stdout)

    def test_product_inventory_lists_missing_file(self) -> None:
        populate(self.repo)
        path = self._add_product()
        path.rename(self.repo / "archive" / "managed-onboarding.md")
        self.assertIn("inventory lists 'managed-onboarding.md', which is not on disk", run_check(self.repo).stdout)

    def test_product_price_and_pricing_model_are_checked(self) -> None:
        populate(self.repo)
        path = self._add_product(PRODUCT_BODY.replace("1500.00 USD Monthly", "1,500 dollars"))
        self.assertIn("## Standard Price: must be '<amount> <CODE> <Frequency>'", run_check(self.repo).stdout)
        path.write_text(path.read_text(encoding="utf-8").replace("1,500 dollars", "None").replace("## Pricing Model\nPer Unit", "## Pricing Model\nBarter"), encoding="utf-8")
        out = run_check(self.repo).stdout
        self.assertIn("## Pricing Model: 'Barter' is not a pricing model", out)
        self.assertIn("WARN  system/products/managed-onboarding.md -> ## Standard Price: None on an active product", out)

    def test_order_form_markdown_is_not_a_client_document(self) -> None:
        populate(self.repo)
        write(self.repo / "clients" / "acme" / "order-form.md", client_header("Acme", "clients/client", fmt_version("clients/client")) + CLIENT_BODY)
        out = run_check(self.repo).stdout
        self.assertIn("file name does not mirror a registered client format", out)

    def test_stale_order_form_reference_fails(self) -> None:
        populate(self.repo)
        out = self._edit("clients/AGENTS.md", "`contracted-products.md` is optional", "`order-form.md` is optional")
        self.assertIn("stale order-form reference", out)

    def test_external_order_form_contract_is_not_stale(self) -> None:
        populate(self.repo)
        out = self._edit("clients/AGENTS.md", "`contracted-products.md` is optional", "`contracted-products.md` (drafted to `formats/external/order-form.md`) is optional")
        self.assertNotIn("stale order-form reference", out)
        self.assertTrue((ROOT / "formats" / "external" / "order-form.md").is_file())
        self.assertIn("[`external/order-form.md`](external/order-form.md)", (ROOT / "formats" / "README.md").read_text(encoding="utf-8"))

    def test_contracted_products_area_is_known(self) -> None:
        populate(self.repo)
        path = self.repo / "clients" / "acme" / "decision-log.md"
        path.write_text(path.read_text(encoding="utf-8").replace("| Client |", "| Contracted Products |"), encoding="utf-8")
        result = run_check(self.repo)
        self.assertNotIn("is not a known area", result.stdout)
        path.write_text(path.read_text(encoding="utf-8").replace("| Contracted Products |", "| Order Form |"), encoding="utf-8")
        self.assertIn("is not a known area", run_check(self.repo).stdout)

    def _second_user(self, role: str = "operator", status: str = "Active") -> None:
        """Add second@example.com assigned to acme; `role` is one slug or comma-separated slugs in priority order."""
        held = "\n".join(f"- {slug.strip()}" for slug in role.split(","))
        path = self.repo / "system" / "users.md"
        path.write_text(
            path.read_text(encoding="utf-8")
            + f"\n# second@example.com\n## Name\nSecond\n## Roles\n{held}\n## Assigned Clients\n- acme\n## Booking Links\n- 15: None\n- 30: None\n- 60: None\n## Status\n{status}\n## Notes\nNone\n",
            encoding="utf-8",
        )

    def test_one_account_owner_passes(self) -> None:
        populate(self.repo)
        self._second_user(role="reviewer")
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("account owner", result.stdout)

    def test_two_account_owners_fail(self) -> None:
        populate(self.repo)
        self._second_user()
        out = run_check(self.repo).stdout
        self.assertIn("ERROR clients/acme/client.md -> ## Owner Role: client 'acme' has 2 account owners", out)
        self.assertIn("second@example.com", out)

    def test_no_account_owner_warns(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/client.md", "## Owner Role\noperator", "## Owner Role\nreviewer")
        self.assertIn("WARN  clients/acme/client.md -> ## Owner Role: client 'acme' has no Active user holding role 'reviewer'", out)
        self.assertEqual(run_check(self.repo).returncode, 0)

    def test_a_second_role_can_own_the_client(self) -> None:
        populate(self.repo)
        self._second_user(role="operator, reviewer")
        out = self._edit("system/users.md", "## Roles\n- operator\n## Assigned Clients\n- acme\n## Booking Links\n- 15: None\n- 30: None\n- 60: None\n## Status\nActive\n## Notes\nNone\n\n# second", "## Roles\n- operator\n## Assigned Clients\nNone\n## Booking Links\n- 15: None\n- 30: None\n- 60: None\n## Status\nActive\n## Notes\nNone\n\n# second")
        self.assertNotIn("account owner", out)
        out = self._edit("clients/acme/client.md", "## Owner Role\noperator", "## Owner Role\nreviewer")
        self.assertNotIn("account owner", out)
        self.assertEqual(run_check(self.repo).returncode, 0, out)

    def test_two_holders_of_the_owner_role_need_a_team_row(self) -> None:
        populate(self.repo)
        self._second_user(role="reviewer, operator")
        out = run_check(self.repo).stdout
        self.assertIn("has 2 account owners with role 'operator'", out)
        self.assertIn("name one in ## Team", out)
        out = self._edit("clients/acme/client.md", "## Team\nNone", "## Team\n| Role | User |\n| --- | --- |\n| operator | second@example.com |")
        self.assertNotIn("account owner", out)
        self.assertEqual(run_check(self.repo).returncode, 0, out)

    def test_team_rows_are_checked(self) -> None:
        populate(self.repo)
        self._second_user(role="reviewer")
        team = "## Team\n| Role | User |\n| --- | --- |\n"
        cases = {
            "| reviewer | ghost@example.com |": "'ghost@example.com' is not a user heading in system/users.md",
            "| operator | second@example.com |": "'second@example.com' does not hold the role 'operator'",
            "| ghost-role | second@example.com |": "'ghost-role' is not a role in system/user-roles.md",
            "| reviewer | second@example.com |\n| reviewer | second@example.com |": "role 'reviewer' has more than one row",
        }
        malformed = {"## Team\n| Role | Person |\n| --- | --- |\n| reviewer | second@example.com |": "table columns must be ['Role', 'User']"}
        path = self.repo / "clients" / "acme" / "client.md"
        original = path.read_text(encoding="utf-8")
        for rows, message in cases.items():
            path.write_text(original.replace("## Team\nNone", team + rows, 1), encoding="utf-8")
            out = run_check(self.repo).stdout
            self.assertIn(message, out)
            self.assertNotEqual(run_check(self.repo).returncode, 0)
        for value, message in malformed.items():
            path.write_text(original.replace("## Team\nNone", value, 1), encoding="utf-8")
            self.assertIn(message, run_check(self.repo).stdout)
        roles = self.repo / "system" / "user-roles.md"
        roles_text = roles.read_text(encoding="utf-8")
        start = roles_text.index("# reviewer")
        roles.write_text(roles_text[:start] + roles_text[start:].replace("## Status\nActive", "## Status\nRetired", 1), encoding="utf-8")
        path.write_text(original.replace("## Team\nNone", team + "| reviewer | second@example.com |", 1), encoding="utf-8")
        self.assertIn("'reviewer' is not an Active role", run_check(self.repo).stdout)
        roles.write_text(roles_text, encoding="utf-8")
        path.write_text(original.replace("## Team\nNone", team + "| reviewer | second@example.com |", 1), encoding="utf-8")
        self.assertEqual(run_check(self.repo).returncode, 0, run_check(self.repo).stdout)

    def test_team_must_follow_owner_role(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/client.md", "## Team\nNone\n", "")
        self.assertIn("# General Information: ## sections must be", out)

    def test_retired_or_unassigned_team_user_fails(self) -> None:
        populate(self.repo)
        self._second_user(role="reviewer", status="Retired")
        users = self.repo / "system" / "users.md"
        text = users.read_text(encoding="utf-8")
        start = text.index("# second@example.com")
        users.write_text(text[:start] + text[start:].replace("## Assigned Clients\n- acme", "## Assigned Clients\nNone", 1), encoding="utf-8")
        out = self._edit("clients/acme/client.md", "## Team\nNone", "## Team\n| Role | User |\n| --- | --- |\n| reviewer | second@example.com |")
        self.assertIn("'second@example.com' is not assigned to client 'acme'", out)

    def test_user_roles_are_checked(self) -> None:
        populate(self.repo)
        cases = {
            "## Roles\nNone": "at least one role is required",
            "## Roles\n- operator\n- operator": "a role is listed more than once",
            "## Roles\n- operator\n- ghost-role": "unknown role 'ghost-role'",
            "## Roles\noperator": "expected a bullet list or None",
            "## Primary Role\noperator": "## sections must be ['Name', 'Roles',",
        }
        path = self.repo / "system" / "users.md"
        original = path.read_text(encoding="utf-8")
        for value, message in cases.items():
            path.write_text(original.replace("## Roles\n- operator", value, 1), encoding="utf-8")
            result = run_check(self.repo)
            self.assertIn(message, result.stdout)
            self.assertNotEqual(result.returncode, 0)
        roles = self.repo / "system" / "user-roles.md"
        text = roles.read_text(encoding="utf-8")
        start = text.index("# reviewer")
        roles.write_text(text[:start] + text[start:].replace("## Status\nActive", "## Status\nRetired", 1), encoding="utf-8")
        path.write_text(original.replace("## Roles\n- operator", "## Roles\n- operator\n- reviewer", 1), encoding="utf-8")
        self.assertIn("an Active user holds only Active roles, but 'reviewer' is Retired", run_check(self.repo).stdout)

    def test_practice_client_team_is_none(self) -> None:
        path = self.repo / "clients" / "practice-new-client" / "client.md"
        team = "## Team\n| Role | User |\n| --- | --- |\n| customer-success-manager | operator@example.com |"
        path.write_text(path.read_text(encoding="utf-8").replace("## Team\nNone", team, 1), encoding="utf-8")
        self.assertIn("a practice client's Team is always None", run_check(self.repo, "practice-new-client").stdout)

    def test_owner_role_must_be_an_active_role(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/client.md", "## Owner Role\noperator", "## Owner Role\naccount-owner")
        self.assertIn("'account-owner' is not a role in system/user-roles.md", out)
        roles = self.repo / "system" / "user-roles.md"
        text = roles.read_text(encoding="utf-8")
        start = text.index("# reviewer")
        roles.write_text(text[:start] + text[start:].replace("## Status\nActive", "## Status\nRetired", 1), encoding="utf-8")
        out = self._edit("clients/acme/client.md", "## Owner Role\naccount-owner", "## Owner Role\nreviewer")
        self.assertIn("'reviewer' is not an Active role", out)

    def test_owner_role_must_run_the_owner_skills(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/client.md", "## Owner Role\noperator", "## Owner Role\nsales")
        self.assertIn("ERROR clients/acme/client.md -> ## Owner Role: 'sales' cannot run update-client-owner and update-client-engagement", out)
        self.assertIn("allowed owner roles: customer-success-manager, operator, reviewer, system-administrator", out)
        self.assertNotEqual(run_check(self.repo).returncode, 0)
        out = self._edit("clients/acme/client.md", "## Owner Role\nsales", "## Owner Role\ncustomer-success-manager")
        self.assertNotIn("cannot run update-client-owner", out)
        self.assertEqual(run_check(self.repo).returncode, 0, out)

    def test_allowed_owner_roles_follow_the_owner_skills(self) -> None:
        populate(self.repo)
        skill = self.repo / ".agents" / "skills" / "update-client-engagement" / "SKILL.md"
        skill.write_text(skill.read_text(encoding="utf-8").replace(", operator, reviewer\n", ", reviewer\n", 1), encoding="utf-8")
        out = run_check(self.repo).stdout
        self.assertIn("'operator' cannot run update-client-owner and update-client-engagement", out)
        self.assertIn("allowed owner roles: customer-success-manager, reviewer, system-administrator", out)

    def test_owner_role_is_required(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/client.md", "## Owner Role\noperator\n", "")
        self.assertIn("# General Information: ## sections must be", out)

    def test_client_issue_role_defaults_to_the_owner_role(self) -> None:
        log = self._issues_env()
        args = [a for a in self.OPEN_ASK]
        i = args.index("--role"); del args[i:i + 2]
        result = self._issues(*args, "--due", "2026-12-20", "--default", "x")
        self.assertEqual(result.returncode, 0, result.stdout)
        create = next(call for call in self._calls(log) if call[:2] == ["issue", "create"])
        self.assertIn("role:operator", create)
        log.unlink()
        result = self._issues(*args, "--role", "reviewer", "--due", "2026-12-20", "--default", "x")
        create = next(call for call in self._calls(log) if call[:2] == ["issue", "create"])
        self.assertIn("role:reviewer", create)

    def test_client_issue_without_role_or_valid_owner_role_is_refused(self) -> None:
        log = self._issues_env()
        args = [a for a in self.OPEN_ASK]
        i = args.index("--role"); del args[i:i + 2]
        path = self.repo / "clients" / "acme" / "client.md"
        for value in ("None", "account-owner"):
            text = path.read_text(encoding="utf-8")
            path.write_text(text.split("## Owner Role\n")[0] + f"## Owner Role\n{value}\n\n# Business Overview" + text.split("\n# Business Overview", 1)[1], encoding="utf-8")
            result = self._issues(*args, "--due", "2026-12-20", "--default", "x")
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertFalse(any(call[:2] == ["issue", "create"] for call in self._calls(log)))

    PAUSE = (
        "# Pause\n## Started\n2026-11-01\n## Resumes\n2027-01-15\n## Stops\nNew work.\n## Continues\nOpen issues.\n"
        "## Continuing Processes\n- Lead Qualification\n## Billing\nBilling Paused\n## Stated Reason\nSeasonal slowdown.\n## Decision\ndecision #1\n"
    )
    EXIT = (
        "# Exit\n## Initiated By\nClient\n## Stated Reason\nBudget\n## Reason Detail\nNone\n## Contract End\n2027-03-31\n"
        "## Last Day of Service\n2027-01-31\n## Decision\ndecision #1\n"
    )

    def _engagement(self, status: str = "Active", pause: str | None = None, exit_text: str | None = None) -> str:
        populate(self.repo)
        path = self.repo / "clients" / "acme" / "client.md"
        text = path.read_text(encoding="utf-8").replace("## Engagement Status\nActive", f"## Engagement Status\n{status}", 1)
        if pause is not None:
            text = text.replace("# Pause\nNone\n", pause, 1)
        if exit_text is not None:
            text = text.replace("# Exit\nNone\n", exit_text, 1)
        path.write_text(text, encoding="utf-8")
        return run_check(self.repo).stdout

    def test_paused_client_with_terms_passes(self) -> None:
        out = self._engagement("Paused", self.PAUSE)
        self.assertIn("0 error(s)", out, out)

    def test_paused_client_needs_terms_and_active_client_has_none(self) -> None:
        self.assertIn("a Paused client must record its pause terms", self._engagement("Paused"))
        self.assertIn("# Pause: must be None while the client is Active", self._engagement("Active", self.PAUSE))
        self.assertIn("is not an engagement status", self._engagement("Dormant"))

    def test_pause_values_are_checked(self) -> None:
        out = self._engagement("Paused", self.PAUSE.replace("Billing Paused", "Half Price").replace("- Lead Qualification", "- Nowhere").replace("decision #1", "decision #7"))
        self.assertIn("'Half Price' is not a billing position", out)
        self.assertIn("'Nowhere' is not a process in process/", out)
        self.assertIn("decision #7 is not a row in decision-log.md", out)
        out = self._engagement("Paused", self.PAUSE.replace("New work.", "New work; credit of $500."))
        self.assertIn("must not contain an amount", out)
        out = self._engagement("Paused", self.PAUSE.replace("## Resumes\n2027-01-15", "## Resumes\n2026-10-01"))
        self.assertIn("## Resumes: must be after Started", out)

    def _handling_notes(self, notes: str) -> str:
        populate(self.repo)
        path = self.repo / "clients" / "acme" / "client.md"
        text = path.read_text(encoding="utf-8").replace("# Client Handling Notes\nNone\n", f"# Client Handling Notes\n{notes}\n", 1)
        path.write_text(text, encoding="utf-8")
        return run_check(self.repo, "--today", "2026-12-18").stdout

    def test_client_handling_notes_pass_with_role_date_and_source(self) -> None:
        out = self._handling_notes(
            "- Operator, 2026-12-18: Replies fastest early in the week. (Source: onboarding call)\n- Reviewer, 2026-11-02: Wants drafts a day ahead."
        )
        self.assertIn("0 error(s)", out, out)

    def test_client_handling_notes_must_follow_notes(self) -> None:
        populate(self.repo)
        path = self.repo / "clients" / "acme" / "client.md"
        text = path.read_text(encoding="utf-8").replace("\n# Client Handling Notes\nNone\n", "", 1)
        path.write_text(text, encoding="utf-8")
        self.assertIn("# sections must be", run_check(self.repo).stdout)
        text = text.replace("# Notes\nNone\n", "# Client Handling Notes\nNone\n\n# Notes\nNone\n", 1)
        path.write_text(text, encoding="utf-8")
        self.assertIn("# sections must be", run_check(self.repo).stdout)

    def test_client_handling_notes_shape_role_and_date(self) -> None:
        self.assertIn("expected a bullet list or None", self._handling_notes("Replies fast."))
        self.assertIn("each note must open", self._handling_notes("- Replies fast."))
        self.assertIn("'Ada Lovelace' is not a role Display Name", self._handling_notes("- Ada Lovelace, 2026-12-01: Replies fast."))
        self.assertIn("'2026-02-30' is not a valid YYYY-MM-DD date", self._handling_notes("- Operator, 2026-02-30: Replies fast."))
        self.assertIn("2027-01-05 is after today", self._handling_notes("- Operator, 2027-01-05: Replies fast."))
        self.assertIn("'2026-13-40' is not a valid YYYY-MM-DD date", self._handling_notes("- Operator, 2026-13-40: Replies fast."))
        self.assertIn("expected a bullet list or None", self._handling_notes("None\n- Operator, 2026-12-01: Replies fast."))
        self.assertIn("each note must open", self._handling_notes("- Operator, 2026-12-01"))
        self.assertIn("each note must open", self._handling_notes("- Operator, 2026-12-01:"))
        self.assertIn("each note must open", self._handling_notes("- Operator 2026-12-01: Replies fast."))

    def test_client_handling_notes_accept_a_retired_role(self) -> None:
        populate(self.repo)
        roles = self.repo / "system" / "user-roles.md"
        roles.write_text(roles.read_text(encoding="utf-8") + "\n# pricing-desk\n## Display Name\nPricing Desk\n## Purpose\nFixture role.\n## Core Tasks\nFixture work.\n## Processes\nNone\n## Status\nRetired\n", encoding="utf-8")
        path = self.repo / "clients" / "acme" / "client.md"
        path.write_text(path.read_text(encoding="utf-8").replace("# Client Handling Notes\nNone\n", "# Client Handling Notes\n- Pricing Desk, 2026-12-01: Asks for a call before any change.\n", 1), encoding="utf-8")
        out = run_check(self.repo, "--today", "2026-12-18").stdout
        self.assertNotIn("Client Handling Notes", out, out)

    def test_client_handling_notes_hold_no_contact_secret_card_or_amount(self) -> None:
        for note in ("Write to ada@example.com first.", "Portal password: hunter2 works.", "Card 4111 1111 1111 1111 on file.", "Approves anything under $5,000.", "Approves up to 900 USD."):
            out = self._handling_notes(f"- Operator, 2026-12-01: {note}")
            self.assertIn("a note must not hold an email address", out, note)

    def test_exit_passes_and_reason_must_be_in_list(self) -> None:
        self.assertIn("0 error(s)", self._engagement("Active", None, self.EXIT))
        self.assertIn("'Too Expensive' is not an exit reason", self._engagement("Active", None, self.EXIT.replace("Budget", "Too Expensive")))
        self.assertIn("is not Client or Us", self._engagement("Active", None, self.EXIT.replace("## Initiated By\nClient", "## Initiated By\nBoth")))

    def test_exit_other_reason_needs_the_clients_words(self) -> None:
        self.assertIn("## Reason Detail: holds the client's words", self._engagement("Active", None, self.EXIT.replace("Budget", "Other (as stated)")))
        out = self._engagement("Active", None, self.EXIT.replace("Budget", "Other (as stated)").replace("## Reason Detail\nNone", "## Reason Detail\nMerged with a partner."))
        self.assertIn("0 error(s)", out, out)

    def test_engagement_dates_status_decisions_and_card_numbers(self) -> None:
        out = self._engagement("Paused", self.PAUSE.replace("## Started\n2026-11-01", "## Started\n2026-02-30"))
        self.assertIn("# Pause -> ## Started: must be YYYY-MM-DD", out)
        out = self._engagement("Active", None, self.EXIT.replace("## Last Day of Service\n2027-01-31", "## Last Day of Service\n2027-02-30"))
        self.assertIn("# Exit -> ## Last Day of Service: must be YYYY-MM-DD", out)
        out = self._engagement("Active", None, self.EXIT.replace("## Contract End\n2027-03-31", "## Contract End\n2027-13-01"))
        self.assertIn("# Exit -> ## Contract End: must be YYYY-MM-DD or None", out)
        out = self._engagement("Active", None, self.EXIT.replace("decision #1", "decision #9"))
        self.assertIn("# Exit -> ## Decision: decision #9 is not a row in decision-log.md", out)
        out = self._engagement("Active", None, self.EXIT.replace("decision #1", "row 1"))
        self.assertIn("# Exit -> ## Decision: must be 'decision #<n>'", out)
        out = self._engagement("Paused", self.PAUSE.replace("Open issues.", "Card 4111 1111 1111 1111 on file."))
        self.assertIn("# Pause: must not contain an amount, card, or bank number", out)
        out = self._engagement("Active", None, self.EXIT.replace("Budget", "Other (as stated)").replace("## Reason Detail\nNone", "## Reason Detail\nOffered 1,200 USD."))
        self.assertIn("# Exit: must not contain an amount, card, or bank number", out)
        self.assertIn("is not an engagement status", self._engagement(""))

    def test_archived_client_is_never_linted(self) -> None:
        populate(self.repo)
        source = (self.repo / "clients" / "acme" / "client.md").read_text(encoding="utf-8")
        write(self.repo / "archive" / "gone" / "client.md",
              source.replace("client: acme", "client: gone").replace("## Engagement Status\nActive", "## Engagement Status\nPaused"))
        write(self.repo / "archive" / "gone" / "ARCHIVED.md", "2026-12-01 ops@example.com Budget\n")
        out = run_check(self.repo).stdout
        self.assertNotIn("archive/gone", out)
        self.assertIn("0 error(s)", out, out)

    def test_entitlements_area_is_rejected(self) -> None:
        populate(self.repo)
        path = self.repo / "clients" / "acme" / "decision-log.md"
        path.write_text(path.read_text(encoding="utf-8").replace("| Client |", "| Entitlements |"), encoding="utf-8")
        result = run_check(self.repo)
        self.assertIn("is not a known area", result.stdout)

    def _edit(self, relative: str, old: str, new: str) -> str:
        path = self.repo / relative
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")
        return run_check(self.repo).stdout

    def test_old_process_title_fails(self) -> None:
        populate(self.repo)
        out = self._edit("process/sales.md", "# Lifecycle Stage: sales (version 1)", "# Process: sales (version 1)")
        self.assertIn("first line must be '# Lifecycle Stage: sales (version N)'", out)

    def test_duplicate_process_name_fails(self) -> None:
        populate(self.repo)
        write(self.repo / "process" / "delivery.md", "# Lifecycle Stage: delivery (version 1)\n\n" + process("Lead Qualification", task(1, "Deliver", "- operator")))
        readme = self.repo / "process" / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8") + "| [`delivery.md`](delivery.md) | Lead Qualification | operator | Weekly | Repository Markdown |\n", encoding="utf-8")
        self.assertIn("duplicate process name", run_check(self.repo).stdout)

    def test_unknown_owner_role_fails(self) -> None:
        populate(self.repo)
        out = self._edit("process/sales.md", "#### Owner Role\n- operator\n- reviewer", "#### Owner Role\n- operator\n- nobody")
        self.assertIn("#### Owner Role: unknown role 'nobody'", out)

    def test_unknown_supervisor_role_fails(self) -> None:
        populate(self.repo)
        out = self._edit("process/sales.md", "## Supervisor Role\noperator", "## Supervisor Role\nnobody")
        self.assertIn("## Supervisor Role: unknown role 'nobody'", out)

    def test_agent_task_cannot_be_manual_gap(self) -> None:
        out = self._set_task("Agent On Demand", "Agent On Demand", "Manual (Gap)")
        self.assertIn("'Manual (Gap)' and 'External (...)' are retired", out)

    def test_bad_owner_role_line_fails(self) -> None:
        populate(self.repo)
        out = self._edit("process/sales.md", "#### Owner Role\n- operator\n#### Description\nDo the work.\n#### Graduation Criteria\ncheck.py passes.\n#### Branching and Terminal Paths\nDone: the run completes.\n#### Skill\n`setup-client`\n### Task 2", "#### Owner Role\noperator\n#### Description\nDo the work.\n#### Graduation Criteria\ncheck.py passes.\n#### Branching and Terminal Paths\nDone: the run completes.\n#### Skill\n`setup-client`\n### Task 2")
        self.assertIn("#### Owner Role: must be a bullet list of role slugs", out)

    def test_scheduled_task_with_its_run_entry_passes(self) -> None:
        out = self._schedule_task()
        self.assertIn("0 error(s)", out)

    def test_role_process_reference_uses_process_name(self) -> None:
        populate(self.repo)
        out = self._edit("system/user-roles.md", "## Processes\nNone\n## Status\nActive\n\n# reviewer", "## Processes\n- Lead Qualification\n## Status\nActive\n\n# reviewer")
        self.assertIn("0 error(s)", out)
        out = self._edit("system/user-roles.md", "- Lead Qualification", "- sales")
        self.assertIn("unknown reference 'sales'", out)

    def test_in_flight_unknown_task_fails(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/process-runs.md", "Task 1: Qualify", "Task 9: Qualify")
        self.assertIn("unknown task 'Task 9: Qualify'", out)

    def test_in_flight_unknown_process_fails(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/process-runs.md", "| Lead Qualification | Task 1", "| Lead Scoring | Task 1")
        self.assertIn("unknown process 'Lead Scoring'", out)

    def test_in_flight_responsible_must_be_owning_role(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/process-runs.md", "| Task 1: Qualify | operator |", "| Task 1: Qualify | reviewer |")
        self.assertIn("Responsible 'reviewer' is not the first Owner Role", out)

    def test_in_flight_responsible_email_must_be_user(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/process-runs.md", "| operator@example.com |", "| ghost@example.com |")
        self.assertIn("Responsible 'ghost@example.com' is not in system/users.md", out)

    def test_in_flight_agent_only_on_a_task_no_person_works_on(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/process-runs.md", "| Task 1: Qualify | operator |", "| Task 1: Qualify | Agent |")
        self.assertIn("is Agent but 'Task 1: Qualify' is a person task (Agent Interactive)", out)

    def test_in_flight_agent_task_is_never_a_role_or_email(self) -> None:
        populate(self.repo)
        for value in ("operator", OPERATOR, "Automation"):
            with self.subTest(value=value):
                path = self.repo / "clients" / "acme" / "process-runs.md"
                text = path.read_text(encoding="utf-8")
                path.write_text(re.sub(r"\| Task 2: Confirm \| [^|]+ \|", f"| Task 2: Confirm | {value} |", text), encoding="utf-8")
                self.assertIn("Responsible must be Agent for 'Task 2: Confirm'", run_check(self.repo).stdout)

    def test_process_runs_id_space_is_shared(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/process-runs.md", "| 5 | 2026-10-01 |", "| 2 | 2026-10-01 |")
        self.assertIn("# '2' is duplicate across the file", out)

    def test_stale_open_items_reference_fails(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/decision-log.md", "| issue #1 |", "| open-items #1 |")
        self.assertIn("stale open-items reference", out)

    def test_stale_open_issues_reference_fails(self) -> None:
        populate(self.repo)
        out = self._edit("clients/acme/decision-log.md", "issue #1", "open-issues #1")
        self.assertIn("stale open-issues reference", out)
        self.assertNotIn("review-open-issues", "".join(line for line in out.splitlines() if "stale" in line))


    def _decision_log(self, rows: str, extra: str = "") -> str:
        write(
            self.repo / "clients" / "acme" / "decision-log.md",
            client_header("Acme — Decision Log", "clients/decision-log", fmt_version("clients/decision-log"))
            + "# Decisions\n| # | Date | Area | Decision | Source |\n| --- | --- | --- | --- | --- |\n"
            + rows
            + extra,
        )
        return run_check(self.repo).stdout

    def test_decision_log_numbering_gap_fails(self) -> None:
        populate(self.repo)
        out = self._decision_log(
            "| 1 | 2026-10-22 | Client | Website remains unknown. | issue #1 |\n"
            "| 2 | 2026-10-23 | Client | Second. | operator |\n"
            "| 99 | 2026-10-24 | Client | Third. | operator |\n"
        )
        self.assertIn("ERROR", out)
        self.assertIn("decision # '99' must be 3", out)

    def test_decision_log_must_start_at_one(self) -> None:
        populate(self.repo)
        out = self._decision_log("| 2 | 2026-10-22 | Client | Website remains unknown. | issue #1 |\n")
        self.assertIn("decision # '2' must be 1", out)

    def test_decision_log_sequential_numbers_pass(self) -> None:
        populate(self.repo)
        out = self._decision_log(
            "| 1 | 2026-10-22 | Client | Website remains unknown. | issue #1 |\n"
            "| 2 | 2026-10-23 | Client | Second. | operator |\n"
        )
        self.assertNotIn("must be", out)

    def test_decision_log_repeated_section_fails(self) -> None:
        populate(self.repo)
        out = self._decision_log(
            "| 1 | 2026-10-22 | Client | Website remains unknown. | issue #1 |\n",
            "\n# Decisions\nNone\n",
        )
        self.assertIn("# sections must be ['Decisions']", out)

    def test_decision_log_gap_is_error_not_warning(self) -> None:
        populate(self.repo)
        out = self._decision_log("| 3 | 2026-10-22 | Client | Website remains unknown. | issue #1 |\n")
        lines = [line for line in out.splitlines() if "decision #" in line and "must be" in line]
        self.assertTrue(lines)
        self.assertTrue(all(line.startswith("ERROR") for line in lines))
        self.assertEqual(run_check(self.repo).returncode, 1)


    def _append_skill_line(self, line: str) -> str:
        path = self.repo / ".agents" / "skills" / "AGENTS.md"
        path.write_text(path.read_text(encoding="utf-8") + line + "\n", encoding="utf-8")
        return run_check(self.repo).stdout

    def test_stale_version_citation_warns(self) -> None:
        out = self._append_skill_line("- Follow `formats/system/users.md` (version 1) exactly.")
        self.assertIn("WARN", out)
        self.assertIn("cites system/users version 1", out)

    def test_matching_version_citation_does_not_warn(self) -> None:
        version = re.search(r"\(version (\d+)\)", (self.repo / "formats" / "system" / "users.md").read_text(encoding="utf-8")).group(1)
        out = self._append_skill_line(f"- Follow `formats/system/users.md` (version {version}) exactly.")
        self.assertNotIn("cites system/users", out)

    def test_numbered_task_citation_warns(self) -> None:
        out = self._append_skill_line("- Hand over at Task 3 of the sales process.")
        self.assertIn("cite a task by name, not by number", out)

    def test_task_one_and_heading_syntax_do_not_warn(self) -> None:
        out = self._append_skill_line("- A run starts at Task 1.\n### Task 2: Example heading\n- Lifecycle Stage 3 and Stage 4 are not task citations.")
        self.assertNotIn("cite a task by name", out)

    # --- client-issues.py: client issues live only in GitHub --------------------------------------

    FAKE_ISSUES_GH = (
        "#!/usr/bin/env python3\nimport json, os, sys\n"
        "args = sys.argv[1:]\n"
        "open(os.environ['FAKE_GH_LOG'], 'a').write(json.dumps(args) + '\\n')\n"
        "issues = json.load(open(os.environ['FAKE_GH_ISSUES']))\n"
        "if args[:2] == ['issue', 'list']:\n"
        "    label = args[args.index('--label') + 1]\n"
        "    print(json.dumps([i for i in issues if label in [l['name'] for l in i['labels']]]))\n"
        "elif args[:2] == ['issue', 'view']:\n"
        "    print(json.dumps(next(i for i in issues if str(i['number']) == args[2])))\n"
        "elif args[:2] == ['issue', 'create']:\n"
        "    print('https://github.com/acme-org/work/issues/42')\n"
        "elif args[:2] == ['project', 'item-add']:\n"
        "    print(json.dumps({'id': 'ITEM1'}))\n"
        "elif args[:2] == ['project', 'field-list']:\n"
        "    print(json.dumps({'fields': [{'id': 'F-' + n, 'name': n} for n in ('Client', 'Kind', 'Area', 'Due', 'Default')]\n"
        "        + [{'id': 'F-Status', 'name': 'Status', 'options': [{'id': 'O-' + s, 'name': s} for s in ('Open', 'Waiting on Client', 'Closed')]}]}))\n"
        "elif args[:2] == ['project', 'view']:\n"
        "    print(json.dumps({'id': 'PROJ'}))\n"
    )

    def _issues_env(self, issues: list[dict] | None = None, enabled: bool = True) -> Path:
        populate(self.repo)
        if enabled:
            path = self.repo / "system" / "work-layer.md"
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace("## Status\nDisabled\n\n## Repository\nNone\n\n## Client Issues Project\nNone",
                             "## Status\nEnabled\n\n## Repository\nacme-org/work\n\n## Client Issues Project\nacme-org/7", 1),
                encoding="utf-8",
            )
        log = Path(self.temp.name) / "gh-issues.log"
        data = Path(self.temp.name) / "gh-issues.json"
        data.write_text(json.dumps(issues or []), encoding="utf-8")
        script = Path(self.temp.name) / "fake-gh-issues"
        script.write_text(self.FAKE_ISSUES_GH, encoding="utf-8")
        script.chmod(0o755)
        self.issues_env = dict(os.environ, GH_BIN=str(script), FAKE_GH_LOG=str(log), FAKE_GH_ISSUES=str(data))
        return log

    def _issues(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["python3", str(ROOT / "scripts" / "client-issues.py"), *args, "--root", str(self.repo)],
            text=True, capture_output=True, check=False, env=self.issues_env,
        )

    @staticmethod
    def _calls(log: Path) -> list[list[str]]:
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []

    OPEN_ASK = ["open", "--client", "acme", "--kind", "Client Ask", "--area", "Client", "--role", "operator",
                "--summary", "Brand guide", "--issue", "We need the brand guide.", "--next-step", "Client sends it."]

    def _ask(self, number: int, due: str, extra: str = "", client: str = "acme", state: str = "OPEN") -> dict:
        return {
            "number": number, "title": f"[{client}] Client Ask: Client - Ask {number}", "state": state,
            "url": f"https://github.com/acme-org/work/issues/{number}",
            "body": f"Issue: Need it.\nNext Step: Wait.\nDue: {due}\nDefault: Use the old one.{extra}",
            "labels": [{"name": f"client:{client}"}, {"name": "kind:client-ask"}, {"name": "area:client"}, {"name": "role:operator"}],
        }

    def test_client_issue_open_labels_it_and_adds_it_to_the_project(self) -> None:
        log = self._issues_env()
        result = self._issues(*self.OPEN_ASK, "--due", "2026-12-20", "--default", "Use the old guide.")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("issue #42", result.stdout)
        calls = self._calls(log)
        create = next(call for call in calls if call[:2] == ["issue", "create"])
        self.assertIn("[acme] Client Ask: Client - Brand guide", create)
        for label in ("client:acme", "kind:client-ask", "area:client", "role:operator"):
            self.assertIn(label, create)
        body = create[create.index("--body") + 1]
        self.assertIn("Due: 2026-12-20", body)
        self.assertIn("Default: Use the old guide.", body)
        self.assertIn(["project", "item-add", "7", "--owner", "acme-org", "--url", "https://github.com/acme-org/work/issues/42", "--format", "json"], calls)
        edits = [call for call in calls if call[:2] == ["project", "item-edit"]]
        self.assertIn("O-Waiting on Client", sum(edits, []))
        self.assertIn("2026-12-20", sum(edits, []))
        self.assertFalse(any("delete" in call for call in calls))

    def test_client_ask_without_due_or_default_is_refused(self) -> None:
        log = self._issues_env()
        result = self._issues(*self.OPEN_ASK, "--due", "2026-12-20")
        self.assertEqual(result.returncode, 1)
        self.assertIn("a Client Ask needs --due and --default", result.stdout)
        self.assertFalse(any(call[:2] == ["issue", "create"] for call in self._calls(log)))

    def test_client_ask_without_due_is_refused(self) -> None:
        log = self._issues_env()
        result = self._issues(*self.OPEN_ASK, "--default", "Use the old guide.")
        self.assertEqual(result.returncode, 1)
        self.assertIn("a Client Ask needs --due and --default", result.stdout)
        self.assertFalse(any(call[:2] == ["issue", "create"] for call in self._calls(log)))

    def test_due_on_a_gap_is_refused(self) -> None:
        log = self._issues_env()
        args = [arg if arg != "Client Ask" else "Gap" for arg in self.OPEN_ASK]
        result = self._issues(*args, "--due", "2026-12-20", "--default", "x")
        self.assertEqual(result.returncode, 1)
        self.assertIn("a Gap has no Due or Default", result.stdout)
        self.assertFalse(any(call[:2] == ["issue", "create"] for call in self._calls(log)))
        self.assertEqual(self._issues(*args).returncode, 0)

    def test_due_on_a_client_issue_is_refused(self) -> None:
        log = self._issues_env()
        args = [arg if arg != "Client Ask" else "Client Issue" for arg in self.OPEN_ASK]
        result = self._issues(*args, "--due", "2026-12-20")
        self.assertEqual(result.returncode, 1)
        self.assertIn("a Client Issue has no Due or Default", result.stdout)
        self.assertFalse(any(call[:2] == ["issue", "create"] for call in self._calls(log)))

    OPEN_RISK = ["open", "--client", "acme", "--kind", "Risk", "--area", "Client", "--role", "operator",
                 "--summary", "Gone quiet", "--issue", "No reply to the last three check-ins.", "--next-step", "Owner calls them."]

    def _risk(self, number: int, signal: str, client: str = "acme") -> dict:
        return {
            "number": number, "title": f"[{client}] Risk: Client - Risk {number}", "state": "OPEN",
            "url": f"https://github.com/acme-org/work/issues/{number}",
            "body": f"Issue: Quiet.\nNext Step: Call.\nSignal: {signal}",
            "labels": [{"name": f"client:{client}"}, {"name": "kind:risk"}, {"name": "area:client"}, {"name": "role:operator"}],
        }

    def test_risk_opens_with_each_signal_and_no_due(self) -> None:
        log = self._issues_env()
        for signal in ("Silence", "Missed Meeting", "Cost Remark", "Contract or Export Request", "Staffing Change", "Other"):
            result = self._issues(*self.OPEN_RISK, "--signal", signal)
            self.assertEqual(result.returncode, 0, result.stdout)
        creates = [call for call in self._calls(log) if call[:2] == ["issue", "create"]]
        self.assertEqual(len(creates), 6)
        self.assertIn("kind:risk", creates[0])
        self.assertIn("[acme] Risk: Client - Gone quiet", creates[0])
        self.assertIn("Signal: Contract or Export Request", creates[3][creates[3].index("--body") + 1])
        self.assertIn("O-Open", sum(self._calls(log), []))

    def test_risk_signal_is_required_on_a_risk_and_refused_elsewhere(self) -> None:
        log = self._issues_env()
        missing = self._issues(*self.OPEN_RISK)
        self.assertEqual(missing.returncode, 1)
        self.assertIn("a Risk needs --signal", missing.stdout)
        self.assertIn("--signal must be one of", self._issues(*self.OPEN_RISK, "--signal", "Unhappy").stdout)
        self.assertIn("a Risk has no Due or Default", self._issues(*self.OPEN_RISK, "--signal", "Silence", "--due", "2026-12-20").stdout)
        gap = [arg if arg != "Risk" else "Gap" for arg in self.OPEN_RISK]
        refused = self._issues(*gap, "--signal", "Silence")
        self.assertEqual(refused.returncode, 1)
        self.assertIn("a Gap has no Signal", refused.stdout)
        self.assertIn("a Risk has no Due or Default", self._issues(*self.OPEN_RISK, "--signal", "Silence", "--default", "Proceed").stdout)
        client_issue = [arg if arg != "Risk" else "Client Issue" for arg in self.OPEN_RISK]
        self.assertIn("a Client Issue has no Signal", self._issues(*client_issue, "--signal", "Silence").stdout)
        self.assertFalse(any(call[:2] == ["issue", "create"] for call in self._calls(log)))

    def test_risk_lists_by_kind_updates_its_signal_and_closes(self) -> None:
        log = self._issues_env([self._ask(1, "2026-12-20"), self._risk(2, "Silence")])
        listed = self._issues("list", "--client", "acme", "--kind", "Risk")
        self.assertEqual(listed.returncode, 0, listed.stdout)
        self.assertIn("| Number | Kind | Area | Status | Due | Signal | Title |", listed.stdout)
        self.assertIn("| 2 | Risk | Client | Open | — | Silence |", listed.stdout)
        self.assertNotIn("| 1 |", listed.stdout)
        updated = self._issues("update", "--client", "acme", "--number", "2", "--signal", "Cost Remark")
        self.assertEqual(updated.returncode, 0, updated.stdout)
        edit = next(call for call in self._calls(log) if call[:2] == ["issue", "edit"])
        self.assertIn("Signal: Cost Remark", edit[edit.index("--body") + 1])
        self.assertIn("a Client Ask has no Signal", self._issues("update", "--client", "acme", "--number", "1", "--signal", "Silence").stdout)
        self.assertIn("--signal must be one of", self._issues("update", "--client", "acme", "--number", "2", "--signal", "Unhappy").stdout)
        closed = self._issues("close", "--client", "acme", "--number", "2", "--resolution", "Owner called; they stay.", "--no-decision")
        self.assertEqual(closed.returncode, 0, closed.stdout)
        self.assertIn(["issue", "close", "2", "--repo", "acme-org/work"], self._calls(log))

    def test_client_issue_list_filters_by_the_client_label(self) -> None:
        log = self._issues_env([self._ask(1, "2026-12-20")])
        result = self._issues("list", "--client", "acme")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("1 client issue(s) for acme", result.stdout)
        lists = [call for call in self._calls(log) if call[:2] == ["issue", "list"]]
        self.assertTrue(lists)
        self.assertTrue(all(call[call.index("--label") + 1] == "client:acme" for call in lists))
        self.assertIn("missing --client", self._issues("list").stdout)

    def test_remind_counts_business_days_across_a_weekend(self) -> None:
        issues = [
            self._ask(1, "2026-12-15"),  # Fri 2026-12-11 to Tue: two business days, remind
            self._ask(2, "2026-12-16"),  # Wed: three business days, not yet
        ]
        self._issues_env(issues)
        self.issues_env["AINATIVE_TODAY"] = "2026-12-11"
        out = self._issues("remind", "--client", "acme").stdout
        self.assertIn("| 1 | 2026-12-15 | Remind", out)
        self.assertNotIn("| 2 |", out)

    def test_client_issue_refuses_contact_details_unknown_values_and_a_disabled_layer(self) -> None:
        self._issues_env()
        bad = list(self.OPEN_ASK)
        bad[bad.index("We need the brand guide.")] = "Email pat@example.com for it."
        self.assertIn("personal contact detail", self._issues(*bad, "--due", "2026-12-20", "--default", "x").stdout)
        self.assertIn("unknown client", self._issues(*[a if a != "acme" else "globex" for a in self.OPEN_ASK]).stdout)
        self.assertIn("--area must be one of", self._issues(*[a if a != "Client" else "Billing" for a in self.OPEN_ASK]).stdout)
        self.assertIn("--role must be an Active role", self._issues(*[a if a != "operator" else "ghost" for a in self.OPEN_ASK]).stdout)
        layer = self.repo / "system" / "work-layer.md"
        layer.write_text(layer.read_text(encoding="utf-8").replace("## Status\nEnabled", "## Status\nDisabled", 1), encoding="utf-8")
        log = Path(self.issues_env["FAKE_GH_LOG"])
        log.unlink(missing_ok=True)
        result = self._issues("list", "--client", "acme")
        self.assertEqual(result.returncode, 1)
        self.assertIn("work layer is Disabled", result.stdout)
        self.assertFalse(log.exists())

    def test_client_issue_close_posts_the_resolution(self) -> None:
        log = self._issues_env([self._ask(5, "2026-12-01")])
        result = self._issues("close", "--client", "acme", "--number", "5", "--resolution", "The old guide stands.", "--default-applied")
        self.assertEqual(result.returncode, 0, result.stdout)
        calls = self._calls(log)
        self.assertIn(["issue", "comment", "5", "--repo", "acme-org/work", "--body", "Resolution: Default applied: The old guide stands."], calls)
        self.assertIn(["issue", "close", "5", "--repo", "acme-org/work"], calls)
        self.assertLess(calls.index(["issue", "comment", "5", "--repo", "acme-org/work", "--body", "Resolution: Default applied: The old guide stands."]),
                        calls.index(["issue", "close", "5", "--repo", "acme-org/work"]))
        self.assertIn("O-Closed", sum(calls, []))

    def test_client_issue_of_another_client_is_refused(self) -> None:
        log = self._issues_env([self._ask(9, "2026-12-01", client="globex")])
        result = self._issues("close", "--client", "acme", "--number", "9", "--resolution", "x")
        self.assertIn("is not an issue of client 'acme'", result.stdout)
        self.assertFalse(any(call[:2] == ["issue", "close"] for call in self._calls(log)))

    def test_remind_names_asks_due_soon_once_and_due_asks(self) -> None:
        issues = [
            self._ask(1, "2026-12-10"),                         # two business days after Tue 2026-12-08: remind
            self._ask(2, "2026-12-10", "\nReminded: 2026-12-07"),  # already reminded: not listed
            self._ask(3, "2026-12-08"),                         # due today: close it
            self._ask(4, "2026-12-31"),                         # not yet
        ]
        self._issues_env(issues)
        out = self._issues("remind", "--client", "acme", "--today", "2026-12-08").stdout
        self.assertIn("| 1 | 2026-12-10 | Remind", out)
        self.assertNotIn("| 2 |", out)
        self.assertIn("| 3 | 2026-12-08 | Due", out)
        self.assertNotIn("| 4 |", out)

    def test_update_role_relabels_the_issue(self) -> None:
        log = self._issues_env([self._ask(5, "2026-12-30")])
        result = self._issues("update", "--client", "acme", "--number", "5", "--role", "reviewer")
        self.assertEqual(result.returncode, 0, result.stdout)
        edit = next(call for call in self._calls(log) if call[:2] == ["issue", "edit"])
        self.assertIn("--add-label", edit)
        self.assertEqual(edit[edit.index("--add-label") + 1], "role:reviewer")
        self.assertEqual(edit[edit.index("--remove-label") + 1], "role:operator")

    def test_update_role_refuses_an_inactive_role_and_another_clients_issue(self) -> None:
        log = self._issues_env([self._ask(5, "2026-12-30"), self._ask(9, "2026-12-30", client="globex")])
        result = self._issues("update", "--client", "acme", "--number", "5", "--role", "ghost")
        self.assertEqual(result.returncode, 1)
        self.assertIn("--role must be an Active role slug", result.stdout)
        result = self._issues("update", "--client", "acme", "--number", "9", "--role", "reviewer")
        self.assertIn("is not an issue of client 'acme'", result.stdout)
        self.assertFalse(any(call[:2] == ["issue", "edit"] for call in self._calls(log)))

    def test_remind_flags_a_notice_after_ten_business_days(self) -> None:
        gap = self._ask(9, "2026-10-01")
        gap["labels"] = [{"name": "client:acme"}, {"name": "kind:gap"}, {"name": "area:client"}, {"name": "role:operator"}]
        self._issues_env([self._ask(6, "2026-11-20"), self._ask(7, "2026-11-25"), self._ask(8, "2026-11-24"), self._ask(10, "2026-11-23"), gap])
        out = self._issues("remind", "--client", "acme", "--today", "2026-12-08").stdout
        self.assertIn("| 6 | 2026-11-20 | Notice", out)
        self.assertIn("| 7 | 2026-11-25 | Due", out)
        self.assertIn("| 8 | 2026-11-24 | Due", out)  # exactly 10 business days overdue: still Due
        self.assertIn("| 10 | 2026-11-23 | Notice", out)  # 11 business days overdue
        self.assertNotIn("| 9 |", out)  # not a Client Ask

    def test_sync_closes_an_orphaned_mirrored_issue(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        orphan = {"number": 21, "title": "[gone #1] Old", "state": "OPEN",
                  "body": "<!-- ainative-key: run:gone:1 -->\nold", "labels": [{"name": "ai-native"}]}
        closed = {"number": 22, "title": "[gone #2] Old", "state": "CLOSED",
                  "body": "<!-- ainative-key: run:gone:2 -->\nold", "labels": [{"name": "ai-native"}]}
        unmarked = {"number": 23, "title": "[acme] Gap: Client - Logo", "state": "OPEN",
                    "body": "Issue: Need it.", "labels": [{"name": "client:acme"}, {"name": "kind:gap"}]}
        log, _ = self._fake_gh([orphan, closed, unmarked])
        dry = self._sync("--dry-run")
        self.assertEqual(dry.returncode, 0, dry.stdout)
        self.assertIn("DRY-RUN gh issue close 21", dry.stdout)
        self.assertNotIn("issue close 21", log.read_text(encoding="utf-8"))
        result = self._sync()
        self.assertEqual(result.returncode, 0, result.stdout)
        calls = log.read_text(encoding="utf-8")
        self.assertIn("issue comment 21 --repo acme-org/work", calls)
        self.assertIn("issue close 21 --repo acme-org/work", calls)
        self.assertNotIn(" 22 ", calls)
        self.assertNotIn(" 23 ", calls)
        self.assertNotIn("issue delete", calls)
        self.assertNotIn("issue reopen 21", calls)
        self.assertIn("closed   run:gone:1 (source gone)", result.stdout)

    def test_one_reminder_only(self) -> None:
        self._issues_env([self._ask(2, "2026-12-10", "\nReminded: 2026-12-07")])
        result = self._issues("update", "--client", "acme", "--number", "2", "--reminded", "2026-12-08")
        self.assertIn("already had its one reminder", result.stdout)

    def test_client_issues_dry_run_changes_nothing(self) -> None:
        log = self._issues_env()
        result = self._issues(*self.OPEN_ASK, "--due", "2026-12-20", "--default", "x", "--dry-run")
        self.assertIn("DRY-RUN gh issue create", result.stdout)
        self.assertFalse(any(call[:2] == ["issue", "create"] for call in self._calls(log)))

    def test_sync_never_touches_client_issues(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        native = self._ask(11, "2026-12-01")
        log, _ = self._fake_gh([native])
        self._sync()
        self.assertNotIn(" 11 ", " " + log.read_text(encoding="utf-8").replace("\n", " ") + " ")

    def test_enabled_work_layer_requires_a_client_issues_project(self) -> None:
        populate(self.repo)
        self._enable_work_layer()
        self.assertIn("an Enabled work layer must name owner/number", run_check(self.repo).stdout)


class AgentPermissionTests(unittest.TestCase):
    """`## Agent Permissions` in system/external-systems.md and the Claude settings it builds (APP-0043)."""

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name) / "repo"
        copy_repo(self.repo)
        write(
            self.repo / "system" / "source-backlog-reviews.md",
            system_header("Source Backlog Reviews", "system/source-backlog-reviews") + "# Reviews\nNone\n\n# Dispositions\nNone\n",
        )
        subprocess.run(["git", "init"], cwd=self.repo, check=True, capture_output=True)
        self.ext = self.repo / "system" / "external-systems.md"
        self.settings = self.repo / ".claude" / "settings.json"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def _setup_scripts(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["python3", str(self.repo / "scripts" / "setup-scripts.py"), *args],
            text=True, capture_output=True, check=False,
        )

    def _record(self, slug: str) -> tuple[int, int]:
        text = self.ext.read_text(encoding="utf-8")
        start = text.index(f"\n# {slug}\n")
        end = text.find("\n# ", start + 1)
        return start, len(text) if end == -1 else end

    def _edit_record(self, slug: str, old: str, new: str) -> None:
        text = self.ext.read_text(encoding="utf-8")
        start, end = self._record(slug)
        record = text[start:end]
        self.assertIn(old, record)
        self.ext.write_text(text[:start] + record.replace(old, new, 1) + text[end:], encoding="utf-8")

    def _set_permissions(self, slug: str, entries: str) -> None:
        text = self.ext.read_text(encoding="utf-8")
        start, end = self._record(slug)
        record = text[start:end]
        head, _, rest = record.partition("## Agent Permissions\n")
        _, _, tail = rest.partition("\n\n## User Setup")
        self.ext.write_text(text[:start] + head + "## Agent Permissions\n" + entries + "\n\n## User Setup" + tail + text[end:], encoding="utf-8")

    def test_shipped_registry_and_settings_pass(self) -> None:
        text = self.ext.read_text(encoding="utf-8")
        self.assertIn("# claude\n## Display Name\nClaude (Anthropic)\n\n## Category\nAI\n\n## Status\nPlanned\n", text)
        out = run_check(self.repo).stdout
        self.assertIn(" 0 error(s)", out, out)
        settings = json.loads(self.settings.read_text(encoding="utf-8"))
        allow = settings["permissions"]["allow"]
        for entry in ("mcp__Google_Drive__read_file_content", "mcp__Google_Docs__read_doc", "mcp__Slack__slack_read_channel", "Bash(gh issue list:*)"):
            self.assertIn(entry, allow)
        for prefix in ("mcp__Gmail", "Bash(python3 scripts/publish-trust-center.py"):
            self.assertFalse([e for e in allow if e.startswith(prefix)], allow)
        for entry in ("mcp__Google_Drive__share_file", "mcp__Google_Drive__trash_file", "mcp__Slack__slack_send_message"):
            self.assertNotIn(entry, allow)

    def test_activate_then_retire_reports_drift(self) -> None:
        self._edit_record("gmail", "## Status\nPlanned\n", "## Status\nActive\n")
        result = self._setup_scripts("--env", "claude")
        self.assertEqual(result.returncode, 0, result.stdout)
        settings = json.loads(self.settings.read_text(encoding="utf-8"))
        self.assertIn("mcp__Gmail__create_draft", settings["permissions"]["allow"])
        self.assertNotIn("mcp__Gmail__send_message", settings["permissions"]["allow"])
        self.assertNotIn("Bash(python3 scripts/publish-trust-center.py --dry-run:*)", settings["permissions"]["allow"])
        for entry in ("Bash(env)", "Bash(printenv)", "Bash(echo $WORDPRESS:*)"):
            self.assertIn(entry, settings["permissions"]["deny"])
        self.assertIn(" 0 error(s)", run_check(self.repo).stdout)
        self.assertEqual(self._setup_scripts("--check").returncode, 0)
        self._edit_record("gmail", "## Status\nActive\n", "## Status\nRetired\n")
        out = run_check(self.repo).stdout
        self.assertIn("allow holds 'mcp__Gmail__create_draft', which no Active record", out)
        self.assertNotEqual(self._setup_scripts("--check").returncode, 0)
        self._setup_scripts("--env", "claude")
        self.assertNotIn("mcp__Gmail__create_draft", self.settings.read_text(encoding="utf-8"))
        self.assertIn(" 0 error(s)", run_check(self.repo).stdout)

    def test_active_grant_missing_from_settings_is_an_error(self) -> None:
        self._edit_record("wordpress", "## Status\nPlanned\n", "## Status\nActive\n")
        out = run_check(self.repo).stdout
        self.assertIn("allow lacks 'Bash(python3 scripts/publish-trust-center.py --dry-run:*)'", out)

    def test_writer_keeps_other_allow_entries_and_deny_entries(self) -> None:
        self.settings.write_text(json.dumps({
            "model": "opus",
            "permissions": {"allow": ["Bash(python3 scripts/check.py:*)", "mcp__Stale__tool"], "deny": ["Bash(rm -rf:*)"]},
        }), encoding="utf-8")
        self._edit_record("wordpress", "## Status\nPlanned\n", "## Status\nActive\n")
        out = run_check(self.repo).stdout
        self.assertIn("allow holds 'mcp__Stale__tool'", out)
        self.assertIn("deny lacks", out)
        self._setup_scripts()
        settings = json.loads(self.settings.read_text(encoding="utf-8"))
        self.assertEqual(settings["model"], "opus")
        allow = settings["permissions"]["allow"]
        for entry in ("Bash(python3 scripts/check.py:*)", "Bash(python3 scripts/publish-trust-center.py --dry-run:*)", "Bash(gh issue list:*)"):
            self.assertIn(entry, allow)
        self.assertNotIn("mcp__Stale__tool", allow)
        self.assertEqual(settings["permissions"]["deny"][0], "Bash(rm -rf:*)")
        self.assertIn("Read(./.env)", settings["permissions"]["deny"])
        self.assertIn(" 0 error(s)", run_check(self.repo).stdout)

    def test_missing_settings_is_an_error(self) -> None:
        self.settings.unlink()
        self.assertIn(".claude/settings.json: missing", run_check(self.repo).stdout)
        self.settings.write_text("{not json", encoding="utf-8")
        self.assertIn(".claude/settings.json: not valid JSON", run_check(self.repo).stdout)

    def test_entries_are_linted(self) -> None:
        self._set_permissions("google-calendar", "\n".join([
            "- MCP server: Google Calendar",
            "- Command: `printenv WORDPRESS_APP_PASSWORD`",
            "- Command: `gh issue list | tee out`",
            "- Command: `bash`",
            "- Command: `op read`",
            "- Web fetch: https://example.com/",
            "- Shell: ls",
        ]))
        out = run_check(self.repo).stdout
        self.assertIn("server and tool names are letters", out)
        self.assertIn("can print the environment or a file is never granted", out)
        self.assertIn("holds no shell metacharacter", out)
        self.assertIn("an interpreter is granted only with a repository script path", out)
        self.assertIn("no command-line access to a password manager", out)
        self.assertIn("Web fetch names one exact lowercase host", out)
        self.assertIn("'Shell: ls' is not an entry", out)

    def test_interpreter_and_inline_code_prefixes_are_refused(self) -> None:
        refused = {
            "python3": "an interpreter is granted only with a repository script path",
            "node app": "'app' is not one",
            "python3 -m http.server": "'-m' is not one",
            "python3 /etc/x.py": "an interpreter is granted only with a repository script path",
            "python3 ../x.py": "an interpreter is granted only with a repository script path",
            "python3 -c": "'-c' is an inline-code flag",
            "bash -c": "'-c' is an inline-code flag",
            "node -e": "'-e' is an inline-code flag",
            "gh --eval x": "'--eval' is an inline-code flag",
            "gh --command x": "'--command' is an inline-code flag",
            "sudo gh": "'sudo' is never granted anywhere",
            "gh sudo x": "'sudo' is never granted anywhere",
            "gh eval x": "'eval' is never granted anywhere",
            "gh exec x": "'exec' is never granted anywhere",
            "gh xargs rm": "'xargs' is never granted anywhere",
            "python3 scripts/client-issues.py env": "'env' is never granted anywhere",
        }
        allowed = ("python3 scripts/client-issues.py", "gh issue list")
        self._set_permissions("google-calendar", "\n".join(f"- Command: `{prefix}`" for prefix in (*refused, *allowed)))
        out = run_check(self.repo).stdout.splitlines()
        for prefix, message in refused.items():
            with self.subTest(prefix=prefix):
                lines = [line for line in out if repr(f"Command: `{prefix}`") in line]
                self.assertTrue(lines, prefix)
                self.assertIn("ERROR", lines[0])
                self.assertIn(message, lines[0])
        for prefix in allowed:
            with self.subTest(prefix=prefix):
                self.assertFalse([line for line in out if repr(f"Command: `{prefix}`") in line])

    def test_valid_entry_kinds_pass_and_map_to_claude(self) -> None:
        shipped = set(json.loads(self.settings.read_text(encoding="utf-8"))["permissions"]["allow"])
        self._set_permissions("google-calendar", "- MCP server: Calendar\n- Web fetch: docs.example.com\n- Web search")
        self._setup_scripts("--env", "claude")
        allow = json.loads(self.settings.read_text(encoding="utf-8"))["permissions"]["allow"]
        self.assertEqual(sorted(set(allow) - shipped), ["WebFetch(domain:docs.example.com)", "WebSearch", "mcp__Calendar"])
        self.assertIn(" 0 error(s)", run_check(self.repo).stdout)

    def test_password_manager_grants_nothing(self) -> None:
        self._set_permissions("password-manager", "- Web search")
        self.assertIn("the password manager grants the agent nothing", run_check(self.repo).stdout)

    def test_other_vendors_are_not_built(self) -> None:
        for vendor in ("openai", "gemini"):
            result = self._setup_scripts("--env", vendor)
            self.assertIn("permission settings are not built for", result.stdout)
        agents = self.repo / "AGENTS.md"
        agents.write_text(agents.read_text(encoding="utf-8").replace("## Vendor\nClaude\n", "## Vendor\nOpenAI\n", 1), encoding="utf-8")
        self._edit_record("wordpress", "## Status\nPlanned\n", "## Status\nActive\n")
        out = run_check(self.repo).stdout
        self.assertIn("permission settings are not built for OpenAI yet", out)
        self.assertNotIn("allow lacks", out)

    def test_ai_category_is_known(self) -> None:
        self._edit_record("claude", "## Category\nAI\n", "## Category\nModel\n")
        self.assertIn("'Model' is not a category", run_check(self.repo).stdout)


class LegalDocumentTests(unittest.TestCase):
    """system/legal/ and system/organization.md (APP-0030)."""

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name) / "repo"
        copy_repo(self.repo)
        write(
            self.repo / "system" / "source-backlog-reviews.md",
            system_header("Source Backlog Reviews", "system/source-backlog-reviews") + "# Reviews\nNone\n\n# Dispositions\nNone\n",
        )
        subprocess.run(["git", "init"], cwd=self.repo, check=True, capture_output=True)
        self.legal = self.repo / "system" / "legal"
        self.readme = self.legal / "README.md"
        self.org = self.repo / "system" / "organization.md"
        # Each test sets the statuses it needs, whatever the repository's own set has been approved to.
        self.readme.write_text(self.readme.read_text(encoding="utf-8").replace("| Approved |", "| Draft |"), encoding="utf-8")
        # ...and starts from an empty organization record, whatever values the repository holds.
        org = self.org.read_text(encoding="utf-8")
        head, _, body = org.partition("# Operating Entity\n")
        body = re.sub(r"(## [^\n]+\n)[^\n#][^\n]*\n", r"\1None\n", body)
        self.org.write_text(head + "# Operating Entity\n" + body, encoding="utf-8")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def edit(self, path: Path, old: str, new: str) -> None:
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def approve(self, name: str) -> None:
        lines = self.readme.read_text(encoding="utf-8").splitlines()
        out = [line[: line.rindex("| Draft |")] + "| Approved |" if line.startswith(f"| [{name}]") else line for line in lines]
        self.readme.write_text("\n".join(out) + "\n", encoding="utf-8")

    def test_legal_set_passes_with_no_warnings(self) -> None:
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("WARN  system/legal/", result.stdout)

    def test_unpublished_subprocessor_list_is_a_reference_warning(self) -> None:
        self.edit(self.readme, "| Subprocessors | Policy | yes |", "| Subprocessors | Policy | no |")
        result = run_check(self.repo)
        self.assertIn("WARN  system/legal/data-processing-addendum.md: Trust Center reference /trust/subprocessors", result.stdout)

    def test_unknown_placeholder_is_an_error(self) -> None:
        self.edit(self.legal / "refund-policy.md", "[Billing Email]", "[Customer Name]")
        self.assertIn("[Customer Name] is not a placeholder", run_check(self.repo).stdout)

    def test_markdown_link_text_is_not_a_placeholder(self) -> None:
        self.edit(self.legal / "refund-policy.md", "## 1. Purpose", "## 1. Purpose\n\nSee [the support policy](support-policy.md).")
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_unresolved_reference_warns_in_draft_and_errors_when_approved(self) -> None:
        self.edit(self.legal / "refund-policy.md", "## 1. Purpose", "## 1. Purpose\n\nSee https://[Public Domain]/trust/nowhere and [x](missing.md).")
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("WARN  system/legal/refund-policy.md: Trust Center reference /trust/nowhere", result.stdout)
        self.assertIn("WARN  system/legal/refund-policy.md: link to 'missing.md'", result.stdout)
        self.approve("refund-policy.md")
        result = run_check(self.repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ERROR system/legal/refund-policy.md: Trust Center reference /trust/nowhere", result.stdout)
        self.assertIn("ERROR system/legal/refund-policy.md: link to 'missing.md'", result.stdout)

    def test_reference_to_unpublished_guide_does_not_resolve(self) -> None:
        self.edit(self.legal / "refund-policy.md", "## 1. Purpose", "## 1. Purpose\n\nhttps://[Public Domain]/trust/master-subscription-agreement-guide")
        self.assertIn("/trust/master-subscription-agreement-guide is not a published document", run_check(self.repo).stdout)

    def test_registry_and_disk_must_match(self) -> None:
        write(self.legal / "extra-policy.md", system_header("Extra Policy", "system/legal-document", fmt_version("system/legal-document")) + "# Extra Policy\n")
        self.assertIn("registry is missing a row for 'extra-policy.md'", run_check(self.repo).stdout)
        (self.legal / "extra-policy.md").unlink()
        (self.legal / "refund-policy.md").unlink()
        self.assertIn("registry lists 'refund-policy.md', which is not on disk", run_check(self.repo).stdout)

    def test_registry_vocabularies_and_rules(self) -> None:
        self.edit(self.readme, "| Refund Policy | Policy | yes | 4 | Draft |", "| Refund Policy | Agreement | maybe | 3 | Final |")
        out = run_check(self.repo).stdout
        self.assertIn("Publish must be yes or no", out)
        self.assertIn("Status 'Final' is not a legal document status", out)
        self.assertIn("Sort Order 3 is already used by", out)
        self.assertIn("exactly one document must have Role Agreement, found 2", out)
        self.edit(self.readme, "| Guide | no |", "| Guide | yes |")
        self.assertIn("a Guide is never published", run_check(self.repo).stdout)

    def test_reference_to_unpublished_guide_errors_when_approved(self) -> None:
        self.edit(self.legal / "refund-policy.md", "## 1. Purpose", "## 1. Purpose\n\nhttps://[Public Domain]/trust/master-subscription-agreement-guide.")
        self.assertIn("WARN  system/legal/refund-policy.md: Trust Center reference /trust/master-subscription-agreement-guide", run_check(self.repo).stdout)
        self.approve("refund-policy.md")
        result = run_check(self.repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ERROR system/legal/refund-policy.md: Trust Center reference /trust/master-subscription-agreement-guide", result.stdout)

    def test_role_publish_and_sort_order_values(self) -> None:
        self.edit(self.readme, "| Refund Policy | Policy | yes | 4 |", "| Refund Policy | Addendum | true | 4.5 |")
        self.edit(self.readme, "| Support Policy | Policy | yes |", "| Support Policy | Policy | Yes |")
        out = run_check(self.repo).stdout
        self.assertIn("ERROR system/legal/README.md -> refund-policy.md: Role 'Addendum' is not a legal document role", out)
        self.assertIn("ERROR system/legal/README.md -> refund-policy.md: Publish must be yes or no", out)
        self.assertIn("ERROR system/legal/README.md -> refund-policy.md: Sort Order must be a whole number", out)
        self.assertIn("ERROR system/legal/README.md -> support-policy.md: Publish must be yes or no", out)

    def test_document_header_format_and_keys(self) -> None:
        self.edit(self.legal / "refund-policy.md", "format: system/legal-document", "format: system/product")
        version = fmt_version("system/legal-document")
        self.edit(self.legal / "support-policy.md", f"format_version: {version}\n", f"format_version: {version}\nstatus: Draft\n")
        out = run_check(self.repo).stdout
        self.assertIn("ERROR system/legal/refund-policy.md: header format must be 'system/legal-document'", out)
        self.assertIn("ERROR system/legal/support-policy.md: header keys must be", out)

    def test_secret_and_card_number_are_errors(self) -> None:
        self.edit(self.legal / "support-policy.md", "## 1. Purpose", "## 1. Purpose\n\napi_key: abc123\n\n4111 1111 1111 1111")
        out = run_check(self.repo).stdout
        self.assertIn("ERROR system/legal/support-policy.md: holds a credential-like value", out)
        self.assertIn("ERROR system/legal/support-policy.md: holds a card or bank number", out)

    def test_organization_domain_path_and_field_order(self) -> None:
        self.edit(self.org, "## Public Domain\nNone", "## Public Domain\nexample.com/trust")
        self.assertIn("ERROR system/organization.md -> ## Public Domain: must be a lowercase host", run_check(self.repo).stdout)
        self.edit(self.org, "## Public Domain\nexample.com/trust", "## Public Domain\nexample.com")
        self.edit(self.org, "## Legal Email\nNone\n\n## Support Email\nNone", "## Support Email\nNone\n\n## Legal Email\nNone")
        self.assertIn("ERROR system/organization.md -> # Operating Entity: ## sections must be", run_check(self.repo).stdout)
        self.edit(self.org, "## Support Email\nNone\n\n## Legal Email\nNone", "## Legal Email\nNone")
        self.assertIn("ERROR system/organization.md -> # Operating Entity: ## sections must be", run_check(self.repo).stdout)

    def test_title_and_first_heading_must_match(self) -> None:
        self.edit(self.legal / "support-policy.md", "title: Support Policy", "title: Help Policy")
        out = run_check(self.repo).stdout
        self.assertIn("must equal the registry Title 'Support Policy'", out)
        self.assertIn("first line must be '# Help Policy'", out)

    def test_organization_shapes_are_checked(self) -> None:
        self.edit(self.org, "## Public Domain\nNone", "## Public Domain\nhttps://example.com/")
        self.edit(self.org, "## Legal Email\nNone", "## Legal Email\nlegal at example")
        self.edit(self.org, "## Support Time Zone\nNone", "## Support Time Zone\nMars/Olympus")
        out = run_check(self.repo).stdout
        self.assertIn("## Public Domain: must be a lowercase host", out)
        self.assertIn("## Legal Email: must be an email address or None", out)
        self.assertIn("'Mars/Olympus' is not an IANA time zone name", out)

    def test_valid_organization_passes(self) -> None:
        self.edit(self.org, "## Public Domain\nNone", "## Public Domain\nexample.com")
        self.edit(self.org, "## Legal Email\nNone", "## Legal Email\nlegal@example.com")
        self.edit(self.org, "## Support Time Zone\nNone", "## Support Time Zone\nAmerica/New_York")
        result = run_check(self.repo)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_none_organization_field_warns_once_a_document_is_approved(self) -> None:
        self.assertNotIn("None while a legal document is Approved", run_check(self.repo).stdout)
        self.approve("support-policy.md")
        self.assertIn("WARN  system/organization.md -> ## Support Email: None while a legal document is Approved", run_check(self.repo).stdout)

    def test_publications_log_is_checked(self) -> None:
        log = self.legal / "publications.md"
        self.edit(log, "# Releases\nNone", "# Releases\n| Release | Published | Index URL | Commit |\n| --- | --- | --- | --- |\n| 1 | 2026-12-10 | https://example.com/trust/v1/ | abc1234 |\n| 3 | 2026-12-09 | https://example.com/trust/v2/ | XYZ |")
        out = run_check(self.repo).stdout
        self.assertIn("releases must be numbered 1, 2, 3, ... in order (expected 2)", out)
        self.assertIn("is earlier than the release before it", out)
        self.assertIn("Index URL must be https://<Public Domain>/trust/v3/", out)
        self.assertIn("Commit must be a 7 to 40 character lowercase hex hash", out)

    def test_publications_product_pages_are_checked(self) -> None:
        self.edit(self.legal / "publications.md", "# Product Pages\nNone", "# Product Pages\n| Product | URL | Published | Commit |\n| --- | --- | --- | --- |\n| Ghost Plan | https://example.com/trust/products/ghost-plan/ | 2026-12-10 | NOTHEX |\n| Ghost Plan | https://example.com/trust/products/ghost-plan/ | 12/10/2026 | abc1234 |")
        out = run_check(self.repo).stdout
        self.assertIn("Ghost Plan: is not a product in system/products/ or archive/products/", out)
        self.assertIn("Ghost Plan: Commit must be a 7 to 40 character lowercase hex hash", out)
        self.assertIn("Ghost Plan: a product has exactly one row, updated in place", out)
        self.assertIn("Ghost Plan: Published must be YYYY-MM-DD", out)

    def test_publications_index_url_uses_the_public_domain(self) -> None:
        self.edit(self.org, "## Public Domain\nNone", "## Public Domain\nexample.com")
        self.edit(self.legal / "publications.md", "# Releases\nNone", "# Releases\n| Release | Published | Index URL | Commit |\n| --- | --- | --- | --- |\n| 1 | 2026-12-10 | https://other.org/trust/v1/ | abc1234 |")
        self.assertIn("Index URL host 'other.org' is not the Public Domain 'example.com'", run_check(self.repo).stdout)

    def test_publications_log_is_required_and_not_a_legal_document(self) -> None:
        result = run_check(self.repo)
        self.assertNotIn("registry is missing a row for 'publications.md'", result.stdout)
        (self.legal / "publications.md").unlink()
        self.assertIn("missing Trust Center publications log", run_check(self.repo).stdout)

    def test_organization_record_is_required(self) -> None:
        self.org.unlink()
        self.assertIn("system/organization.md: required system record is missing", run_check(self.repo).stdout)


if __name__ == "__main__":
    unittest.main()
