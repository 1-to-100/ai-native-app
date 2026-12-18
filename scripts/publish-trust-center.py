#!/usr/bin/env python3
"""Publish the standard legal documents and the product terms pages to the Trust Center on the organization's WordPress site.

Reads `system/legal/README.md` (the registry), the documents it lists, `system/organization.md`,
`system/legal/publications.md`, and the product catalog (`system/products/` and `archive/products/`).

When a published legal document, its registry row (other than Status), or `system/organization.md` changed since
the last release's commit (or there is no release yet), every document with Publish `yes` becomes release N, published once at
`/trust/vN/<slug>/` with an index at `/trust/vN/`. A release page is never changed after it is created.
`/trust/<slug>/`, the `/trust/` index, and `/trust/releases/` always show the current release.

Every product is published at `/trust/products/<slug>/` with its Name, Description, Deliverables, Client
Responsibilities, Service Limits, and Exclusions, and nothing else; a retired product stays published and is marked
as no longer sold. Product pages are not versioned and belong to no release, so a run that changes only products
makes no new release.

`--dry-run --out DIR` builds every page into DIR as HTML with no network access. A live run reads the WordPress
site and credentials only from the environment variables WORDPRESS_SITE, WORDPRESS_USER, and
WORDPRESS_APP_PASSWORD, never prints them, and records the release and the product pages in
`system/legal/publications.md`. Standard library only.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import html
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import split_table_row  # noqa: E402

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
REGISTRY_COLUMNS = ["Document", "Title", "Role", "Publish", "Sort Order", "Status"]
RELEASE_COLUMNS = ["Release", "Published", "Index URL", "Commit"]
PRODUCT_PAGE_COLUMNS = ["Product", "URL", "Published", "Commit"]
PRODUCT_PUBLIC_FIELDS = ["Description", "Deliverables", "Client Responsibilities", "Service Limits", "Exclusions"]
RETIRED_NOTICE = "No longer sold; governs existing orders."
FRONT_MATTER_RE = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.S)
PLACEHOLDER_RE = re.compile(r"\[([^\[\]\n]+)\](?!\()")
RELATIVE_MD_LINK_RE = re.compile(r"\]\((?!https?://|mailto:|#)([a-z0-9-]+)\.md(#[^)]*)?\)")
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
TODAY_ENV = "AINATIVE_TODAY"


class PublishError(Exception):
    """A reason the release cannot be published. Nothing has been written when it is raised before publishing."""


# ---------------------------------------------------------------------------
# Repository reading


def split_front_matter(text: str) -> tuple[dict[str, str], str]:
    match = FRONT_MATTER_RE.match(text)
    if not match:
        return {}, text
    header: dict[str, str] = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        header[key.strip()] = value.strip()
    return header, match.group(2)


def table_rows(text: str, columns: list[str]) -> list[dict[str, str]]:
    lines = [line.strip() for line in text.splitlines() if line.strip().startswith("|")]
    if not lines:
        return []
    header = split_table_row(lines[0])
    if header != columns:
        raise PublishError(f"table columns must be {columns}, got {header}")
    return [dict(zip(columns, split_table_row(line))) for line in lines[2:]]


def sections(body: str, level: int) -> dict[str, str]:
    prefix = "#" * level + " "
    out: dict[str, list[str]] = {}
    current = None
    for line in body.splitlines():
        if line.startswith(prefix):
            current = line[len(prefix):].strip()
            out[current] = []
        elif current is not None:
            out[current].append(line)
    return {key: "\n".join(lines).strip() for key, lines in out.items()}


def read_registry(root: Path) -> list[dict[str, str]]:
    readme = root / "system" / "legal" / "README.md"
    if not readme.is_file():
        raise PublishError("system/legal/README.md is missing")
    rows = table_rows(readme.read_text(encoding="utf-8"), REGISTRY_COLUMNS)
    for row in rows:
        link = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", row["Document"])
        if not link:
            raise PublishError(f"registry Document {row['Document']!r} is not a link")
        row["file"] = link.group(2)
        row["slug"] = link.group(2)[:-3]
    return rows


def read_organization(root: Path) -> dict[str, str]:
    path = root / "system" / "organization.md"
    if not path.is_file():
        raise PublishError("system/organization.md is missing")
    _, body = split_front_matter(path.read_text(encoding="utf-8"))
    fields = sections(sections(body, 1).get("Operating Entity", ""), 2)
    return {name: fields.get(name, "None") for name in ORGANIZATION_FIELDS}


def read_log(root: Path) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """The `# Releases` and `# Product Pages` rows of system/legal/publications.md."""
    path = root / "system" / "legal" / "publications.md"
    if not path.is_file():
        raise PublishError("system/legal/publications.md is missing")
    _, body = split_front_matter(path.read_text(encoding="utf-8"))
    parts = sections(body, 1)
    text = parts.get("Releases", "None")
    releases = [] if text == "None" else table_rows(text, RELEASE_COLUMNS)
    for index, row in enumerate(releases, start=1):
        if row["Release"] != str(index):
            raise PublishError("system/legal/publications.md releases must be numbered 1, 2, 3, ... in order")
    text = parts.get("Product Pages", "None")
    products = [] if text == "None" else table_rows(text, PRODUCT_PAGE_COLUMNS)
    return releases, products


def read_releases(root: Path) -> list[dict[str, str]]:
    return read_log(root)[0]


def parse_product(text: str, slug: str, retired: bool, where: str) -> dict[str, str]:
    """A product's Name, slug, retirement, and public fields only (an allow-list: no other field is ever read)."""
    _, body = split_front_matter(text)
    heads = sections(body, 1)
    if len(heads) != 1:
        raise PublishError(f"{where} must hold exactly one # heading (the product Name)")
    name, content = next(iter(heads.items()))
    fields = sections(content, 2)
    product = {"name": name, "slug": slug, "retired": retired}
    for field in PRODUCT_PUBLIC_FIELDS:
        product[field] = fields.get(field, "None")
    return product


def read_products(root: Path) -> list[dict[str, str]]:
    """Every catalog product, current then retired, with its public fields only."""
    found: list[dict[str, str]] = []
    for folder, retired in ((root / "system" / "products", False), (root / "archive" / "products", True)):
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob("*.md")):
            if path.name in {"README.md", "AGENTS.md"}:
                continue
            found.append(parse_product(path.read_text(encoding="utf-8"), path.stem, retired, str(path.relative_to(root))))
    return found


def git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=False)


def file_at(root: Path, commit: str, path: str) -> str | None:
    """The text of a repository file at a commit, or None when the commit does not hold it."""
    if git(root, "cat-file", "-e", commit).returncode != 0:
        raise PublishError(f"git could not find commit {commit}; is it in this repository's history?")
    result = git(root, "show", f"{commit}:{path}")
    return result.stdout if result.returncode == 0 else None


def changed_since(root: Path, commit: str, paths: list[str]) -> list[str]:
    """The paths that differ between the commit and the working tree."""
    result = git(root, "diff", "--name-only", commit, "--", *paths)
    if result.returncode != 0:
        raise PublishError(f"git could not compare with commit {commit}; is it in this repository's history?")
    return [line for line in result.stdout.splitlines() if line.strip()]


def published_rows(rows: list[dict[str, str]]) -> list[tuple[str, ...]]:
    """The registry rows that shape a release: documents with Publish yes, without Status (a status is never published)."""
    return [tuple(row[column] for column in REGISTRY_COLUMNS if column != "Status") for row in rows if row["Publish"] == "yes"]


def release_reasons(root: Path, releases: list[dict[str, str]]) -> list[str]:
    """Why a new release is needed: no release yet, or the published documents, their registry rows, or the
    organization changed since the last release's commit. Empty when no release is needed. The Guide (Publish no),
    any registry Status, publications.md, and the product files never make a release."""
    if not releases:
        return ["no release yet"]
    commit = releases[-1]["Commit"]
    registry = read_registry(root)
    paths = ["system/organization.md"] + [f"system/legal/{row['file']}" for row in registry if row["Publish"] == "yes"]
    reasons = changed_since(root, commit, paths)
    before = file_at(root, commit, "system/legal/README.md")
    if before is None or published_rows(table_rows(before, REGISTRY_COLUMNS)) != published_rows(registry):
        reasons.append("system/legal/README.md (published documents)")
    return reasons


def row_slug(row: dict[str, str]) -> str:
    """The product slug a `# Product Pages` row's URL names: rows are matched by slug, so a renamed product keeps its row."""
    match = re.search(r"/trust/products/([a-z0-9-]+)/$", row["URL"])
    return match.group(1) if match else ""


def product_changes(root: Path, products: list[dict[str, str]], logged: list[dict[str, str]]) -> dict[str, str]:
    """For each product Name: Added (never published), Retired or Changed (its published content differs from the
    row's Commit), or Unchanged. Only the published content counts, so a change to a private field such as the price
    leaves the product Unchanged. The dry run and the live run compute this the same way, from git alone."""
    rows = {row_slug(row): row for row in logged}
    out: dict[str, str] = {}
    for product in products:
        row = rows.get(product["slug"])
        if row is None:
            out[product["name"]] = "Added"
            continue
        before = None
        for folder, retired in (("system/products", False), ("archive/products", True)):
            text = file_at(root, row["Commit"], f"{folder}/{product['slug']}.md")
            if text is not None:
                before = parse_product(text, product["slug"], retired, f"{folder}/{product['slug']}.md at {row['Commit']}")
                break
        if before == product:
            out[product["name"]] = "Unchanged"
        elif product["retired"] and before is not None and not before["retired"]:
            out[product["name"]] = "Retired"
        else:
            out[product["name"]] = "Changed"
    return out


def today() -> dt.date:
    value = os.environ.get(TODAY_ENV, "")
    return dt.date.fromisoformat(value) if value else dt.date.today()


# ---------------------------------------------------------------------------
# Markdown to HTML (the subset the legal documents use)


def inline(text: str) -> str:
    out = html.escape(text, quote=False)
    out = re.sub(r"`([^`]+)`", lambda m: f"<code>{m.group(1)}</code>", out)
    out = re.sub(
        r"\[([^\]]+)\]\(([^)\s]+)\)",
        lambda m: f'<a href="{html.escape(html.unescape(m.group(2)), quote=True)}">{m.group(1)}</a>',
        out,
    )
    out = re.sub(r"(?<![\w*])\*\*(?=\S)(.+?)(?<=\S)\*\*(?![\w*])", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])", r"<em>\1</em>", out)
    out = re.sub(r"(?<![\"=>/\w])(https?://[^\s<]+[^\s<.,;:)])", r'<a href="\1">\1</a>', out)
    return out


def markdown_to_html(text: str) -> str:
    lines = text.splitlines()
    out: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if not stripped:
            index += 1
            continue
        heading = re.match(r"^(#{1,6}) (.*)$", stripped)
        if heading:
            level = len(heading.group(1))
            out.append(f"<h{level}>{inline(heading.group(2).strip())}</h{level}>")
            index += 1
            continue
        if re.fullmatch(r"-{3,}|\*{3,}", stripped):
            out.append("<hr>")
            index += 1
            continue
        if stripped.startswith("|"):
            block = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                block.append(lines[index].strip())
                index += 1
            cells = [split_table_row(row) for row in block]
            head, body = cells[0], [row for row in cells[1:] if not all(re.fullmatch(r":?-+:?", c) for c in row)]
            out.append("<table>")
            out.append("<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead>")
            out.append("<tbody>" + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in body) + "</tbody>")
            out.append("</table>")
            continue
        listing = re.match(r"^(\d+\.|[-*]) ", stripped)
        if listing:
            ordered = listing.group(1)[0].isdigit()
            items: list[str] = []
            while index < len(lines):
                item = re.match(r"^(\d+\.|[-*]) (.*)$", lines[index].strip())
                if item and item.group(1)[0].isdigit() == ordered:
                    items.append(item.group(2).rstrip())
                    index += 1
                elif lines[index].strip() and not re.match(r"^(#{1,6} |\||(\d+\.|[-*]) )", lines[index].strip()) and items and lines[index].startswith(" "):
                    items[-1] += " " + lines[index].strip()
                    index += 1
                elif not lines[index].strip() and index + 1 < len(lines) and re.match(r"^(\d+\.|[-*]) ", lines[index + 1].strip()) and re.match(r"^(\d+\.|[-*]) ", lines[index + 1].strip()).group(1)[0].isdigit() == ordered:
                    index += 1
                else:
                    break
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(item)}</li>" for item in items) + f"</{tag}>")
            continue
        paragraph = []
        while index < len(lines) and lines[index].strip() and not re.match(r"^(#{1,6} |\||(\d+\.|[-*]) |-{3,}$)", lines[index].strip()):
            paragraph.append(lines[index].strip())
            index += 1
        out.append("<p>" + inline(" ".join(paragraph)) + "</p>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Building the pages


def fill(text: str, organization: dict[str, str]) -> str:
    return PLACEHOLDER_RE.sub(lambda m: organization.get(m.group(1), m.group(0)), text)


def build_site(
    root: Path,
    release: int,
    published: str,
    history: list[dict[str, str]],
    products: list[dict[str, str]] | None = None,
    product_dates: dict[str, str] | None = None,
) -> dict[str, dict[str, str]]:
    """Every page of the Trust Center, keyed by its path under the site (`trust/v1/<slug>`).

    `release` and `published` name the current release; `history` lists every release, the current one included.
    The release pages (`trust/v<release>` and below) are built too; the caller publishes them only for a new release.
    `product_dates` maps a product slug to the date its page shows as last updated."""
    products = products or []
    product_dates = product_dates or {}
    registry = read_registry(root)
    organization = read_organization(root)
    documents = sorted((row for row in registry if row["Publish"] == "yes"), key=lambda row: int(row["Sort Order"]))
    if not documents:
        raise PublishError("no document in system/legal/README.md has Publish yes")
    drafts = [row["Title"] for row in documents if row["Status"] != "Approved"]
    if drafts:
        raise PublishError("these documents are Draft and cannot be published: " + ", ".join(drafts))
    slugs = {row["slug"] for row in documents}
    reserved = sorted(slug for slug in slugs if slug in {"products", "releases"} or re.fullmatch(r"v\d+", slug))
    if reserved:
        raise PublishError("these document slugs are Trust Center addresses and cannot be published: " + ", ".join(reserved))
    texts: dict[str, str] = {}
    needed: set[str] = set()
    for row in documents:
        _, body = split_front_matter((root / "system" / "legal" / row["file"]).read_text(encoding="utf-8"))
        unknown = sorted({token for token in PLACEHOLDER_RE.findall(body) if token not in ORGANIZATION_FIELDS})
        if unknown:
            raise PublishError(f"{row['file']} uses unknown placeholders: {', '.join(unknown)}")
        for target, _ in RELATIVE_MD_LINK_RE.findall(body):
            if target not in slugs:
                raise PublishError(f"{row['file']} links to {target}.md, which is not a published document")
        needed.update(PLACEHOLDER_RE.findall(body))
        needed.add("Operating Entity Name")
        texts[row["slug"]] = body
    needed.add("Public Domain")
    missing = sorted(name for name in needed if organization.get(name, "None") == "None")
    if missing:
        raise PublishError("system/organization.md has no value for: " + ", ".join(missing))
    domain = organization["Public Domain"]
    base = f"https://{domain}/trust"
    current_products = [product for product in products if not product["retired"]]
    retired_products = [product for product in products if product["retired"]]

    def page(title: str, menu: str, content: str) -> dict[str, str]:
        return {"title": title, "content": f'<nav class="trust-center-menu">{menu}</nav>\n{content}'}

    def product_list(items: list[dict[str, str]]) -> str:
        return "".join(f'<li><a href="{base}/products/{item["slug"]}/">{html.escape(item["name"])}</a></li>' for item in items)

    def product_sections(tag: str) -> str:
        out = ""
        if current_products:
            out += f"<{tag}>Product Terms</{tag}><ul>{product_list(current_products)}</ul>"
        if retired_products:
            out += f"<{tag}>Retired Products</{tag}><ul>{product_list(retired_products)}</ul>"
        return out

    def menu(prefix: str, index_label: str) -> str:
        items = "".join(f'<li><a href="{base}/{prefix}{row["slug"]}/">{html.escape(fill_title(row))}</a></li>' for row in documents)
        legal = f'<p><a href="{base}/{prefix}">{html.escape(index_label)}</a></p><ul>{items}</ul>'
        if prefix:
            # A release page never changes, so it links to the product index rather than listing products that change.
            return legal + (f'<p><a href="{base}/products/">Product Terms</a></p>' if products else "")
        return legal + product_sections("p")

    def fill_title(row: dict[str, str]) -> str:
        first = next((line for line in texts[row["slug"]].splitlines() if line.strip()), f"# {row['Title']}")
        return fill(first.lstrip("# ").strip(), organization)

    pages: dict[str, dict[str, str]] = {}
    release_prefix = f"v{release}/"
    footer = f"<p><em>Release {release}. Effective {published}.</em></p>"
    for row in documents:
        body = texts[row["slug"]]
        lines = body.splitlines()
        first = next(i for i, line in enumerate(lines) if line.strip())
        rest = "\n".join(lines[first + 1:])
        rest = RELATIVE_MD_LINK_RE.sub(lambda m: f"](https://[Public Domain]/trust/{m.group(1)}/{m.group(2) or ''})", rest)
        rendered = markdown_to_html(fill(rest, organization)) + "\n" + footer
        title = fill_title(row)
        pages[f"trust/{release_prefix}{row['slug']}"] = page(title, menu(release_prefix, f"Release {release}"), rendered)
        pages[f"trust/{row['slug']}"] = page(title, menu("", "Trust Center"), rendered)
    listing = "".join(
        f'<li><a href="{base}/{{prefix}}{row["slug"]}/">{html.escape(fill_title(row))}</a> (release {release}, effective {published})</li>'
        for row in documents
    )
    name = organization["Operating Entity Name"]
    pages[f"trust/v{release}"] = page(
        f"{name} Trust Center: Release {release}",
        menu(release_prefix, f"Release {release}"),
        f"<p>The documents of release {release}, effective {published}.</p><ul>{listing.replace('{prefix}', release_prefix)}</ul>",
    )
    pages["trust"] = page(
        f"{name} Trust Center",
        menu("", "Trust Center"),
        f"<p>The current version of every legal, policy, and product terms document.</p><ul>{listing.replace('{prefix}', '')}</ul>"
        + product_sections("h2")
        + f'<p><a href="{base}/releases/">All releases</a></p>',
    )
    rows = "".join(
        f'<li><a href="{item["Index URL"]}">Release {item["Release"]}</a>, effective {item["Published"]}</li>'
        for item in reversed(history)
    )
    pages["trust/releases"] = page(f"{name} Trust Center: Releases", menu("", "Trust Center"), f"<ul>{rows}</ul>")
    if products:
        pages["trust/products"] = page(
            f"{name} Trust Center: Product Terms",
            menu("", "Trust Center"),
            "<p>The terms of every product, which may be updated at any time and are not part of a numbered release.</p>"
            + product_sections("h2"),
        )
    by_slug = {product["slug"]: product for product in products}

    def link_item(match: re.Match[str]) -> str:
        item = by_slug.get(match.group(1))
        return f"[{item['name']}]({base}/products/{item['slug']}/)" if item else match.group(0)

    for product in products:
        parts: list[str] = []
        if product["retired"]:
            parts.append(f"<p><strong>{html.escape(RETIRED_NOTICE)}</strong></p>")
        for field in PRODUCT_PUBLIC_FIELDS:
            value = fill(product[field], organization)
            if field == "Deliverables":
                value = re.sub(r"`([a-z0-9-]+)`", link_item, value)
            parts.append(f"<h2>{field}</h2>\n{markdown_to_html(value)}")
        updated = product_dates.get(product["slug"], published)
        parts.append(f"<p><em>Updated {updated}. Product terms are not part of a numbered release and may be updated at any time.</em></p>")
        pages[f"trust/products/{product['slug']}"] = page(product["name"], menu("", "Trust Center"), "\n".join(parts))
    return pages


# ---------------------------------------------------------------------------
# WordPress


class WordPress:
    """A minimal client for the WordPress REST API pages endpoint, authenticated with an Application Password."""

    def __init__(self, site: str, user: str, password: str) -> None:
        self.site = site.rstrip("/")
        token = base64.b64encode(f"{user}:{password}".encode()).decode()
        self._auth = f"Basic {token}"

    def call(self, method: str, path: str, params: dict[str, str] | None = None, data: dict | None = None):
        url = f"{self.site}/wp-json/wp/v2/{path}"
        if params:
            url += "?" + urllib.parse.urlencode(params)
        body = json.dumps(data).encode() if data is not None else None
        request = urllib.request.Request(url, data=body, method=method)
        request.add_header("Authorization", self._auth)
        request.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.loads(response.read().decode() or "null")
        except urllib.error.HTTPError as exc:
            raise PublishError(f"WordPress answered {exc.code} for {method} {path}") from None
        except urllib.error.URLError as exc:
            raise PublishError(f"WordPress could not be reached: {exc.reason}") from None
        except (OSError, ValueError) as exc:
            raise PublishError(f"WordPress call {method} {path} failed: {type(exc).__name__}") from None

    def find(self, slug: str, parent: int) -> dict | None:
        found = self.call("GET", "pages", {"slug": slug, "parent": str(parent), "status": "publish,draft,private", "context": "edit"})
        return found[0] if found else None

    def create(self, slug: str, parent: int, page: dict[str, str]) -> int:
        made = self.call("POST", "pages", data={"slug": slug, "parent": parent, "status": "publish", **page})
        return int(made["id"])

    def update(self, page_id: int, page: dict[str, str]) -> None:
        self.call("POST", f"pages/{page_id}", data=page)

    def upsert(self, slug: str, parent: int, page: dict[str, str]) -> int:
        existing = self.find(slug, parent)
        if existing:
            self.update(int(existing["id"]), page)
            return int(existing["id"])
        return self.create(slug, parent, page)


def publish_live(wordpress: WordPress, pages: dict[str, dict[str, str]], release: int, new_release: bool) -> list[str]:
    """Create a new release's pages once, then update the current pages and the product pages. Returns the paths written."""
    root = wordpress.find("trust", 0)
    if root is None:
        raise PublishError("the WordPress site has no top-level 'trust' page; create it first (System Administration)")
    root_id = int(root["id"])
    if new_release and wordpress.find(f"v{release}", root_id) is not None:
        raise PublishError(f"release {release} already exists on the site; a published release is never changed")
    written: list[str] = []
    try:
        if new_release:
            release_id = wordpress.create(f"v{release}", root_id, pages[f"trust/v{release}"])
            written.append(f"trust/v{release}")
            for path, page in pages.items():
                if path.startswith(f"trust/v{release}/"):
                    wordpress.create(path.rsplit("/", 1)[1], release_id, page)
                    written.append(path)
        products_id = None
        for path, page in pages.items():
            parts = path.split("/")
            if len(parts) == 2 and not re.fullmatch(r"v\d+", parts[1]):
                page_id = wordpress.upsert(parts[1], root_id, page)
                if parts[1] == "products":
                    products_id = page_id
                written.append(path)
        for path, page in pages.items():
            if path.startswith("trust/products/") and products_id is not None:
                wordpress.upsert(path.rsplit("/", 1)[1], products_id, page)
                written.append(path)
        wordpress.update(root_id, pages["trust"])
        written.append("trust")
    except PublishError as exc:
        done = ", ".join(written) if written else "none"
        what = f"release {release} is incomplete and not logged" if new_release else "the run is incomplete and not logged"
        raise PublishError(f"{exc}; {what}; pages written before the failure: {done}") from None
    return written


# ---------------------------------------------------------------------------
# The log


def render_table(columns: list[str], rows: list[dict[str, str]]) -> str:
    if not rows:
        return "None"
    lines = ["| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"]
    lines += ["| " + " | ".join(row[column] for column in columns) + " |" for row in rows]
    return "\n".join(lines)


def write_log(root: Path, releases: list[dict[str, str]], product_rows: list[dict[str, str]], published: str, operator: str) -> None:
    """Rewrite system/legal/publications.md with the given rows; earlier release rows are passed through unchanged."""
    path = root / "system" / "legal" / "publications.md"
    header, body = split_front_matter(path.read_text(encoding="utf-8"))
    head = body[: body.index("# Releases")] if "# Releases" in body else "\n"
    header["updated"] = published
    header["updated_by"] = operator
    front = "---\n" + "\n".join(f"{key}: {value}" for key, value in header.items()) + "\n---\n"
    text = f"{head}# Releases\n{render_table(RELEASE_COLUMNS, releases)}\n\n# Product Pages\n{render_table(PRODUCT_PAGE_COLUMNS, product_rows)}\n"
    path.write_text(front + text, encoding="utf-8")


def git_commit(root: Path) -> str:
    dirty = git(root, "status", "--porcelain", "--", "system/legal", "system/organization.md", "system/products", "archive/products")
    if dirty.returncode != 0:
        raise PublishError("git could not report the state of system/legal/")
    if dirty.stdout.strip():
        raise PublishError(
            "system/legal/, system/organization.md, or the product catalog has uncommitted changes; commit them before publishing"
        )
    head = git(root, "rev-parse", "--short=12", "HEAD")
    if head.returncode != 0:
        raise PublishError("git could not name the current commit")
    return head.stdout.strip()


def write_dry_run(out: Path, pages: dict[str, dict[str, str]]) -> None:
    for path, page in pages.items():
        target = out / path / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            f"<!DOCTYPE html>\n<html><head><meta charset=\"utf-8\"><title>{html.escape(page['title'])}</title></head>\n"
            f"<body><h1>{html.escape(page['title'])}</h1>\n{page['content']}\n</body></html>\n",
            encoding="utf-8",
        )


def plan_run(root: Path) -> dict:
    """Decide what a run publishes: whether there is a new release, every page, and each product's change."""
    releases, logged = read_log(root)
    published_today = today().isoformat()
    domain = read_organization(root)["Public Domain"]
    reasons = release_reasons(root, releases)
    new_release = bool(reasons)
    if new_release:
        release = len(releases) + 1
        published = published_today
        history = releases + [{"Release": str(release), "Published": published, "Index URL": f"https://{domain}/trust/v{release}/", "Commit": ""}]
    else:
        release = len(releases)
        published = releases[-1]["Published"]
        history = releases
    products = read_products(root)
    changes = product_changes(root, products, logged)
    by_slug = {row_slug(row): row for row in logged}
    dates = {
        product["slug"]: by_slug[product["slug"]]["Published"] if changes[product["name"]] == "Unchanged" else published_today
        for product in products
    }
    pages = build_site(root, release, published, history, products, dates)
    if not new_release:
        pages = {path: page for path, page in pages.items() if not path.startswith(f"trust/v{release}")}
    return {
        "releases": releases, "logged": logged, "new_release": new_release, "release": release, "published": published,
        "today": published_today, "products": products, "changes": changes, "pages": pages, "domain": domain,
        "reasons": reasons,
    }


def product_rows_after(plan: dict, commit: str) -> list[dict[str, str]]:
    """The `# Product Pages` rows after a live run: a row per published product, refreshed only when its page changed."""
    rows = [dict(row) for row in plan["logged"]]
    index = {row_slug(row): row for row in rows}
    for product in plan["products"]:
        change = plan["changes"][product["name"]]
        if change == "Unchanged":
            continue
        values = {
            "Product": product["name"],
            "URL": f"https://{plan['domain']}/trust/products/{product['slug']}/",
            "Published": plan["today"],
            "Commit": commit,
        }
        if product["slug"] in index:
            index[product["slug"]].update(values)
        else:
            rows.append(values)
    return rows


def describe(plan: dict) -> list[str]:
    if plan["new_release"]:
        lines = [f"release {plan['release']}: new, effective {plan['published']}; because of: " + ", ".join(plan["reasons"])]
    else:
        lines = [f"release {plan['release']}: unchanged (effective {plan['published']}); no new release"]
    for change in ("Added", "Changed", "Retired"):
        names = [name for name, value in plan["changes"].items() if value == change]
        if names:
            lines.append(f"products {change.lower()}: " + ", ".join(names))
    unchanged = sum(1 for value in plan["changes"].values() if value == "Unchanged")
    if unchanged:
        lines.append(f"products unchanged: {unchanged}")
    return lines


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent), help=argparse.SUPPRESS)
    parser.add_argument("--dry-run", action="store_true", help="build every page locally; no network, no repository write")
    parser.add_argument("--out", help="folder for the dry-run pages")
    parser.add_argument("--operator", help="the operator's email, written as updated_by in publications.md (live run)")
    args = parser.parse_args(argv)
    root = Path(args.root)
    try:
        plan = plan_run(root)
        pages, domain, release = plan["pages"], plan["domain"], plan["release"]
        if args.dry_run:
            if not args.out:
                raise PublishError("--dry-run needs --out <folder>")
            write_dry_run(Path(args.out), pages)
            print(f"dry run: {len(pages)} page(s) written to {args.out}")
            for line in describe(plan):
                print(f"  {line}")
            for path in sorted(pages):
                print(f"  https://{domain}/{path}/  {pages[path]['title']}")
            return 0
        if not args.operator or "@" not in args.operator:
            raise PublishError("a live run needs --operator <email>")
        site = os.environ.get("WORDPRESS_SITE", "")
        user = os.environ.get("WORDPRESS_USER", "")
        password = os.environ.get("WORDPRESS_APP_PASSWORD", "")
        if not (site and user and password):
            raise PublishError("set WORDPRESS_SITE, WORDPRESS_USER, and WORDPRESS_APP_PASSWORD in the environment")
        parsed = urllib.parse.urlparse(site)
        host = parsed.hostname or ""
        local = host in LOCAL_HOSTS
        if parsed.scheme != "https" and not (local and parsed.scheme == "http"):
            raise PublishError("WORDPRESS_SITE must be an https:// address")
        if host.removeprefix("www.") != domain.removeprefix("www.") and not local:
            raise PublishError(f"WORDPRESS_SITE host {host!r} does not match the Public Domain {domain!r}")
        commit = git_commit(root)
        written = publish_live(WordPress(site, user, password), pages, release, plan["new_release"])
        releases = plan["releases"]
        if plan["new_release"]:
            releases = releases + [{
                "Release": str(release), "Published": plan["published"],
                "Index URL": f"https://{domain}/trust/v{release}/", "Commit": commit,
            }]
        product_rows = product_rows_after(plan, commit)
        if plan["new_release"] or product_rows != plan["logged"]:
            write_log(root, releases, product_rows, plan["today"], args.operator)
        print(f"published from commit {commit}: {len(written)} page(s)")
        for line in describe(plan):
            print(f"  {line}")
        for path in written:
            print(f"  https://{domain}/{path}/")
        return 0
    except PublishError as exc:
        print(f"ERROR {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
