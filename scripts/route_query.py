#!/usr/bin/env python3
"""Query the generated Amazon Connect page-to-skill coverage map."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Find bundled AWS pages and their primary/secondary Connect skills."
    )
    parser.add_argument("query", help="Case-insensitive regular expression")
    parser.add_argument(
        "--guide",
        choices=("developer-guide", "administrator-guide"),
        help="Restrict results to one guide",
    )
    parser.add_argument(
        "--skill",
        help="Restrict to pages owned or secondarily routed to this skill",
    )
    parser.add_argument("--limit", type=int, default=50, help="Maximum matches (default: 50)")
    parser.add_argument("--json", action="store_true", help="Emit a JSON array instead of TSV")
    parser.add_argument(
        "--coverage-map",
        type=Path,
        default=Path(__file__).resolve().parent.parent
        / "references/coverage/coverage-map.json",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.limit < 1:
        raise SystemExit("--limit must be positive")
    try:
        pattern = re.compile(args.query, re.IGNORECASE)
    except re.error as error:
        raise SystemExit(f"invalid query expression: {error}") from error

    with args.coverage_map.open("r", encoding="utf-8") as handle:
        coverage = json.load(handle)

    matches = []
    for page in coverage["pages"]:
        if args.guide and page["guide"] != args.guide:
            continue
        routed = [page["primary_skill"], *page.get("secondary_skills", [])]
        if args.skill and args.skill not in routed:
            continue
        searchable = "\n".join(
            [
                page["title"],
                " > ".join(page["breadcrumb"]),
                page["local_path"],
                page["source_url"],
                *routed,
            ]
        )
        if not pattern.search(searchable):
            continue
        matches.append(
            {
                "guide": page["guide"],
                "page_index": page["page_index"],
                "breadcrumb": " > ".join(page["breadcrumb"]),
                "primary_skill": page["primary_skill"],
                "secondary_skills": page.get("secondary_skills", []),
                "local_path": page["local_path"],
                "source_url": page["source_url"],
            }
        )
        if len(matches) >= args.limit:
            break

    if args.json:
        json.dump(matches, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        for page in matches:
            print(
                "\t".join(
                    [
                        page["guide"],
                        str(page["page_index"]),
                        page["primary_skill"],
                        ",".join(page["secondary_skills"]),
                        page["breadcrumb"],
                        page["local_path"],
                    ]
                )
            )
    return 0 if matches else 1


if __name__ == "__main__":
    raise SystemExit(main())
