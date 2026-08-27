#!/usr/bin/env python3
"""Crawl the Amazon Connect Developer Guide's first-party nav and Markdown.

Discovery intentionally follows the contracts exposed by AWS's HTML pages:

* The start page's ``meta[name=tocs]`` identifies the left-navigation JSON.
* Every document page's ``link[rel=alternate][type=text/markdown]`` (or its
  visible ``.md`` link) identifies the authoritative Markdown representation.

No HTML-to-Markdown conversion is performed.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import csv
import hashlib
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
from datetime import datetime, timezone
from typing import Any, Iterable
from urllib.parse import urljoin, urlsplit, urlunsplit


START_URL = (
    "https://docs.aws.amazon.com/connect/latest/devguide/what-is-connect-dev.html"
)
EXPECTED_PATH_PREFIX = "/connect/latest/devguide/"
EXPECTED_UNIQUE_PAGE_COUNT = 137
USER_AGENT = "ccc-skill-amazon-connect-doc-crawler/1.0"
WRITE_OUT_SEPARATOR = "\x1f"
PRINT_LOCK = threading.Lock()


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def normalized_url(url: str) -> str:
    parts = urlsplit(url)
    return urlunsplit(
        (
            parts.scheme.lower(),
            parts.netloc.lower(),
            parts.path,
            parts.query,
            "",
        )
    )


def safe_slug(url: str) -> str:
    stem = Path(urlsplit(url).path).stem or "index"
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", stem).strip("-.")
    return slug or "page"


class AwsHtmlMetadataParser(HTMLParser):
    """Extract only source-of-truth navigation and Markdown metadata."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.toc_hrefs: list[str] = []
        self.canonical_hrefs: list[str] = []
        self.markdown_alternates: list[str] = []
        self.markdown_anchors: list[str] = []
        self.title_fragments: list[str] = []
        self.in_title = False

    @staticmethod
    def _attrs(attrs: list[tuple[str, str | None]]) -> dict[str, str]:
        return {key.lower(): value or "" for key, value in attrs}

    def handle_starttag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        attrs_map = self._attrs(attrs)
        tag = tag.lower()
        if tag == "title":
            self.in_title = True
            return
        if tag == "meta" and attrs_map.get("name", "").lower() == "tocs":
            value = attrs_map.get("content", "").strip()
            if value:
                self.toc_hrefs.extend(value.split())
            return
        if tag == "link":
            rel = set(attrs_map.get("rel", "").lower().split())
            href = attrs_map.get("href", "").strip()
            media_type = attrs_map.get("type", "").lower().split(";", 1)[0]
            if "canonical" in rel and href:
                self.canonical_hrefs.append(href)
            if "alternate" in rel and media_type == "text/markdown" and href:
                self.markdown_alternates.append(href)
            return
        if tag == "a":
            href = attrs_map.get("href", "").strip()
            if urlsplit(href).path.lower().endswith(".md"):
                self.markdown_anchors.append(href)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_fragments.append(data)

    @property
    def title(self) -> str | None:
        title = " ".join("".join(self.title_fragments).split())
        return title or None


def parse_html_metadata(data: bytes) -> dict[str, Any]:
    parser = AwsHtmlMetadataParser()
    parser.feed(data.decode("utf-8", errors="replace"))
    return {
        "toc_hrefs": parser.toc_hrefs,
        "canonical_hrefs": parser.canonical_hrefs,
        "markdown_alternates": parser.markdown_alternates,
        "markdown_anchors": parser.markdown_anchors,
        "html_title": parser.title,
    }


def curl_download(url: str, destination: Path, *, attempts: int = 5) -> dict[str, Any]:
    """Download URL through curl and return transport metadata."""

    destination.parent.mkdir(parents=True, exist_ok=True)
    part = destination.with_name(destination.name + ".part")
    if part.exists():
        part.unlink()
    write_out = WRITE_OUT_SEPARATOR.join(
        ["%{http_code}", "%{url_effective}", "%{content_type}", "%{num_redirects}"]
    )
    command = [
        "curl",
        "--silent",
        "--show-error",
        "--location",
        "--compressed",
        "--fail-with-body",
        "--retry",
        str(max(0, attempts - 1)),
        "--retry-delay",
        "1",
        "--retry-all-errors",
        "--connect-timeout",
        "20",
        "--max-time",
        "120",
        "--user-agent",
        USER_AGENT,
        "--output",
        str(part),
        "--write-out",
        write_out,
        url,
    ]
    started_at = utc_now()
    process = subprocess.run(command, capture_output=True, text=True, check=False)
    completed_at = utc_now()
    fields = process.stdout.split(WRITE_OUT_SEPARATOR)
    http_status: int | None = None
    final_url: str | None = None
    content_type: str | None = None
    num_redirects: int | None = None
    if len(fields) == 4:
        try:
            http_status = int(fields[0])
        except ValueError:
            pass
        final_url = fields[1] or None
        content_type = fields[2] or None
        try:
            num_redirects = int(fields[3])
        except ValueError:
            pass
    body_bytes = part.stat().st_size if part.exists() else 0
    successful = (
        process.returncode == 0
        and http_status is not None
        and 200 <= http_status < 300
        and part.exists()
    )
    if successful:
        os.replace(part, destination)
    return {
        "requested_url": url,
        "effective_url": final_url,
        "http_status": http_status,
        "content_type": content_type,
        "num_redirects": num_redirects,
        "curl_exit_code": process.returncode,
        "curl_stderr": process.stderr.strip() or None,
        "started_at": started_at,
        "completed_at": completed_at,
        "body_bytes": body_bytes,
        "success": successful,
        "partial_path": str(part) if part.exists() else None,
    }


def flatten_toc(contents: list[dict[str, Any]]) -> list[dict[str, Any]]:
    flattened: list[dict[str, Any]] = []

    def visit(
        nodes: list[dict[str, Any]],
        *,
        depth: int,
        parent_nav_index: int | None,
        path_numbers: tuple[int, ...],
        ancestor_titles: tuple[str, ...],
    ) -> None:
        for sibling_index, node in enumerate(nodes, start=1):
            nav_index = len(flattened) + 1
            title = str(node.get("title") or "").strip()
            item = {
                "nav_index": nav_index,
                "nav_path": ".".join(map(str, path_numbers + (sibling_index,))),
                "depth": depth,
                "parent_nav_index": parent_nav_index,
                "ancestor_titles": list(ancestor_titles),
                "title": title,
                "href": node.get("href"),
                "children_count": len(node.get("contents") or []),
            }
            flattened.append(item)
            children = node.get("contents") or []
            if not isinstance(children, list):
                item["toc_shape_error"] = "contents is not a list"
                continue
            visit(
                children,
                depth=depth + 1,
                parent_nav_index=nav_index,
                path_numbers=path_numbers + (sibling_index,),
                ancestor_titles=ancestor_titles + (title,),
            )

    visit(
        contents,
        depth=0,
        parent_nav_index=None,
        path_numbers=(),
        ancestor_titles=(),
    )
    return flattened


def first_unique(values: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return result


def crawl_one_page(
    page: dict[str, Any],
    root: Path,
    *,
    reused_start: tuple[Path, dict[str, Any]] | None,
) -> dict[str, Any]:
    page_index = page["page_index"]
    html_url = page["normalized_html_url"]
    slug = safe_slug(html_url)
    html_path = root / "html" / f"{page_index:04d}-{slug}.html"
    markdown_path = root / "pages" / f"{page_index:04d}-{slug}.md"
    warnings: list[str] = []
    errors: list[str] = []

    if reused_start and normalized_url(html_url) == normalized_url(START_URL):
        source_path, html_transport = reused_start
        shutil.copyfile(source_path, html_path)
        html_transport = dict(html_transport)
        html_transport["reused_start_download"] = True
    else:
        html_transport = curl_download(html_url, html_path)

    result: dict[str, Any] = {
        "page_index": page_index,
        "first_nav_index": page["first_nav_index"],
        "normalized_html_url": html_url,
        "local_html_path": str(html_path.relative_to(root)),
        "html_transport": html_transport,
        "local_markdown_path": str(markdown_path.relative_to(root)),
        "warnings": warnings,
        "errors": errors,
        "success": False,
    }
    if not html_transport["success"]:
        errors.append("HTML download failed")
        return result

    html_bytes = html_path.read_bytes()
    metadata = parse_html_metadata(html_bytes)
    result["html_sha256"] = sha256_bytes(html_bytes)
    result["html_bytes"] = len(html_bytes)
    result["html_title"] = metadata["html_title"]
    effective_html_url = html_transport["effective_url"] or html_url

    canonicals = first_unique(
        urljoin(effective_html_url, href) for href in metadata["canonical_hrefs"]
    )
    result["canonical_urls"] = canonicals
    if len(canonicals) > 1:
        warnings.append("Multiple distinct canonical URLs exposed by HTML")

    alternate_candidates = first_unique(metadata["markdown_alternates"])
    anchor_candidates = first_unique(metadata["markdown_anchors"])
    result["markdown_alternate_hrefs"] = alternate_candidates
    result["markdown_anchor_hrefs"] = anchor_candidates
    if alternate_candidates:
        markdown_href = alternate_candidates[0]
        discovery_method = "link[rel=alternate][type=text/markdown]"
    elif anchor_candidates:
        markdown_href = anchor_candidates[0]
        discovery_method = "visible HTML anchor ending in .md"
        warnings.append("No typed Markdown alternate link; used visible .md anchor")
    else:
        errors.append("No authoritative Markdown link was exposed by the HTML")
        return result

    markdown_url = urljoin(effective_html_url, markdown_href)
    result["markdown_discovery_method"] = discovery_method
    result["markdown_href_discovered"] = markdown_href
    result["markdown_url"] = markdown_url
    markdown_parts = urlsplit(markdown_url)
    if markdown_parts.netloc.lower() != "docs.aws.amazon.com":
        errors.append("Markdown link does not target docs.aws.amazon.com")
        return result
    if not markdown_parts.path.startswith(EXPECTED_PATH_PREFIX):
        errors.append("Markdown link leaves the expected Developer Guide path")
        return result
    if not markdown_parts.path.lower().endswith(".md"):
        errors.append("Authoritative Markdown link does not end in .md")
        return result

    markdown_transport = curl_download(markdown_url, markdown_path)
    result["markdown_transport"] = markdown_transport
    if not markdown_transport["success"]:
        errors.append("Markdown download failed")
        return result

    markdown_bytes = markdown_path.read_bytes()
    result["markdown_bytes"] = len(markdown_bytes)
    result["markdown_sha256"] = sha256_bytes(markdown_bytes)
    result["markdown_line_count"] = markdown_bytes.count(b"\n") + (
        0 if not markdown_bytes or markdown_bytes.endswith(b"\n") else 1
    )
    media_type = (markdown_transport["content_type"] or "").lower()
    if not media_type.startswith("text/markdown"):
        warnings.append(
            "Markdown endpoint returned unexpected content type: "
            + (markdown_transport["content_type"] or "<missing>")
        )
    if not markdown_bytes.strip():
        errors.append("Markdown response body is empty")
    prefix = markdown_bytes.lstrip()[:64].lower()
    if prefix.startswith(b"<!doctype html") or prefix.startswith(b"<html"):
        errors.append("Markdown endpoint returned an HTML-looking body")

    expected_md_path = re.sub(r"\.html$", ".md", urlsplit(html_url).path)
    result["matches_html_to_md_path_pattern"] = markdown_parts.path == expected_md_path
    if not result["matches_html_to_md_path_pattern"]:
        warnings.append("Markdown URL is not the simple .html -> .md path substitution")
    result["success"] = not errors
    return result


def json_dump(path: Path, value: Any) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def write_tsv(path: Path, manifest: list[dict[str, Any]]) -> None:
    fieldnames = [
        "nav_index",
        "nav_path",
        "depth",
        "parent_nav_index",
        "title",
        "href",
        "duplicate_of_nav_index",
        "page_index",
        "normalized_html_url",
        "html_url_effective",
        "markdown_url",
        "markdown_url_effective",
        "local_markdown_path",
        "markdown_bytes",
        "markdown_sha256",
        "success",
        "errors",
        "warnings",
    ]
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, dialect="excel-tab")
        writer.writeheader()
        for item in manifest:
            writer.writerow(
                {
                    "nav_index": item.get("nav_index"),
                    "nav_path": item.get("nav_path"),
                    "depth": item.get("depth"),
                    "parent_nav_index": item.get("parent_nav_index"),
                    "title": item.get("title"),
                    "href": item.get("href"),
                    "duplicate_of_nav_index": item.get("duplicate_of_nav_index"),
                    "page_index": item.get("page_index"),
                    "normalized_html_url": item.get("normalized_html_url"),
                    "html_url_effective": (item.get("html_transport") or {}).get(
                        "effective_url"
                    ),
                    "markdown_url": item.get("markdown_url"),
                    "markdown_url_effective": (
                        item.get("markdown_transport") or {}
                    ).get("effective_url"),
                    "local_markdown_path": item.get("local_markdown_path"),
                    "markdown_bytes": item.get("markdown_bytes"),
                    "markdown_sha256": item.get("markdown_sha256"),
                    "success": item.get("success"),
                    "errors": " | ".join(item.get("errors") or []),
                    "warnings": " | ".join(item.get("warnings") or []),
                }
            )


def write_toc_tree(path: Path, manifest: list[dict[str, Any]]) -> None:
    lines = [
        "# Amazon Connect Developer Guide left navigation",
        "",
        f"Source: [{START_URL}]({START_URL})",
        "",
    ]
    for item in manifest:
        indent = "  " * item["depth"]
        title = item["title"] or "(untitled)"
        local_path = item.get("local_markdown_path")
        suffix = ""
        if item.get("duplicate_of_nav_index"):
            suffix = f" (duplicate of nav #{item['duplicate_of_nav_index']})"
        if local_path:
            lines.append(f"{indent}- [{title}]({local_path}){suffix}")
        else:
            lines.append(f"{indent}- {title}{suffix}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_combined(
    path: Path,
    manifest: list[dict[str, Any]],
    *,
    toc_url: str,
    generated_at: str,
) -> dict[str, Any]:
    successful_first_entries = [
        item
        for item in manifest
        if item.get("success") and not item.get("duplicate_of_nav_index")
    ]
    header = (
        "# Amazon Connect Developer Guide — complete left-navigation corpus\n\n"
        f"- Start page: {START_URL}\n"
        f"- Left-navigation source: {toc_url}\n"
        f"- Crawled at: {generated_at}\n"
        f"- Included authoritative Markdown pages: {len(successful_first_entries)}\n"
        "- Extraction method: first-party HTML `text/markdown` alternate links; "
        "no HTML conversion\n\n"
        "Each source response is copied byte-for-byte immediately after its generated "
        "BEGIN header. AWS's responses omit terminal newlines, so one generated separator "
        "newline precedes each END boundary. Exact unwrapped response bytes live in `pages/`.\n\n"
    ).encode("utf-8")
    total_raw_bytes = 0
    with path.open("wb") as output:
        output.write(header)
        for item in successful_first_entries:
            markdown_path = path.parent / item["local_markdown_path"]
            raw = markdown_path.read_bytes()
            total_raw_bytes += len(raw)
            source_html = item["normalized_html_url"]
            source_markdown = item["markdown_url"]
            boundary = (
                "\n<!-- BEGIN AWS SOURCE PAGE "
                f"{item['page_index']:04d} -->\n"
                f"<!-- Navigation title: {html.escape(item['title'], quote=False)} -->\n"
                f"<!-- Navigation path: {item['nav_path']} -->\n"
                f"<!-- Source HTML: {source_html} -->\n"
                f"<!-- Source Markdown: {source_markdown} -->\n"
                f"<!-- Raw bytes: {item['markdown_bytes']} -->\n"
                f"<!-- Raw SHA-256: {item['markdown_sha256']} -->\n\n"
            ).encode("utf-8")
            output.write(boundary)
            output.write(raw)
            if raw and not raw.endswith(b"\n"):
                output.write(b"\n")
            output.write(
                f"\n<!-- END AWS SOURCE PAGE {item['page_index']:04d} -->\n".encode(
                    "utf-8"
                )
            )
    return {
        "path": str(path.name),
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
        "included_pages": len(successful_first_entries),
        "sum_raw_markdown_bytes": total_raw_bytes,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Output directory (defaults to this script's directory)",
    )
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=True)
    (root / "html").mkdir(exist_ok=True)
    (root / "pages").mkdir(exist_ok=True)
    (root / "failures" / "bodies").mkdir(parents=True, exist_ok=True)
    crawl_started_at = utc_now()

    start_download_path = root / "start-page.html"
    start_transport = curl_download(START_URL, start_download_path)
    if not start_transport["success"]:
        json_dump(
            root / "fatal-error.json",
            {
                "stage": "start HTML download",
                "transport": start_transport,
                "recorded_at": utc_now(),
            },
        )
        print(json.dumps({"fatal": "start HTML download failed"}))
        return 2

    start_metadata = parse_html_metadata(start_download_path.read_bytes())
    toc_hrefs = first_unique(start_metadata["toc_hrefs"])
    if len(toc_hrefs) != 1:
        json_dump(
            root / "fatal-error.json",
            {
                "stage": "TOC discovery",
                "toc_hrefs": toc_hrefs,
                "recorded_at": utc_now(),
            },
        )
        print(json.dumps({"fatal": f"expected one TOC href, found {len(toc_hrefs)}"}))
        return 3
    toc_url = urljoin(start_transport["effective_url"] or START_URL, toc_hrefs[0])
    toc_path = root / "toc-contents.json"
    toc_transport = curl_download(toc_url, toc_path)
    if not toc_transport["success"]:
        json_dump(
            root / "fatal-error.json",
            {
                "stage": "TOC download",
                "toc_url": toc_url,
                "transport": toc_transport,
                "recorded_at": utc_now(),
            },
        )
        print(json.dumps({"fatal": "TOC download failed"}))
        return 4

    try:
        toc_document = json.loads(toc_path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        json_dump(
            root / "fatal-error.json",
            {"stage": "TOC parse", "error": str(error), "recorded_at": utc_now()},
        )
        print(json.dumps({"fatal": "TOC parse failed"}))
        return 5
    contents = toc_document.get("contents")
    if not isinstance(contents, list):
        print(json.dumps({"fatal": "TOC has no contents array"}))
        return 6

    nav_entries = flatten_toc(contents)
    first_nav_by_url: dict[str, int] = {}
    pages_to_crawl: list[dict[str, Any]] = []
    structural_failures: list[dict[str, Any]] = []
    base_url = toc_transport["effective_url"] or toc_url
    for item in nav_entries:
        href = item.get("href")
        if not isinstance(href, str) or not href.strip():
            item["success"] = False
            item["errors"] = ["Navigation entry has no href"]
            structural_failures.append(item)
            continue
        html_url = normalized_url(urljoin(base_url, href))
        parts = urlsplit(html_url)
        item["normalized_html_url"] = html_url
        if parts.netloc.lower() != "docs.aws.amazon.com":
            item["success"] = False
            item["errors"] = ["Navigation href leaves docs.aws.amazon.com"]
            structural_failures.append(item)
            continue
        if not parts.path.startswith(EXPECTED_PATH_PREFIX):
            item["success"] = False
            item["errors"] = ["Navigation href leaves Developer Guide path"]
            structural_failures.append(item)
            continue
        if not parts.path.lower().endswith(".html"):
            item["success"] = False
            item["errors"] = ["Navigation href is not an HTML page"]
            structural_failures.append(item)
            continue
        if html_url in first_nav_by_url:
            item["duplicate_of_nav_index"] = first_nav_by_url[html_url]
            continue
        first_nav_by_url[html_url] = item["nav_index"]
        item["page_index"] = len(pages_to_crawl) + 1
        item["first_nav_index"] = item["nav_index"]
        pages_to_crawl.append(item)

    page_results: dict[str, dict[str, Any]] = {}
    with concurrent.futures.ThreadPoolExecutor(
        max_workers=max(1, min(args.workers, 16))
    ) as executor:
        future_map = {
            executor.submit(
                crawl_one_page,
                item,
                root,
                reused_start=(start_download_path, start_transport),
            ): item
            for item in pages_to_crawl
        }
        for future in concurrent.futures.as_completed(future_map):
            page = future_map[future]
            try:
                result = future.result()
            except Exception as error:  # Preserve a crawl record even on bugs.
                result = {
                    "page_index": page["page_index"],
                    "first_nav_index": page["first_nav_index"],
                    "normalized_html_url": page["normalized_html_url"],
                    "success": False,
                    "errors": [f"Unhandled crawler exception: {error!r}"],
                    "warnings": [],
                }
            page_results[page["normalized_html_url"]] = result
            with PRINT_LOCK:
                state = "ok" if result.get("success") else "FAIL"
                print(
                    f"[{result['page_index']:04d}/{len(pages_to_crawl):04d}] "
                    f"{state} {page['normalized_html_url']}",
                    file=sys.stderr,
                    flush=True,
                )

    manifest: list[dict[str, Any]] = []
    for nav_item in nav_entries:
        item = dict(nav_item)
        html_url = item.get("normalized_html_url")
        if html_url and html_url in page_results:
            item.update(page_results[html_url])
        elif item.get("duplicate_of_nav_index") and html_url in page_results:
            item.update(page_results[html_url])
            item["duplicate_of_nav_index"] = nav_item["duplicate_of_nav_index"]
        manifest.append(item)

    # Retain failed HTTP bodies with explicit names, rather than leaving .part files.
    for item in manifest:
        for transport_name in ("html_transport", "markdown_transport"):
            transport = item.get(transport_name) or {}
            partial = transport.get("partial_path")
            if not partial:
                continue
            partial_path = Path(partial)
            if not partial_path.exists():
                continue
            failure_path = (
                root
                / "failures"
                / "bodies"
                / f"nav-{item['nav_index']:04d}-{transport_name}.body"
            )
            shutil.move(str(partial_path), failure_path)
            transport["failure_body_path"] = str(failure_path.relative_to(root))
            transport["partial_path"] = None

    failures = [item for item in manifest if not item.get("success")]
    duplicate_entries = [item for item in manifest if item.get("duplicate_of_nav_index")]
    first_entries = [item for item in manifest if not item.get("duplicate_of_nav_index")]
    successful_first_entries = [item for item in first_entries if item.get("success")]
    warned_entries = [item for item in manifest if item.get("warnings")]
    html_redirects = [
        item
        for item in successful_first_entries
        if (item.get("html_transport") or {}).get("num_redirects", 0)
    ]
    markdown_redirects = [
        item
        for item in successful_first_entries
        if (item.get("markdown_transport") or {}).get("num_redirects", 0)
    ]
    pattern_matches = [
        item
        for item in successful_first_entries
        if item.get("matches_html_to_md_path_pattern")
    ]
    crawl_completed_at = utc_now()

    manifest_document = {
        "schema_version": 1,
        "guide": "Amazon Connect Developer Guide",
        "start_url": START_URL,
        "toc_discovery": {
            "html_meta_name": "tocs",
            "href": toc_hrefs[0],
            "url": toc_url,
            "local_path": str(toc_path.relative_to(root)),
            "bytes": toc_path.stat().st_size,
            "sha256": sha256_file(toc_path),
            "transport": toc_transport,
        },
        "markdown_discovery": (
            "link[rel=alternate][type=text/markdown], with the visible .md anchor "
            "as an explicit-page fallback"
        ),
        "crawl_started_at": crawl_started_at,
        "crawl_completed_at": crawl_completed_at,
        "entries": manifest,
    }
    json_dump(root / "manifest.json", manifest_document)
    write_tsv(root / "manifest.tsv", manifest)
    write_toc_tree(root / "toc-tree.md", manifest)
    json_dump(root / "failures.json", failures)
    json_dump(root / "duplicates.json", duplicate_entries)

    combined = write_combined(
        root / "amazon-connect-developer-guide-combined.md",
        manifest,
        toc_url=toc_url,
        generated_at=crawl_completed_at,
    )
    raw_bytes = sum(item.get("markdown_bytes") or 0 for item in successful_first_entries)
    raw_html_bytes = sum(item.get("html_bytes") or 0 for item in successful_first_entries)
    raw_lines = sum(
        item.get("markdown_line_count") or 0 for item in successful_first_entries
    )
    validation = {
        "guide": "Amazon Connect Developer Guide",
        "start_url": START_URL,
        "toc_url": toc_url,
        "toc_sha256": sha256_file(toc_path),
        "toc_bytes": toc_path.stat().st_size,
        "crawl_started_at": crawl_started_at,
        "crawl_completed_at": crawl_completed_at,
        "nav_entry_count": len(manifest),
        "nav_entries_with_href": sum(bool(item.get("href")) for item in manifest),
        "unique_html_page_count": len(first_entries),
        "expected_unique_page_count": EXPECTED_UNIQUE_PAGE_COUNT,
        "expected_unique_page_count_matches": (
            len(first_entries) == EXPECTED_UNIQUE_PAGE_COUNT
        ),
        "successful_unique_page_count": len(successful_first_entries),
        "failed_nav_entry_count": len(failures),
        "duplicate_nav_entry_count": len(duplicate_entries),
        "warning_entry_count": len(warned_entries),
        "max_nav_depth_zero_based": max(
            (item["depth"] for item in manifest), default=0
        ),
        "html_redirect_count": len(html_redirects),
        "markdown_redirect_count": len(markdown_redirects),
        "typed_markdown_alternate_count": sum(
            item.get("markdown_discovery_method")
            == "link[rel=alternate][type=text/markdown]"
            for item in successful_first_entries
        ),
        "html_to_md_path_pattern_match_count": len(pattern_matches),
        "raw_markdown_bytes": raw_bytes,
        "raw_markdown_lines": raw_lines,
        "raw_markdown_without_terminal_newline_count": sum(
            not (root / item["local_markdown_path"]).read_bytes().endswith(b"\n")
            for item in successful_first_entries
        ),
        "raw_html_bytes": raw_html_bytes,
        "raw_html_files_present": sum(
            (root / item["local_html_path"]).is_file()
            for item in successful_first_entries
        ),
        "raw_page_files_present": sum(
            (root / item["local_markdown_path"]).is_file()
            for item in successful_first_entries
        ),
        "raw_page_sha256_mismatches": [
            item["nav_index"]
            for item in successful_first_entries
            if sha256_file(root / item["local_markdown_path"])
            != item["markdown_sha256"]
        ],
        "combined": combined,
        "complete": (
            len(failures) == 0
            and len(first_entries) == EXPECTED_UNIQUE_PAGE_COUNT
            and len(successful_first_entries) == len(first_entries)
            and combined["included_pages"] == len(first_entries)
        ),
    }
    json_dump(root / "validation.json", validation)

    readme = f"""# Amazon Connect Developer Guide crawl

This directory is a complete snapshot of the pages represented in the guide's
left navigation at crawl time. The start page exposed `{toc_hrefs[0]}` through
`meta[name=tocs]`; that first-party JSON was traversed depth-first in display
order. Each HTML page was then fetched and its
`link[rel=alternate][type=text/markdown]` URL downloaded. No HTML-to-Markdown
conversion was used.

## Result

- Crawled: {crawl_started_at} to {crawl_completed_at}
- Navigation entries: {len(manifest)}
- Unique HTML pages: {len(first_entries)}
- Successful authoritative Markdown pages: {len(successful_first_entries)}
- Duplicate navigation links: {len(duplicate_entries)}
- Failed navigation entries/pages: {len(failures)}
- Entries with warnings: {len(warned_entries)}
- HTML redirects: {len(html_redirects)}
- Markdown redirects: {len(markdown_redirects)}
- Raw Markdown: {raw_bytes} bytes, {raw_lines} lines
- HTML discovery snapshots: {raw_html_bytes} bytes
- Complete: {str(validation['complete']).lower()}

## Files

- `toc-contents.json`: exact AWS left-navigation response.
- `toc-tree.md`: readable nested navigation in original order.
- `manifest.json`: full ordered crawl metadata, hierarchy, transport details,
  checksums, warnings, and failures.
- `manifest.tsv`: compact ordered manifest.
- `pages/`: exact authoritative Markdown responses, one per unique page.
- `html/`: HTML snapshots used to discover each Markdown link.
- `amazon-connect-developer-guide-combined.md`: all successful raw Markdown in
  navigation order, with source/checksum boundary comments.
- `validation.json`: aggregate counts and integrity checks.
- `failures.json`, `duplicates.json`: explicit exception records.
"""
    (root / "README.md").write_text(readme, encoding="utf-8")

    print(json.dumps(validation, ensure_ascii=False, indent=2))
    return 0 if validation["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
