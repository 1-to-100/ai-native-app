#!/usr/bin/env python3
"""Publish the standard legal documents as a Trust Center release on the organization's WordPress site.

Reads `system/legal/README.md` (the registry), the documents it lists, `system/organization.md`, and
`system/legal/publications.md`. Every document with Publish `yes` becomes part of release N, published once at
`/trust/vN/<slug>/` with an index at `/trust/vN/`; `/trust/<slug>/`, the `/trust/` index, and `/trust/releases/`
are updated to the new release. A release page is never changed after it is created.

`--dry-run --out DIR` builds every page into DIR as HTML with no network access. A live run reads the WordPress
site and credentials only from the environment variables WORDPRESS_SITE, WORDPRESS_USER, and
WORDPRESS_APP_PASSWORD, never prints them, and appends the release to `system/legal/publications.md`.
Standard library only.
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
    header = [cell.strip() for cell in lines[0].strip("|").split("|")]
    if header != columns:
        raise PublishError(f"table columns must be {columns}, got {header}")
    return [dict(zip(columns, [cell.strip() for cell in line.strip("|").split("|")])) for line in lines[2:]]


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


def read_releases(root: Path) -> list[dict[str, str]]:
    path = root / "system" / "legal" / "publications.md"
    if not path.is_file():
        raise PublishError("system/legal/publications.md is missing")
    _, body = split_front_matter(path.read_text(encoding="utf-8"))
    text = sections(body, 1).get("Releases", "None")
    rows = [] if text == "None" else table_rows(text, RELEASE_COLUMNS)
    for index, row in enumerate(rows, start=1):
        if row["Release"] != str(index):
            raise PublishError("system/legal/publications.md releases must be numbered 1, 2, 3, ... in order")
    return rows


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
            cells = [[cell.strip() for cell in row.strip("|").split("|")] for row in block]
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
# Building the release


def fill(text: str, organization: dict[str, str]) -> str:
    return PLACEHOLDER_RE.sub(lambda m: organization.get(m.group(1), m.group(0)), text)


def build_site(root: Path, release: int, published: str, earlier: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    """Every page of the Trust Center after release N, keyed by its path under the site (`trust/v1/<slug>`)."""
    registry = read_registry(root)
    organization = read_organization(root)
    documents = sorted((row for row in registry if row["Publish"] == "yes"), key=lambda row: int(row["Sort Order"]))
    if not documents:
        raise PublishError("no document in system/legal/README.md has Publish yes")
    drafts = [row["Title"] for row in documents if row["Status"] != "Approved"]
    if drafts:
        raise PublishError("these documents are Draft and cannot be published: " + ", ".join(drafts))
    slugs = {row["slug"] for row in documents}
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

    def page(title: str, menu: str, content: str) -> dict[str, str]:
        return {"title": title, "content": f'<nav class="trust-center-menu">{menu}</nav>\n{content}'}

    def menu(prefix: str, index_label: str) -> str:
        items = "".join(f'<li><a href="{base}/{prefix}{row["slug"]}/">{html.escape(fill_title(row))}</a></li>' for row in documents)
        return f'<p><a href="{base}/{prefix}">{html.escape(index_label)}</a></p><ul>{items}</ul>'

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
        f'<p><a href="{base}/releases/">All releases</a></p>',
    )
    history = earlier + [{"Release": str(release), "Published": published, "Index URL": f"{base}/v{release}/"}]
    rows = "".join(
        f'<li><a href="{item["Index URL"]}">Release {item["Release"]}</a>, effective {item["Published"]}</li>'
        for item in reversed(history)
    )
    pages["trust/releases"] = page(f"{name} Trust Center: Releases", menu("", "Trust Center"), f"<ul>{rows}</ul>")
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


def publish_live(wordpress: WordPress, pages: dict[str, dict[str, str]], release: int) -> list[str]:
    """Create release N's pages once and update the current pages. Returns the paths written."""
    root = wordpress.find("trust", 0)
    if root is None:
        raise PublishError("the WordPress site has no top-level 'trust' page; create it first (System Administration)")
    root_id = int(root["id"])
    if wordpress.find(f"v{release}", root_id) is not None:
        raise PublishError(f"release {release} already exists on the site; a published release is never changed")
    written: list[str] = []
    try:
        release_id = wordpress.create(f"v{release}", root_id, pages[f"trust/v{release}"])
        written.append(f"trust/v{release}")
        for path, page in pages.items():
            if path.startswith(f"trust/v{release}/"):
                wordpress.create(path.rsplit("/", 1)[1], release_id, page)
                written.append(path)
        for path, page in pages.items():
            parts = path.split("/")
            if len(parts) == 2 and not re.fullmatch(r"v\d+", parts[1]):
                existing = wordpress.find(parts[1], root_id)
                if existing:
                    wordpress.update(int(existing["id"]), page)
                else:
                    wordpress.create(parts[1], root_id, page)
                written.append(path)
        wordpress.update(root_id, pages["trust"])
        written.append("trust")
    except PublishError as exc:
        done = ", ".join(written) if written else "none"
        raise PublishError(f"{exc}; release {release} is incomplete and not logged; pages written before the failure: {done}") from None
    return written


def append_release(root: Path, release: int, published: str, index_url: str, commit: str, operator: str) -> None:
    path = root / "system" / "legal" / "publications.md"
    text = path.read_text(encoding="utf-8")
    header, body = split_front_matter(text)
    row = f"| {release} | {published} | {index_url} | {commit} |"
    parts = re.split(r"(?m)^(# Releases\n)", body, maxsplit=1)
    head, marker, rest = parts[0], parts[1], parts[2]
    section, sep, after = rest.partition("\n# ")
    if section.strip() == "None":
        section = "| " + " | ".join(RELEASE_COLUMNS) + " |\n| " + " | ".join("---" for _ in RELEASE_COLUMNS) + " |\n" + row + "\n"
    else:
        section = section.rstrip("\n") + "\n" + row + "\n"
    if sep:
        section += "\n"
    header["updated"] = published
    header["updated_by"] = operator
    front = "---\n" + "\n".join(f"{key}: {value}" for key, value in header.items()) + "\n---\n"
    path.write_text(front + head + marker + section + (sep + after if sep else ""), encoding="utf-8")


def git_commit(root: Path) -> str:
    dirty = subprocess.run(
        ["git", "status", "--porcelain", "--", "system/legal", "system/organization.md"],
        cwd=root, capture_output=True, text=True, check=False,
    )
    if dirty.returncode != 0:
        raise PublishError("git could not report the state of system/legal/")
    if dirty.stdout.strip():
        raise PublishError("system/legal/ or system/organization.md has uncommitted changes; commit them before publishing")
    head = subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=root, capture_output=True, text=True, check=False)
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


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent), help=argparse.SUPPRESS)
    parser.add_argument("--dry-run", action="store_true", help="build every page locally; no network, no repository write")
    parser.add_argument("--out", help="folder for the dry-run pages")
    parser.add_argument("--operator", help="the operator's email, written as updated_by in publications.md (live run)")
    args = parser.parse_args(argv)
    root = Path(args.root)
    try:
        earlier = read_releases(root)
        release = len(earlier) + 1
        published = today().isoformat()
        pages = build_site(root, release, published, earlier)
        domain = read_organization(root)["Public Domain"]
        if args.dry_run:
            if not args.out:
                raise PublishError("--dry-run needs --out <folder>")
            write_dry_run(Path(args.out), pages)
            print(f"dry run: release {release}, effective {published}, {len(pages)} page(s) written to {args.out}")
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
        written = publish_live(WordPress(site, user, password), pages, release)
        append_release(root, release, published, f"https://{domain}/trust/v{release}/", commit, args.operator)
        print(f"published release {release}, effective {published}, commit {commit}: {len(written)} page(s)")
        for path in written:
            print(f"  https://{domain}/{path}/")
        return 0
    except PublishError as exc:
        print(f"ERROR {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
