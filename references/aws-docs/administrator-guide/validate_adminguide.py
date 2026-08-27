#!/usr/bin/env python3
"""Independently validate an Amazon Connect Administrator Guide crawl."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "crawl_dir", nargs="?", type=Path, default=Path(__file__).resolve().parent
    )
    parser.add_argument("--expected-pages", type=int, default=1150)
    return parser.parse_args()


def validate_combined(
    combined: bytes,
    pages: list[dict[str, Any]],
    crawl_dir: Path,
    errors: list[str],
) -> int:
    cursor = 0
    validated = 0
    for page in pages:
        index = page["page_index"]
        begin = f"<!-- BEGIN AWS PAGE {index:04d}\n".encode()
        begin_at = combined.find(begin, cursor)
        if begin_at < 0:
            errors.append(f"combined corpus is missing begin marker for page {index}")
            continue
        metadata_end = combined.find(b"-->\n\n", begin_at + len(begin))
        if metadata_end < 0:
            errors.append(f"combined corpus metadata is unterminated for page {index}")
            continue
        body_start = metadata_end + len(b"-->\n\n")
        end = f"\n<!-- END AWS PAGE {index:04d} -->".encode()
        end_at = combined.find(end, body_start)
        if end_at < 0:
            errors.append(f"combined corpus is missing end marker for page {index}")
            continue
        actual_body = combined[body_start:end_at]
        raw_body = (crawl_dir / page["markdown_file"]).read_bytes()
        expected_body = raw_body if raw_body.endswith(b"\n") else raw_body + b"\n"
        if actual_body != expected_body:
            errors.append(f"combined body differs from standalone raw page {index}")
        else:
            validated += 1
        cursor = end_at + len(end)
    return validated


def main() -> int:
    args = parse_args()
    crawl_dir = args.crawl_dir.resolve()
    manifest_path = crawl_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    pages = manifest["pages"]
    nav_entries = manifest["navigation_entries"]
    errors: list[str] = []

    require(len(pages) == args.expected_pages, "unexpected page count", errors)
    require(
        [page["page_index"] for page in pages]
        == list(range(1, args.expected_pages + 1)),
        "page indexes are not consecutive and ordered",
        errors,
    )
    require(
        [entry["nav_index"] for entry in nav_entries]
        == list(range(1, len(nav_entries) + 1)),
        "navigation indexes are not consecutive and ordered",
        errors,
    )
    for entry in nav_entries:
        require(
            len(entry["breadcrumb"]) == entry["depth"] + 1,
            f"navigation breadcrumb/depth mismatch at {entry['nav_index']}",
            errors,
        )

    expected_files: set[str] = set()
    total_raw_bytes = 0
    verified_page_files = 0
    for page in pages:
        index = page["page_index"]
        require(page.get("status") == "downloaded", f"page {index} not downloaded", errors)
        require(
            page.get("markdown_provenance") == "aws_native_text_markdown",
            f"page {index} is not marked AWS-native Markdown",
            errors,
        )
        require(
            page.get("html_to_markdown_conversion") is False,
            f"page {index} was converted from HTML",
            errors,
        )
        require(
            "text/markdown"
            in (page.get("markdown_headers", {}).get("content_type") or "").lower(),
            f"page {index} did not have a text/markdown response",
            errors,
        )
        relative = page.get("markdown_file")
        if not relative:
            errors.append(f"page {index} has no standalone Markdown file")
            continue
        expected_files.add(relative)
        path = crawl_dir / relative
        if not path.is_file():
            errors.append(f"page {index} file is missing: {relative}")
            continue
        size = path.stat().st_size
        digest = sha256(path)
        require(size == page["markdown_bytes"], f"page {index} byte mismatch", errors)
        require(digest == page["markdown_sha256"], f"page {index} hash mismatch", errors)
        total_raw_bytes += size
        verified_page_files += 1

    actual_files = {
        path.relative_to(crawl_dir).as_posix()
        for path in (crawl_dir / "pages").glob("*.md")
    }
    require(actual_files == expected_files, "pages/ file set differs from manifest", errors)
    require(
        total_raw_bytes == manifest["counts"]["total_markdown_bytes"],
        "total raw Markdown byte count differs from manifest",
        errors,
    )

    combined_meta = manifest["artifacts"]["combined_markdown_corpus"]
    combined_path = crawl_dir / combined_meta["file"]
    combined = combined_path.read_bytes()
    require(len(combined) == combined_meta["bytes"], "combined byte mismatch", errors)
    require(sha256(combined_path) == combined_meta["sha256"], "combined hash mismatch", errors)
    combined_pages_verified = validate_combined(combined, pages, crawl_dir, errors)

    anomaly_files_verified = 0
    for fallback in manifest["markdown_locale_fallbacks"]:
        evidence = crawl_dir / fallback["raw_html_evidence_file"]
        require(evidence.is_file(), f"missing fallback evidence {evidence}", errors)
        if evidence.is_file():
            require(
                evidence.stat().st_size == fallback["raw_html_evidence_bytes"],
                f"fallback HTML byte mismatch for page {fallback['page_index']}",
                errors,
            )
            require(
                sha256(evidence) == fallback["raw_html_evidence_sha256"],
                f"fallback HTML hash mismatch for page {fallback['page_index']}",
                errors,
            )
            anomaly_files_verified += 1

    require(not manifest["failures"], "manifest contains crawl failures", errors)
    require(
        manifest["counts"]["html_derived_markdown_pages"] == 0,
        "manifest contains HTML-derived Markdown",
        errors,
    )
    require(
        manifest["counts"]["aws_native_markdown_pages"] == args.expected_pages,
        "not all pages are AWS-native Markdown",
        errors,
    )

    report = {
        "validated_at": datetime.now(timezone.utc).isoformat(),
        "manifest": "manifest.json",
        "expected_pages": args.expected_pages,
        "navigation_entries": len(nav_entries),
        "page_records": len(pages),
        "standalone_page_files_verified": verified_page_files,
        "combined_page_bodies_verified_byte_for_byte": combined_pages_verified,
        "raw_markdown_bytes_verified": total_raw_bytes,
        "combined_bytes_verified": len(combined),
        "combined_sha256_verified": sha256(combined_path),
        "anomaly_evidence_files_verified": anomaly_files_verified,
        "recorded_redirects": len(manifest["redirects"]),
        "recorded_locale_fallbacks": len(manifest["markdown_locale_fallbacks"]),
        "recorded_duplicate_groups": len(manifest["duplicates"]),
        "html_derived_markdown_pages": manifest["counts"][
            "html_derived_markdown_pages"
        ],
        "errors": errors,
        "valid": not errors,
    }
    (crawl_dir / "validation-report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
