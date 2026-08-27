#!/usr/bin/env python3
"""Crawl the Amazon Connect Administrator Guide's browser navigation.

The crawler deliberately uses each HTML page to discover its AWS-published
``text/markdown`` alternate. It never converts HTML to Markdown.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import random
import re
import sys
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urldefrag, urljoin, urlparse
from urllib.request import Request, build_opener


START_URL = (
    "https://docs.aws.amazon.com/connect/latest/adminguide/"
    "what-is-amazon-connect.html"
)
GUIDE_PREFIX = "/connect/latest/adminguide/"
USER_AGENT = (
    "Mozilla/5.0 (compatible; AmazonConnectDocsArchiver/1.0; "
    "+https://docs.aws.amazon.com/)"
)


class DocumentationHTMLParser(HTMLParser):
    """Extract browser-document metadata without approximating its content."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.toc_hrefs: list[str] = []
        self.markdown_hrefs: list[str] = []
        self.canonical_hrefs: list[str] = []
        self._in_title = False
        self._title_parts: list[str] = []

    @property
    def title(self) -> str:
        return "".join(self._title_parts).strip()

    def handle_starttag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        values = {key.lower(): (value or "") for key, value in attrs}
        tag = tag.lower()
        if tag == "meta" and values.get("name", "").lower() == "tocs":
            if values.get("content"):
                self.toc_hrefs.append(values["content"])
        elif tag == "link":
            rel = {part.lower() for part in values.get("rel", "").split()}
            href = values.get("href", "")
            if "canonical" in rel and href:
                self.canonical_hrefs.append(href)
            if (
                "alternate" in rel
                and values.get("type", "").lower() == "text/markdown"
                and href
            ):
                self.markdown_hrefs.append(href)
        elif tag == "a":
            href = values.get("href", "")
            if urlparse(href).path.lower().endswith(".md"):
                self.markdown_hrefs.append(href)
        elif tag == "title":
            self._in_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_parts.append(data)


@dataclass(frozen=True)
class ResponseData:
    requested_url: str
    final_url: str
    status: int
    headers: dict[str, str]
    body: bytes
    attempts: int


class Fetcher:
    def __init__(self, timeout: float, retries: int) -> None:
        self.timeout = timeout
        self.retries = retries
        self._local = threading.local()

    def _opener(self):
        opener = getattr(self._local, "opener", None)
        if opener is None:
            opener = build_opener()
            self._local.opener = opener
        return opener

    def fetch(self, url: str, accept: str) -> ResponseData:
        last_error: Exception | None = None
        for attempt in range(1, self.retries + 2):
            request = Request(
                url,
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept": accept,
                    "Accept-Encoding": "identity",
                },
            )
            try:
                with self._opener().open(request, timeout=self.timeout) as response:
                    body = response.read()
                    headers = {key.lower(): value for key, value in response.headers.items()}
                    return ResponseData(
                        requested_url=url,
                        final_url=response.geturl(),
                        status=getattr(response, "status", response.getcode()),
                        headers=headers,
                        body=body,
                        attempts=attempt,
                    )
            except HTTPError as error:
                last_error = error
                retryable = error.code in {408, 425, 429, 500, 502, 503, 504}
                if not retryable or attempt > self.retries:
                    raise
            except (URLError, TimeoutError, ConnectionError) as error:
                last_error = error
                if attempt > self.retries:
                    raise
            delay = min(10.0, 0.35 * (2 ** (attempt - 1))) + random.random() * 0.25
            time.sleep(delay)
        assert last_error is not None
        raise last_error


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-url", default=START_URL)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent,
    )
    parser.add_argument("--max-workers", type=int, default=12)
    parser.add_argument("--timeout", type=float, default=40.0)
    parser.add_argument("--retries", type=int, default=4)
    parser.add_argument(
        "--expected-pages",
        type=int,
        default=1150,
        help="Hard completeness invariant for unique local HTML pages.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Fetch only the first N unique pages (for crawler testing).",
    )
    return parser.parse_args()


def parse_html(document: bytes, url: str) -> DocumentationHTMLParser:
    try:
        text = document.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ValueError(f"HTML is not UTF-8 at {url}: {error}") from error
    parser = DocumentationHTMLParser()
    parser.feed(text)
    parser.close()
    return parser


def normalize_page_url(base_url: str, href: str) -> str:
    absolute, _fragment = urldefrag(urljoin(base_url, href))
    return absolute


def is_guide_page(url: str) -> bool:
    parsed = urlparse(url)
    return (
        parsed.scheme == "https"
        and parsed.netloc == "docs.aws.amazon.com"
        and parsed.path.startswith(GUIDE_PREFIX)
        and parsed.path.lower().endswith(".html")
    )


def flatten_navigation(toc: dict[str, Any], toc_url: str) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []

    def visit(nodes: list[dict[str, Any]], depth: int, parents: list[str]) -> None:
        for node in nodes:
            title = str(node.get("title", "")).strip()
            href = node.get("href")
            absolute_url = (
                normalize_page_url(toc_url, str(href)) if href is not None else None
            )
            entry = {
                "nav_index": len(entries) + 1,
                "depth": depth,
                "title": title,
                "breadcrumb": [*parents, title],
                "href": href,
                "html_url": absolute_url,
                "is_guide_page": bool(absolute_url and is_guide_page(absolute_url)),
            }
            entries.append(entry)
            children = node.get("contents", [])
            if isinstance(children, list):
                visit(children, depth + 1, [*parents, title])

    contents = toc.get("contents")
    if not isinstance(contents, list):
        raise ValueError("TOC JSON does not contain a top-level contents array")
    visit(contents, 0, [])
    return entries


def deduplicate_navigation(
    nav_entries: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    pages: list[dict[str, Any]] = []
    first_by_url: dict[str, dict[str, Any]] = {}
    duplicates: list[dict[str, Any]] = []
    for entry in nav_entries:
        if not entry["is_guide_page"]:
            entry["page_index"] = None
            continue
        url = entry["html_url"]
        first = first_by_url.get(url)
        if first is not None:
            entry["page_index"] = first["page_index"]
            duplicates.append(
                {
                    "kind": "duplicate_navigation_url",
                    "html_url": url,
                    "first_nav_index": first["first_nav_index"],
                    "duplicate_nav_index": entry["nav_index"],
                    "first_title": first["title"],
                    "duplicate_title": entry["title"],
                }
            )
            continue
        page = {
            "page_index": len(pages) + 1,
            "first_nav_index": entry["nav_index"],
            "depth": entry["depth"],
            "title": entry["title"],
            "breadcrumb": entry["breadcrumb"],
            "html_url": url,
        }
        entry["page_index"] = page["page_index"]
        first_by_url[url] = page
        pages.append(page)
    return pages, duplicates


def unique_preserving_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return result


def english_locale_variant(url: str) -> str | None:
    """Return AWS's explicit English-locale equivalent of a default-locale URL."""
    parsed = urlparse(url)
    if (
        parsed.scheme == "https"
        and parsed.netloc == "docs.aws.amazon.com"
        and parsed.path.startswith("/connect/")
    ):
        return parsed._replace(path="/en_us" + parsed.path).geturl()
    return None


def header_subset(headers: dict[str, str]) -> dict[str, str | None]:
    return {
        "content_type": headers.get("content-type"),
        "content_length": headers.get("content-length"),
        "etag": headers.get("etag"),
        "last_modified": headers.get("last-modified"),
        "content_signal": headers.get("content-signal"),
    }


def slugify(value: str, maximum: int = 80) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return (slug or "page")[:maximum].rstrip("-")


def markdown_title(text: str) -> str | None:
    for line in text.splitlines():
        match = re.match(r"^#\s+(.+?)\s*$", line)
        if match:
            return re.sub(r"\s+#+\s*$", "", match.group(1)).strip()
    return None


def error_record(stage: str, page: dict[str, Any], error: Exception) -> dict[str, Any]:
    status = error.code if isinstance(error, HTTPError) else None
    return {
        "page_index": page["page_index"],
        "title": page["title"],
        "html_url": page["html_url"],
        "stage": stage,
        "error_type": type(error).__name__,
        "http_status": status,
        "message": str(error),
    }


def crawl_page(
    page: dict[str, Any], fetcher: Fetcher, pages_dir: Path
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    result = dict(page)
    try:
        html_response = fetcher.fetch(
            page["html_url"], "text/html,application/xhtml+xml;q=0.9,*/*;q=0.1"
        )
    except Exception as error:  # noqa: BLE001 - emitted in structured failure log
        result["status"] = "failed"
        return result, error_record("html_fetch", page, error)

    result.update(
        {
            "html_final_url": html_response.final_url,
            "html_status": html_response.status,
            "html_attempts": html_response.attempts,
            "html_headers": header_subset(html_response.headers),
            "html_bytes": len(html_response.body),
        }
    )
    try:
        parsed = parse_html(html_response.body, html_response.final_url)
    except Exception as error:  # noqa: BLE001
        result["status"] = "failed"
        return result, error_record("html_parse", page, error)

    markdown_urls = unique_preserving_order(
        [urljoin(html_response.final_url, href) for href in parsed.markdown_hrefs]
    )
    canonical_urls = unique_preserving_order(
        [urljoin(html_response.final_url, href) for href in parsed.canonical_hrefs]
    )
    result.update(
        {
            "html_title": parsed.title or None,
            "canonical_urls": canonical_urls,
            "markdown_links": markdown_urls,
        }
    )
    if not markdown_urls:
        result["status"] = "failed"
        return result, {
            "page_index": page["page_index"],
            "title": page["title"],
            "html_url": page["html_url"],
            "stage": "markdown_discovery",
            "error_type": "MissingMarkdownAlternate",
            "http_status": None,
            "message": "HTML page exposed no text/markdown alternate or .md link",
        }

    markdown_url = markdown_urls[0]
    locale_variant = english_locale_variant(markdown_url)
    markdown_candidates = unique_preserving_order(
        [markdown_url, *([locale_variant] if locale_variant else [])]
    )
    result["markdown_url"] = markdown_url
    result["markdown_candidate_urls"] = markdown_candidates
    markdown_response: ResponseData | None = None
    markdown_fetch_error: Exception | None = None
    primary_markdown_error: dict[str, Any] | None = None
    for candidate_index, candidate_url in enumerate(markdown_candidates):
        try:
            markdown_response = fetcher.fetch(
                candidate_url, "text/markdown,text/plain;q=0.9,*/*;q=0.1"
            )
            result["markdown_fetch_url"] = candidate_url
            result["markdown_fallback_used"] = candidate_index > 0
            break
        except Exception as error:  # noqa: BLE001
            markdown_fetch_error = error
            if candidate_index == 0:
                primary_markdown_error = {
                    "error_type": type(error).__name__,
                    "http_status": error.code if isinstance(error, HTTPError) else None,
                    "message": str(error),
                }
            # Locale fallback is narrowly for a broken AWS-advertised 404. Network
            # and server errors have already gone through retry/backoff and must not
            # silently change source URLs.
            if not isinstance(error, HTTPError) or error.code != 404:
                break
    if markdown_response is None:
        assert markdown_fetch_error is not None
        result["status"] = "failed"
        failure = error_record("markdown_fetch", page, markdown_fetch_error)
        failure["markdown_url"] = markdown_url
        failure["markdown_candidate_urls"] = markdown_candidates
        failure["primary_markdown_error"] = primary_markdown_error
        return result, failure

    if primary_markdown_error is not None:
        result["primary_markdown_error"] = primary_markdown_error

    content_type = markdown_response.headers.get("content-type", "")
    if "text/markdown" not in content_type.lower():
        result["status"] = "failed"
        return result, {
            "page_index": page["page_index"],
            "title": page["title"],
            "html_url": page["html_url"],
            "markdown_url": markdown_url,
            "stage": "markdown_validate",
            "error_type": "UnexpectedContentType",
            "http_status": markdown_response.status,
            "message": f"Expected text/markdown, got {content_type!r}",
        }
    try:
        markdown_text = markdown_response.body.decode("utf-8")
    except UnicodeDecodeError as error:
        result["status"] = "failed"
        return result, error_record("markdown_utf8_validate", page, error)

    filename = f"{page['page_index']:04d}-{slugify(page['title'])}.md"
    file_path = pages_dir / filename
    file_path.write_bytes(markdown_response.body)
    fallback_html_metadata: dict[str, Any] = {}
    if result.get("markdown_fallback_used"):
        anomaly_dir = pages_dir.parent / "anomalies"
        anomaly_dir.mkdir(parents=True, exist_ok=True)
        anomaly_filename = (
            f"{page['page_index']:04d}-{slugify(page['title'])}-source.html"
        )
        anomaly_path = anomaly_dir / anomaly_filename
        anomaly_path.write_bytes(html_response.body)
        fallback_html_metadata = {
            "fallback_html_evidence_file": f"anomalies/{anomaly_filename}",
            "fallback_html_evidence_bytes": len(html_response.body),
            "fallback_html_evidence_sha256": hashlib.sha256(
                html_response.body
            ).hexdigest(),
        }
    result.update(
        {
            "status": "downloaded",
            "markdown_provenance": "aws_native_text_markdown",
            "html_to_markdown_conversion": False,
            "markdown_final_url": markdown_response.final_url,
            "markdown_status": markdown_response.status,
            "markdown_attempts": markdown_response.attempts,
            "markdown_headers": header_subset(markdown_response.headers),
            "markdown_file": f"pages/{filename}",
            "markdown_bytes": len(markdown_response.body),
            "markdown_characters": len(markdown_text),
            "markdown_lines": len(markdown_text.splitlines()),
            "markdown_sha256": hashlib.sha256(markdown_response.body).hexdigest(),
            "markdown_title": markdown_title(markdown_text),
            **fallback_html_metadata,
        }
    )
    return result, None


def escape_table(value: Any) -> str:
    if value is None:
        return ""
    return str(value).replace("|", "\\|").replace("\n", " ")


def write_nav_tree(path: Path, nav_entries: list[dict[str, Any]]) -> None:
    lines = [
        "# Amazon Connect Administrator Guide navigation tree",
        "",
        "The indentation and order mirror AWS's browser left navigation.",
        "",
    ]
    for entry in nav_entries:
        indent = "  " * entry["depth"]
        index = (
            f"page {entry['page_index']:04d}"
            if entry.get("page_index") is not None
            else "not a local HTML page"
        )
        if entry.get("html_url"):
            lines.append(
                f"{indent}- [{escape_table(entry['title'])}]"
                f"({entry['html_url']}) ({index})"
            )
        else:
            lines.append(f"{indent}- {escape_table(entry['title'])} ({index})")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_manifest_markdown(
    path: Path, pages: list[dict[str, Any]], nav_entry_count: int
) -> None:
    lines = [
        "# Amazon Connect Administrator Guide crawl manifest",
        "",
        f"Navigation entries: {nav_entry_count}",
        f"Unique local HTML pages: {len(pages)}",
        "",
        "| # | Depth | Navigation title | HTML source | Markdown source | File | Status | Bytes | SHA-256 |",
        "|---:|---:|---|---|---|---|---|---:|---|",
    ]
    for page in pages:
        html_link = f"[HTML]({page['html_url']})"
        markdown_url = page.get("markdown_final_url") or page.get("markdown_url")
        markdown_link = f"[Markdown]({markdown_url})" if markdown_url else ""
        file_link = page.get("markdown_file", "")
        lines.append(
            "| "
            + " | ".join(
                [
                    f"{page['page_index']:04d}",
                    str(page["depth"]),
                    escape_table(page["title"]),
                    html_link,
                    markdown_link,
                    escape_table(file_link),
                    escape_table(page.get("status")),
                    escape_table(page.get("markdown_bytes")),
                    escape_table(page.get("markdown_sha256")),
                ]
            )
            + " |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_combined(path: Path, pages: list[dict[str, Any]], generated_at: str) -> None:
    downloaded = [page for page in pages if page.get("status") == "downloaded"]
    with path.open("wb") as stream:
        preamble = (
            "# Amazon Connect Administrator Guide — authoritative Markdown corpus\n\n"
            f"Generated: {generated_at}\n\n"
            f"Pages: {len(downloaded)}\n\n"
            "Each page body below is the exact UTF-8 byte sequence returned by the "
            "AWS-published `text/markdown` alternate, bounded only by HTML comments "
            "and source metadata. Exact standalone responses are retained in `pages/`.\n\n"
        )
        stream.write(preamble.encode("utf-8"))
        for page in downloaded:
            source = (
                "\n\n---\n\n"
                f"<!-- BEGIN AWS PAGE {page['page_index']:04d}\n"
                f"navigation-title: {page['title']}\n"
                f"navigation-depth: {page['depth']}\n"
                f"html-source: {page['html_final_url']}\n"
                f"markdown-source: {page['markdown_final_url']}\n"
                f"sha256: {page['markdown_sha256']}\n"
                "-->\n\n"
            )
            stream.write(source.encode("utf-8"))
            body = (path.parent / page["markdown_file"]).read_bytes()
            stream.write(body)
            if not body.endswith(b"\n"):
                stream.write(b"\n")
            stream.write(
                f"\n<!-- END AWS PAGE {page['page_index']:04d} -->\n".encode("utf-8")
            )


def main() -> int:
    args = parse_args()
    if args.max_workers < 1:
        raise SystemExit("--max-workers must be at least 1")
    output = args.output.resolve()
    pages_dir = output / "pages"
    output.mkdir(parents=True, exist_ok=True)
    pages_dir.mkdir(parents=True, exist_ok=True)
    fetcher = Fetcher(timeout=args.timeout, retries=args.retries)
    generated_at = datetime.now(timezone.utc).isoformat()

    print(f"Fetching start HTML: {args.start_url}", flush=True)
    start_response = fetcher.fetch(args.start_url, "text/html,*/*;q=0.1")
    (output / "start-page.html").write_bytes(start_response.body)
    start_parser = parse_html(start_response.body, start_response.final_url)
    if not start_parser.toc_hrefs:
        raise RuntimeError("Start HTML did not expose a meta[name=tocs] URL")
    toc_url = urljoin(start_response.final_url, start_parser.toc_hrefs[0])
    print(f"Fetching browser TOC: {toc_url}", flush=True)
    toc_response = fetcher.fetch(toc_url, "application/json,*/*;q=0.1")
    (output / "toc-contents.json").write_bytes(toc_response.body)
    toc = json.loads(toc_response.body.decode("utf-8"))
    nav_entries = flatten_navigation(toc, toc_response.final_url)
    pages, duplicates = deduplicate_navigation(nav_entries)
    discovered_page_count = len(pages)
    if discovered_page_count != args.expected_pages:
        raise RuntimeError(
            "Browser TOC completeness assertion failed: "
            f"expected {args.expected_pages} unique local HTML pages, "
            f"discovered {discovered_page_count}"
        )
    skipped_entries = [entry for entry in nav_entries if not entry["is_guide_page"]]
    if args.limit is not None:
        pages = pages[: args.limit]
        selected_indexes = {page["page_index"] for page in pages}
        for entry in nav_entries:
            if entry.get("page_index") not in selected_indexes:
                entry["page_index"] = None
    print(
        f"Discovered {len(nav_entries)} nav entries, {len(pages)} unique local HTML pages, "
        f"{len(duplicates)} duplicate nav URLs, {len(skipped_entries)} skipped entries",
        flush=True,
    )
    write_nav_tree(output / "nav-tree.md", nav_entries)

    crawled_by_index: dict[int, dict[str, Any]] = {}
    failures: list[dict[str, Any]] = []
    print(f"Fetching HTML and native Markdown with {args.max_workers} workers", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.max_workers) as executor:
        futures = {
            executor.submit(crawl_page, page, fetcher, pages_dir): page for page in pages
        }
        completed = 0
        for future in concurrent.futures.as_completed(futures):
            page = futures[future]
            try:
                result, failure = future.result()
            except Exception as error:  # noqa: BLE001
                result = {**page, "status": "failed"}
                failure = error_record("worker", page, error)
            crawled_by_index[page["page_index"]] = result
            if failure is not None:
                failures.append(failure)
            completed += 1
            if completed % 25 == 0 or completed == len(pages):
                print(f"Completed {completed}/{len(pages)} pages", flush=True)

    crawled_pages = [crawled_by_index[page["page_index"]] for page in pages]
    final_markdown_urls: dict[str, list[int]] = {}
    hashes: dict[str, list[int]] = {}
    redirects: list[dict[str, Any]] = []
    markdown_fallbacks: list[dict[str, Any]] = []
    for page in crawled_pages:
        if page.get("html_final_url") and page["html_final_url"] != page["html_url"]:
            redirects.append(
                {
                    "kind": "html_redirect",
                    "page_index": page["page_index"],
                    "requested": page["html_url"],
                    "final": page["html_final_url"],
                }
            )
        if page.get("markdown_fetch_url") and page.get("markdown_final_url") != page.get(
            "markdown_fetch_url"
        ):
            redirects.append(
                {
                    "kind": "markdown_redirect",
                    "page_index": page["page_index"],
                    "requested": page["markdown_fetch_url"],
                    "final": page.get("markdown_final_url"),
                }
            )
        if page.get("markdown_fallback_used"):
            markdown_fallbacks.append(
                {
                    "kind": "explicit_english_locale_fallback",
                    "page_index": page["page_index"],
                    "advertised_markdown_url": page["markdown_url"],
                    "fallback_markdown_url": page["markdown_fetch_url"],
                    "primary_markdown_error": page.get("primary_markdown_error"),
                    "raw_html_evidence_file": page.get(
                        "fallback_html_evidence_file"
                    ),
                    "raw_html_evidence_bytes": page.get(
                        "fallback_html_evidence_bytes"
                    ),
                    "raw_html_evidence_sha256": page.get(
                        "fallback_html_evidence_sha256"
                    ),
                }
            )
        if page.get("markdown_final_url"):
            final_markdown_urls.setdefault(page["markdown_final_url"], []).append(
                page["page_index"]
            )
        if page.get("markdown_sha256"):
            hashes.setdefault(page["markdown_sha256"], []).append(page["page_index"])
    duplicates.extend(
        {
            "kind": "duplicate_final_markdown_url",
            "markdown_final_url": url,
            "page_indexes": indexes,
        }
        for url, indexes in final_markdown_urls.items()
        if len(indexes) > 1
    )
    duplicates.extend(
        {
            "kind": "duplicate_markdown_content",
            "markdown_sha256": digest,
            "page_indexes": indexes,
        }
        for digest, indexes in hashes.items()
        if len(indexes) > 1
    )
    failures.sort(key=lambda item: item["page_index"])
    downloaded = [page for page in crawled_pages if page.get("status") == "downloaded"]
    total_markdown_bytes = sum(page["markdown_bytes"] for page in downloaded)
    combined_path = output / "amazon-connect-administrator-guide.md"
    write_combined(combined_path, crawled_pages, generated_at)
    combined_body = combined_path.read_bytes()
    combined_bytes = len(combined_body)
    combined_sha256 = hashlib.sha256(combined_body).hexdigest()
    combined_begin_markers = combined_body.count(b"<!-- BEGIN AWS PAGE ")
    combined_end_markers = combined_body.count(b"<!-- END AWS PAGE ")
    manifest = {
        "schema_version": 1,
        "generated_at": generated_at,
        "crawl_method": {
            "start_url": args.start_url,
            "start_final_url": start_response.final_url,
            "toc_discovery": "meta[name=tocs] in start HTML",
            "toc_url": toc_response.final_url,
            "page_discovery": "recursive pre-order traversal of browser TOC contents",
            "markdown_discovery": (
                "per-page HTML link[rel=alternate][type=text/markdown], with the "
                "visible .md anchor accepted as the same AWS-published endpoint"
            ),
            "html_to_markdown_conversion": False,
            "max_workers": args.max_workers,
            "timeout_seconds": args.timeout,
            "retries": args.retries,
            "limit": args.limit,
        },
        "counts": {
            "navigation_entries": len(nav_entries),
            "unique_local_html_pages_discovered": discovered_page_count,
            "unique_local_html_pages_selected": len(pages),
            "downloaded_markdown_pages": len(downloaded),
            "aws_native_markdown_pages": sum(
                page.get("markdown_provenance") == "aws_native_text_markdown"
                for page in downloaded
            ),
            "html_derived_markdown_pages": sum(
                bool(page.get("html_to_markdown_conversion")) for page in downloaded
            ),
            "failed_pages": len(failures),
            "skipped_navigation_entries": len(skipped_entries),
            "duplicate_navigation_urls": sum(
                item["kind"] == "duplicate_navigation_url" for item in duplicates
            ),
            "redirects": len(redirects),
            "markdown_locale_fallbacks": len(markdown_fallbacks),
            "duplicate_records": len(duplicates),
            "total_markdown_bytes": total_markdown_bytes,
            "combined_corpus_bytes": combined_bytes,
        },
        "validation": {
            "expected_unique_local_html_pages": args.expected_pages,
            "discovered_unique_local_html_pages": discovered_page_count,
            "toc_completeness_assertion": discovered_page_count == args.expected_pages,
            "selected_pages": len(pages),
            "downloaded_pages": len(downloaded),
            "download_completeness_assertion": len(downloaded) == len(pages),
            "all_markdown_content_types_valid": all(
                "text/markdown"
                in (page.get("markdown_headers", {}).get("content_type") or "").lower()
                for page in downloaded
            ),
            "all_saved_hashes_match": all(
                hashlib.sha256((output / page["markdown_file"]).read_bytes()).hexdigest()
                == page["markdown_sha256"]
                for page in downloaded
            ),
            "all_saved_byte_counts_match": all(
                (output / page["markdown_file"]).stat().st_size
                == page["markdown_bytes"]
                for page in downloaded
            ),
            "all_pages_are_aws_native_markdown": all(
                page.get("markdown_provenance") == "aws_native_text_markdown"
                and not page.get("html_to_markdown_conversion")
                for page in downloaded
            ),
            "html_derived_markdown_pages": sum(
                bool(page.get("html_to_markdown_conversion")) for page in downloaded
            ),
            "combined_begin_markers": combined_begin_markers,
            "combined_end_markers": combined_end_markers,
            "combined_page_count_assertion": (
                combined_begin_markers
                == combined_end_markers
                == len(downloaded)
            ),
        },
        "source_headers": {
            "start_html": header_subset(start_response.headers),
            "toc_json": header_subset(toc_response.headers),
        },
        "artifacts": {
            "start_html": {
                "file": "start-page.html",
                "bytes": len(start_response.body),
                "sha256": hashlib.sha256(start_response.body).hexdigest(),
            },
            "browser_toc_json": {
                "file": "toc-contents.json",
                "bytes": len(toc_response.body),
                "sha256": hashlib.sha256(toc_response.body).hexdigest(),
            },
            "combined_markdown_corpus": {
                "file": "amazon-connect-administrator-guide.md",
                "bytes": combined_bytes,
                "sha256": combined_sha256,
                "page_begin_markers": combined_begin_markers,
                "page_end_markers": combined_end_markers,
            },
        },
        "navigation_entries": nav_entries,
        "pages": crawled_pages,
        "skipped_navigation_entries": skipped_entries,
        "duplicates": duplicates,
        "redirects": redirects,
        "markdown_locale_fallbacks": markdown_fallbacks,
        "failures": failures,
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (output / "failures.json").write_text(
        json.dumps(failures, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    write_manifest_markdown(
        output / "manifest.md", crawled_pages, nav_entry_count=len(nav_entries)
    )
    report = [
        "# Amazon Connect Administrator Guide crawl report",
        "",
        f"- Generated (UTC): {generated_at}",
        f"- Start page: {args.start_url}",
        f"- Browser TOC: {toc_response.final_url}",
        f"- Navigation entries: {len(nav_entries)}",
        f"- Unique local HTML pages discovered: {discovered_page_count}",
        f"- Completeness invariant: {discovered_page_count}/{args.expected_pages}",
        f"- Unique local HTML pages selected: {len(pages)}",
        f"- Downloaded native Markdown pages: {len(downloaded)}",
        f"- HTML-derived Markdown pages: {manifest['counts']['html_derived_markdown_pages']}",
        f"- Failed pages: {len(failures)}",
        f"- Duplicate navigation URLs: {manifest['counts']['duplicate_navigation_urls']}",
        f"- Skipped/non-local/non-HTML navigation entries: {len(skipped_entries)}",
        f"- Redirects: {len(redirects)}",
        f"- Explicit English-locale Markdown fallbacks: {len(markdown_fallbacks)}",
        f"- Raw Markdown bytes: {total_markdown_bytes}",
        f"- Combined corpus bytes: {combined_bytes}",
        "- Markdown endpoint discovery: each HTML page's AWS-published "
        "`link[rel=alternate][type=text/markdown]` / visible `.md` link",
        "- HTML-to-Markdown conversion: none",
        "",
        "See `manifest.json` for all ordered entries and request metadata, "
        "`manifest.md` for the ordered page table, `nav-tree.md` for hierarchy, "
        "and `failures.json` for any failures.",
        "",
    ]
    (output / "crawl-report.md").write_text("\n".join(report), encoding="utf-8")
    print(
        f"Done: {len(downloaded)}/{len(pages)} pages; {len(failures)} failures; "
        f"{total_markdown_bytes} raw Markdown bytes; {combined_bytes} combined bytes",
        flush=True,
    )
    return 0 if not failures else 2


if __name__ == "__main__":
    sys.exit(main())
