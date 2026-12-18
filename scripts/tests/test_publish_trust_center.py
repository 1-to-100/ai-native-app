#!/usr/bin/env python3
"""Regression tests for scripts/publish-trust-center.py: the converter, the refusals, the dry run, and a live run
against a local fake WordPress server."""
from __future__ import annotations

import base64
import importlib.util
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "publish-trust-center.py"
OPERATOR = "operator@example.com"
PRODUCT_VERSION = int(re.search(r"\(version (\d+)\)", (ROOT / "formats" / "system" / "product.md").read_text(encoding="utf-8").splitlines()[0]).group(1))
PASSWORD = "abcd efgh ijkl mnop"
ORGANIZATION = {
    "Operating Entity Name": "Example Software, Inc.",
    "Operating Entity Type": "corporation",
    "Formation Jurisdiction": "Delaware",
    "Public Domain": "example.com",
    "Legal Email": "legal@example.com",
    "Support Email": "support@example.com",
    "Security Email": "security@example.com",
    "Billing Email": "billing@example.com",
    "Support Time Zone": "America/New_York",
}


def load_module():
    spec = importlib.util.spec_from_file_location("publish_trust_center", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeWordPress:
    """An in-memory WordPress pages endpoint that requires Basic authentication."""

    def __init__(self, user: str, password: str) -> None:
        self.pages: list[dict] = []
        self.expected = "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()
        self.log: list[tuple[str, str]] = []
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args) -> None:  # silence the server
                pass

            def reply(self, code: int, body) -> None:
                data = json.dumps(body).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def authorized(self) -> bool:
                if self.headers.get("Authorization") != fake.expected:
                    self.reply(401, {"code": "rest_not_logged_in"})
                    return False
                return True

            def do_GET(self) -> None:
                if not self.authorized():
                    return
                url = urlparse(self.path)
                query = {key: values[0] for key, values in parse_qs(url.query).items()}
                fake.log.append(("GET", url.path))
                found = [
                    page for page in fake.pages
                    if page["slug"] == query.get("slug") and str(page["parent"]) == query.get("parent", "0")
                ]
                self.reply(200, found)

            def do_POST(self) -> None:
                if not self.authorized():
                    return
                url = urlparse(self.path)
                data = json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode())
                fake.log.append(("POST", url.path))
                match = re.fullmatch(r"/wp-json/wp/v2/pages/(\d+)", url.path)
                if match:
                    page = next(page for page in fake.pages if page["id"] == int(match.group(1)))
                    page.update({key: data[key] for key in ("title", "content") if key in data})
                    page["updates"] += 1
                    self.reply(200, page)
                    return
                page = {"id": len(fake.pages) + 1, "slug": data["slug"], "parent": data["parent"], "title": data["title"],
                        "content": data["content"], "status": data["status"], "updates": 0}
                fake.pages.append(page)
                self.reply(201, page)

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def page(self, path: str) -> dict | None:
        parent = 0
        found = None
        for slug in path.split("/"):
            found = next((page for page in self.pages if page["slug"] == slug and page["parent"] == parent), None)
            if found is None:
                return None
            parent = found["id"]
        return found


class PublishTrustCenterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name) / "repo"
        shutil.copytree(ROOT / "system", self.repo / "system")
        shutil.copytree(ROOT / "archive", self.repo / "archive")
        self.org = self.repo / "system" / "organization.md"
        self.readme = self.repo / "system" / "legal" / "README.md"
        self.log = self.repo / "system" / "legal" / "publications.md"
        self.log.write_text(
            "---\ntitle: Trust Center Publications\nformat: system/legal-publications\nformat_version: 2\n"
            f"created: 2026-12-10\ncreated_by: {OPERATOR}\nupdated: 2026-12-10\nupdated_by: {OPERATOR}\n---\n\n"
            "# Releases\nNone\n\n# Product Pages\nNone\n",
            encoding="utf-8",
        )
        self.fill_organization()
        self.approve_all()
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        self.commit("start")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def commit(self, message: str) -> None:
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True)
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test", "commit", "-q", "-m", message],
            cwd=self.repo, check=True,
        )

    def fill_organization(self, skip: str | None = None) -> None:
        text = self.org.read_text(encoding="utf-8")
        for field, value in ORGANIZATION.items():
            if field != skip:
                text = re.sub(rf"(## {re.escape(field)}\n)[^\n]*", rf"\g<1>{value}", text)
        self.org.write_text(text, encoding="utf-8")

    def approve_all(self) -> None:
        self.readme.write_text(self.readme.read_text(encoding="utf-8").replace("| Draft |", "| Approved |"), encoding="utf-8")

    def write_product(self, slug: str, name: str, folder: str = "system/products", extra: str = "") -> Path:
        path = self.repo / folder / f"{slug}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"---\ntitle: {name}\nformat: system/product\nformat_version: {PRODUCT_VERSION}\ncreated: 2026-12-10\ncreated_by: {OPERATOR}\n"
            f"updated: 2026-12-10\nupdated_by: {OPERATOR}\n---\n\n# {name}\n\n## Slug\n{slug}\n\n"
            f"## Description\nWhat {name} is.{extra}\n\n## Specification\nSPEC-LINE-{slug}\n\n## Pricing Model\nFixed Fee\n\n## Contract Category\nSubscription Services\n\n"
            "## Pricing Unit\nUNIT-SECRET\n\n## Standard Price\n9876 USD Monthly\n\n"
            "## Price Options\n| Label | Price |\n| --- | --- |\n| OPTION-SECRET | 9000.00 USD Monthly |\n\n"
            "## Price Floor\n8765.00 USD Monthly\n\n## Floor Approver\nAPPROVER-SECRET\n\n"
            "## Default Discounts\n| Condition | Discount |\n| --- | --- |\n| Term of at least 24 months | 37% |\n\n"
            "## Convenience Exit Flexibility\nYes\n\n"
            "## Deliverables\n| Item | Frequency | Quantity | Definition |\n| --- | --- | --- | --- |\n"
            f"| Monthly review | Monthly | 1 | A review of {name}. |\n\n"
            "## Client Responsibilities\nProvide access.\n\n## Service Limits\nOne workspace.\n\n## Exclusions\nCustom code.\n\n"
            "## Onboarding\nONBOARDING-SECRET\n\n## Internal Notes\nINTERNAL-SECRET margin note.\n",
            encoding="utf-8",
        )
        return path

    def run_script(self, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        full = {key: value for key, value in os.environ.items() if not key.startswith("WORDPRESS_")}
        full["AINATIVE_TODAY"] = "2026-12-10"
        full.update(env or {})
        return subprocess.run(["python3", str(SCRIPT), "--root", str(self.repo), *args], text=True, capture_output=True, env=full, check=False)

    def dry_run(self) -> tuple[subprocess.CompletedProcess[str], Path]:
        out = Path(self.temp.name) / "preview"
        return self.run_script("--dry-run", "--out", str(out)), out

    def assert_refused(self, result: subprocess.CompletedProcess[str], out: Path, message: str) -> None:
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(message, result.stdout)
        self.assertFalse(out.exists(), "a refused run writes no page")
        self.assertIn("# Releases\nNone", self.log.read_text(encoding="utf-8"), "a refused run writes no log row")

    # -- converter ---------------------------------------------------------------

    def test_converter_handles_the_markdown_the_documents_use(self) -> None:
        module = load_module()
        rendered = module.markdown_to_html(
            "## 1. Purpose\n\nThe **Agreement** and the *Policy* at https://example.com/trust.\n\n"
            "1. One item.  \n2. Two items with [a link](https://example.com/x/).\n\n"
            "| A | B |\n| :---- | ----: |\n| x & y | `z` |\n\n---\n"
        )
        self.assertIn("<h2>1. Purpose</h2>", rendered)
        self.assertIn("<strong>Agreement</strong>", rendered)
        self.assertIn("<em>Policy</em>", rendered)
        self.assertIn('<a href="https://example.com/trust">https://example.com/trust</a>.', rendered)
        self.assertIn("<ol><li>One item.</li><li>Two items with <a href=\"https://example.com/x/\">a link</a>.</li></ol>", rendered)
        self.assertIn("<td>x &amp; y</td><td><code>z</code></td>", rendered)
        self.assertIn("<hr>", rendered)

    def test_escaped_pipe_renders_as_one_cell(self) -> None:
        module = load_module()
        rendered = module.markdown_to_html("| A | B |\n| --- | --- |\n| x \\| y | z |\n")
        self.assertIn("<td>x | y</td><td>z</td>", rendered)
        rows = module.table_rows("| A | B |\n| --- | --- |\n| x \\| y | z |\n", ["A", "B"])
        self.assertEqual(rows, [{"A": "x | y", "B": "z"}])

    # -- dry run -------------------------------------------------------------------

    def test_dry_run_builds_every_page(self) -> None:
        result, out = self.dry_run()
        self.assertEqual(result.returncode, 0, result.stdout)
        registry = load_module().read_registry(self.repo)
        published = [row["slug"] for row in registry if row["Publish"] == "yes"]
        self.assertNotIn("master-subscription-agreement-guide", published)
        expected = {"trust", "trust/releases", "trust/v1"} | {f"trust/{slug}" for slug in published} | {f"trust/v1/{slug}" for slug in published}
        found = {str(path.parent.relative_to(out)) for path in out.rglob("index.html")}
        self.assertEqual(found, expected)
        for path in out.rglob("index.html"):
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"\[(Operating Entity Name|Public Domain|Legal Email|Support Email)\]")
            self.assertIn('class="trust-center-menu"', text)
        msa = (out / "trust" / "v1" / "master-subscription-agreement" / "index.html").read_text(encoding="utf-8")
        self.assertIn("Example Software, Inc. Master Subscription Agreement", msa)
        self.assertIn('href="https://example.com/trust/v1/support-policy/"', msa)  # the release menu
        self.assertIn("Release 1. Effective 2026-12-10.", msa)
        current = (out / "trust" / "master-subscription-agreement" / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="https://example.com/trust/support-policy/"', current)  # the current menu
        self.assertNotIn("/trust/v1/", current)
        for path in out.rglob("index.html"):
            self.assertNotRegex(path.read_text(encoding="utf-8"), r'href="[^"]*\.md[#"]', "no .md link is published")
        index = (out / "trust" / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="https://example.com/trust/releases/"', index)
        self.assertFalse(self.log.read_text(encoding="utf-8").count("| 1 |"), "a dry run writes nothing")

    def test_relative_links_point_at_current_addresses(self) -> None:
        policy = self.repo / "system" / "legal" / "refund-policy.md"
        policy.write_text(policy.read_text(encoding="utf-8").replace("## 1. Purpose", "## 1. Purpose\n\nSee [the Support Policy](support-policy.md) and [its scope](support-policy.md#2-scope).", 1), encoding="utf-8")
        result, out = self.dry_run()
        self.assertEqual(result.returncode, 0, result.stdout)
        page = (out / "trust" / "v1" / "refund-policy" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<a href="https://example.com/trust/support-policy/">the Support Policy</a>', page)
        self.assertIn('<a href="https://example.com/trust/support-policy/#2-scope">its scope</a>', page)

    def test_refuses_a_draft_published_document(self) -> None:
        self.readme.write_text(self.readme.read_text(encoding="utf-8").replace("| Support Policy | Policy | yes | 5 | Approved |", "| Support Policy | Policy | yes | 5 | Draft |"), encoding="utf-8")
        result, out = self.dry_run()
        self.assert_refused(result, out, "Draft and cannot be published: Support Policy")

    def test_refuses_a_missing_organization_value(self) -> None:
        text = self.org.read_text(encoding="utf-8")
        self.org.write_text(text.replace("## Billing Email\nbilling@example.com", "## Billing Email\nNone"), encoding="utf-8")
        result, out = self.dry_run()
        self.assert_refused(result, out, "no value for: Billing Email")

    def test_an_unused_none_value_does_not_refuse(self) -> None:
        for path in (self.repo / "system" / "legal").glob("*.md"):
            if path.name not in {"README.md", "publications.md", "master-subscription-agreement-guide.md"}:
                path.write_text(path.read_text(encoding="utf-8").replace("[Billing Email]", "billing@example.com"), encoding="utf-8")
        text = self.org.read_text(encoding="utf-8")
        self.org.write_text(text.replace("## Billing Email\nbilling@example.com", "## Billing Email\nNone"), encoding="utf-8")
        result, _ = self.dry_run()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_refuses_a_misnumbered_release_log(self) -> None:
        self.log.write_text(self.log.read_text(encoding="utf-8").replace(
            "# Releases\nNone",
            "# Releases\n| Release | Published | Index URL | Commit |\n| --- | --- | --- | --- |\n"
            "| 1 | 2026-12-01 | https://example.com/trust/v1/ | abc1234 |\n| 1 | 2026-12-02 | https://example.com/trust/v1/ | abc1235 |",
        ), encoding="utf-8")
        before = self.log.read_text(encoding="utf-8")
        result, out = self.dry_run()
        self.assertEqual(result.returncode, 1)
        self.assertIn("releases must be numbered", result.stdout)
        self.assertFalse(out.exists())
        self.assertEqual(self.log.read_text(encoding="utf-8"), before)

    def test_a_draft_guide_does_not_block_publishing(self) -> None:
        self.readme.write_text(self.readme.read_text(encoding="utf-8").replace("| Guide | no | 7 | Approved |", "| Guide | no | 7 | Draft |"), encoding="utf-8")
        result, _ = self.dry_run()
        self.assertEqual(result.returncode, 0, result.stdout)

    # -- live run -----------------------------------------------------------------------

    def test_live_run_needs_credentials_from_the_environment(self) -> None:
        result = self.run_script("--operator", OPERATOR)
        self.assertEqual(result.returncode, 1)
        self.assertIn("set WORDPRESS_SITE, WORDPRESS_USER, and WORDPRESS_APP_PASSWORD", result.stdout)

    def test_live_releases_are_created_once_and_current_pages_updated(self) -> None:
        fake = FakeWordPress("publisher", PASSWORD)
        self.addCleanup(fake.close)
        fake.pages.append({"id": 1, "slug": "trust", "parent": 0, "title": "Trust", "content": "", "status": "publish", "updates": 0})
        env = {"WORDPRESS_SITE": fake.url, "WORDPRESS_USER": "publisher", "WORDPRESS_APP_PASSWORD": PASSWORD}

        first = self.run_script("--operator", OPERATOR, env=env)
        self.assertEqual(first.returncode, 0, first.stdout)
        self.assertNotIn(PASSWORD, first.stdout + first.stderr)
        self.assertIsNotNone(fake.page("trust/v1/master-subscription-agreement"))
        self.assertIsNotNone(fake.page("trust/master-subscription-agreement"))
        self.assertIsNotNone(fake.page("trust/releases"))
        self.assertIsNone(fake.page("trust/v1/master-subscription-agreement-guide"))
        log = self.log.read_text(encoding="utf-8")
        self.assertRegex(log, r"\| 1 \| 2026-12-10 \| https://example.com/trust/v1/ \| [0-9a-f]{12} \|")
        self.assertIn(f"updated_by: {OPERATOR}", log)

        self.assertEqual(self.run_script("--operator", OPERATOR, env=env).returncode, 1, "uncommitted publications.md blocks a live run")
        self.commit("release 1")
        policy = self.repo / "system" / "legal" / "support-policy.md"
        policy.write_text(policy.read_text(encoding="utf-8").replace("## 1. Purpose", "## 1. Purpose\n\nChanged for release 2.", 1), encoding="utf-8")
        self.commit("change")
        v1 = dict(fake.page("trust/v1/support-policy"))
        second = self.run_script("--operator", OPERATOR, env=env)
        self.assertEqual(second.returncode, 0, second.stdout)
        self.assertEqual(fake.page("trust/v1/support-policy"), v1, "release 1 must not change")
        self.assertIn("Changed for release 2.", fake.page("trust/v2/support-policy")["content"])
        self.assertIn("Changed for release 2.", fake.page("trust/support-policy")["content"])
        self.assertIn("Release 2", fake.page("trust/releases")["content"])
        self.assertIn("Release 1", fake.page("trust/releases")["content"])
        self.assertRegex(self.log.read_text(encoding="utf-8"), r"\| 2 \| 2026-12-10 \| https://example.com/trust/v2/ \|")

        # The site already holds the release the log would create next: refuse and change nothing.
        self.commit("release 2")
        policy.write_text(policy.read_text(encoding="utf-8").replace("Changed for release 2.", "Changed for release 3."), encoding="utf-8")
        self.commit("change again")
        fake.pages.append({"id": 999, "slug": "v3", "parent": 1, "title": "stray", "content": "", "status": "publish", "updates": 0})
        before = json.dumps(fake.pages, sort_keys=True)
        third = self.run_script("--operator", OPERATOR, env=env)
        self.assertEqual(third.returncode, 1)
        self.assertIn("release 3 already exists", third.stdout)
        self.assertEqual(json.dumps(fake.pages, sort_keys=True), before)

    def test_a_rejected_password_is_never_disclosed(self) -> None:
        fake = FakeWordPress("publisher", "the right fake password")
        self.addCleanup(fake.close)
        fake.pages.append({"id": 1, "slug": "trust", "parent": 0, "title": "Trust", "content": "", "status": "publish", "updates": 0})
        env = {"WORDPRESS_SITE": fake.url, "WORDPRESS_USER": "publisher", "WORDPRESS_APP_PASSWORD": PASSWORD}
        result = self.run_script("--operator", OPERATOR, env=env)
        self.assertEqual(result.returncode, 1)
        self.assertIn("WordPress answered 401", result.stdout)
        for text in (result.stdout, result.stderr, self.log.read_text(encoding="utf-8")):
            self.assertNotIn(PASSWORD, text)
            self.assertNotIn(base64.b64encode(f"publisher:{PASSWORD}".encode()).decode(), text)
        self.assertIn("# Releases\nNone", self.log.read_text(encoding="utf-8"))

    def test_live_run_requires_https_away_from_localhost(self) -> None:
        env = {"WORDPRESS_SITE": "http://example.com", "WORDPRESS_USER": "u", "WORDPRESS_APP_PASSWORD": PASSWORD}
        result = self.run_script("--operator", OPERATOR, env=env)
        self.assertEqual(result.returncode, 1)
        self.assertIn("must be an https:// address", result.stdout)

    def test_live_run_refuses_a_site_on_another_host(self) -> None:
        env = {"WORDPRESS_SITE": "https://other.example.org", "WORDPRESS_USER": "u", "WORDPRESS_APP_PASSWORD": PASSWORD}
        result = self.run_script("--operator", OPERATOR, env=env)
        self.assertEqual(result.returncode, 1)
        self.assertIn("does not match the Public Domain", result.stdout)
        self.assertNotIn(PASSWORD, result.stdout)

    # -- product terms pages ------------------------------------------------------------

    def test_product_pages_show_only_the_public_fields(self) -> None:
        self.write_product("widget-plan", "Widget Plan")
        self.write_product("old-plan", "Old Plan", folder="archive/products")
        result, out = self.dry_run()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("products added: Widget Plan, Old Plan", result.stdout)
        page = (out / "trust" / "products" / "widget-plan" / "index.html").read_text(encoding="utf-8")
        self.assertIn("<title>Widget Plan</title>", page)
        for field in ("Description", "Deliverables", "Client Responsibilities", "Service Limits", "Exclusions"):
            self.assertIn(f"<h2>{field}</h2>", page)
        for hidden in ("9876", "8765", "9000", "OPTION-SECRET", "APPROVER-SECRET", "Price Options", "Price Floor", "Floor Approver", "Fixed Fee", "UNIT-SECRET", "SPEC-LINE", "ONBOARDING-SECRET", "INTERNAL-SECRET", "Standard Price", "Pricing", "Default Discounts", "Term of at least", "37%", "Convenience Exit", "Flexibility"):
            self.assertNotIn(hidden, page)
        self.assertIn("<td>A review of Widget Plan.</td>", page)
        self.assertNotIn("No longer sold", page)
        retired = (out / "trust" / "products" / "old-plan" / "index.html").read_text(encoding="utf-8")
        self.assertIn("No longer sold; governs existing orders.", retired)
        index = (out / "trust" / "index.html").read_text(encoding="utf-8")
        self.assertIn("<h2>Product Terms</h2>", index)
        self.assertIn("<h2>Retired Products</h2>", index)
        self.assertIn('href="https://example.com/trust/products/widget-plan/"', index)
        current = (out / "trust" / "support-policy" / "index.html").read_text(encoding="utf-8")
        self.assertIn("<p>Product Terms</p>", current)
        self.assertIn('href="https://example.com/trust/products/old-plan/"', current)
        release = (out / "trust" / "v1" / "support-policy" / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="https://example.com/trust/products/">Product Terms</a>', release)
        self.assertNotIn("/trust/products/widget-plan/", release, "a release page never lists products, which change")
        self.assertTrue((out / "trust" / "products" / "index.html").is_file())

    def test_no_catalog_means_no_product_pages(self) -> None:
        result, out = self.dry_run()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertFalse((out / "trust" / "products").exists())
        self.assertNotIn("Product Terms", (out / "trust" / "index.html").read_text(encoding="utf-8"))

    def test_a_product_only_change_publishes_no_release(self) -> None:
        fake = FakeWordPress("publisher", PASSWORD)
        self.addCleanup(fake.close)
        fake.pages.append({"id": 1, "slug": "trust", "parent": 0, "title": "Trust", "content": "", "status": "publish", "updates": 0})
        env = {"WORDPRESS_SITE": fake.url, "WORDPRESS_USER": "publisher", "WORDPRESS_APP_PASSWORD": PASSWORD}
        product = self.write_product("widget-plan", "Widget Plan")
        self.write_product("steady-plan", "Steady Plan")
        self.commit("products")
        first = self.run_script("--operator", OPERATOR, env=env)
        self.assertEqual(first.returncode, 0, first.stdout)
        self.assertIsNotNone(fake.page("trust/products/widget-plan"))
        log = self.log.read_text(encoding="utf-8")
        self.assertIn("| Product | URL | Published | Commit |", log)
        steady_row = re.search(r"\| Steady Plan \|[^\n]*", log).group(0)
        first_row = re.search(r"\| Widget Plan \| https://example.com/trust/products/widget-plan/ \| 2026-12-10 \| ([0-9a-f]{12}) \|", log)
        self.assertIsNotNone(first_row, log)
        self.commit("release 1")

        product.write_text(product.read_text(encoding="utf-8").replace("Provide access.", "Provide access and a named contact."), encoding="utf-8")
        self.commit("product change")
        dry, _ = self.dry_run()
        self.assertIn("no new release", dry.stdout)
        self.assertIn("products changed: Widget Plan", dry.stdout)
        self.assertNotIn("/trust/v1/", dry.stdout, "an unchanged release is not rebuilt")
        v1 = json.dumps(fake.page("trust/v1/support-policy"), sort_keys=True)
        second = self.run_script("--operator", OPERATOR, env={**env, "AINATIVE_TODAY": "2026-12-11"})
        self.assertEqual(second.returncode, 0, second.stdout)
        self.assertIsNone(fake.page("trust/v2"))
        self.assertEqual(json.dumps(fake.page("trust/v1/support-policy"), sort_keys=True), v1)
        self.assertIn("a named contact", fake.page("trust/products/widget-plan")["content"])
        log = self.log.read_text(encoding="utf-8")
        self.assertNotIn("| 2 |", log)
        row = re.search(r"\| Widget Plan \| https://example.com/trust/products/widget-plan/ \| 2026-12-11 \| ([0-9a-f]{12}) \|", log)
        self.assertIsNotNone(row, log)
        self.assertNotEqual(row.group(1), first_row.group(1))
        self.assertIn(steady_row, log, "an unchanged product keeps its row")
        self.assertEqual(log.count("| Widget Plan |"), 1, "one current-state row per product")

        self.commit("products 2")
        retired = self.repo / "archive" / "products" / "widget-plan.md"
        retired.parent.mkdir(parents=True, exist_ok=True)
        product.rename(retired)
        self.commit("retire")
        third = self.run_script("--operator", OPERATOR, env={**env, "AINATIVE_TODAY": "2026-12-12"})
        self.assertEqual(third.returncode, 0, third.stdout)
        self.assertIn("products retired: Widget Plan", third.stdout)
        self.assertIn("No longer sold; governs existing orders.", fake.page("trust/products/widget-plan")["content"])
        self.assertIn("Retired Products", fake.page("trust")["content"])
        self.assertIn("| Widget Plan | https://example.com/trust/products/widget-plan/ | 2026-12-12 |", self.log.read_text(encoding="utf-8"))
        self.assertIsNone(fake.page("trust/v2"))

    def test_only_published_content_makes_a_release_or_a_product_change(self) -> None:
        product = self.write_product("widget-plan", "Widget Plan")
        self.commit("product")
        head = subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=self.repo, text=True, capture_output=True, check=True).stdout.strip()
        self.log.write_text(self.log.read_text(encoding="utf-8").replace(
            "# Releases\nNone\n\n# Product Pages\nNone",
            "# Releases\n| Release | Published | Index URL | Commit |\n| --- | --- | --- | --- |\n"
            f"| 1 | 2026-12-10 | https://example.com/trust/v1/ | {head} |\n\n"
            "# Product Pages\n| Product | URL | Published | Commit |\n| --- | --- | --- | --- |\n"
            f"| Widget Plan | https://example.com/trust/products/widget-plan/ | 2026-12-10 | {head} |",
        ), encoding="utf-8")
        self.commit("log")
        dry, _ = self.dry_run()
        self.assertIn("no new release", dry.stdout, "publications.md alone makes no release")
        # A private field and the Guide (edited, so Draft in the registry) change nothing published.
        product.write_text(product.read_text(encoding="utf-8").replace("9876 USD", "5555 USD").replace("INTERNAL-SECRET", "INTERNAL-OTHER"), encoding="utf-8")
        guide = self.repo / "system" / "legal" / "master-subscription-agreement-guide.md"
        guide.write_text(guide.read_text(encoding="utf-8") + "\nA new note.\n", encoding="utf-8")
        self.readme.write_text(self.readme.read_text(encoding="utf-8").replace("| Guide | no | 7 | Approved |", "| Guide | no | 7 | Draft |"), encoding="utf-8")
        dry, _ = self.dry_run()
        self.assertEqual(dry.returncode, 0, dry.stdout)
        self.assertIn("no new release", dry.stdout)
        self.assertIn("products unchanged: 1", dry.stdout)
        self.assertNotIn("products changed", dry.stdout)
        # The organization or a published document's registry row makes release 2, and says why.
        self.org.write_text(self.org.read_text(encoding="utf-8").replace("legal@example.com", "law@example.com"), encoding="utf-8")
        dry, _ = self.dry_run()
        self.assertIn("release 2: new", dry.stdout)
        self.assertIn("because of: system/organization.md", dry.stdout)
        self.fill_organization()
        self.readme.write_text(self.readme.read_text(encoding="utf-8").replace("| Policy | yes | 6 |", "| Policy | no | 6 |"), encoding="utf-8")
        dry, _ = self.dry_run()
        self.assertIn("release 2: new", dry.stdout)
        self.assertIn("system/legal/README.md (published documents)", dry.stdout)

    def test_refuses_a_document_slug_that_is_a_trust_center_address(self) -> None:
        legal = self.repo / "system" / "legal"
        (legal / "support-policy.md").rename(legal / "products.md")
        self.readme.write_text(self.readme.read_text(encoding="utf-8").replace("support-policy.md", "products.md"), encoding="utf-8")
        result, out = self.dry_run()
        self.assert_refused(result, out, "Trust Center addresses and cannot be published: products")

    def test_a_live_run_refuses_an_uncommitted_product(self) -> None:
        fake = FakeWordPress("publisher", PASSWORD)
        self.addCleanup(fake.close)
        fake.pages.append({"id": 1, "slug": "trust", "parent": 0, "title": "Trust", "content": "", "status": "publish", "updates": 0})
        env = {"WORDPRESS_SITE": fake.url, "WORDPRESS_USER": "publisher", "WORDPRESS_APP_PASSWORD": PASSWORD}
        self.write_product("widget-plan", "Widget Plan")
        result = self.run_script("--operator", OPERATOR, env=env)
        self.assertEqual(result.returncode, 1)
        self.assertIn("uncommitted changes", result.stdout)
        self.assertEqual(len(fake.pages), 1)


if __name__ == "__main__":
    unittest.main()
