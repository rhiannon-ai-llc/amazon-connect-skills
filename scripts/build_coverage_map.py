#!/usr/bin/env python3
"""Build deterministic page-to-skill routing for the bundled AWS snapshots."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path


DEV_PRIMARY = {
    "What is the Amazon Connect Customer Developer Guide?": "amazon-connect-docs-navigator",
    "Programming with the Connect Customer APIs": "amazon-connect-api-automation",
    "Connect Customer actions by resource": "amazon-connect-api-automation",
    "Flow language": "amazon-connect-flow-language",
    "Rules Function language": "amazon-connect-rules-language",
    "Testing language": "amazon-connect-testing-language",
    "Document history": "amazon-connect-docs-navigator",
}

ADMIN_PRIMARY = {
    "What is Connect Customer?": "amazon-connect-architecture-setup",
    "Get started": "amazon-connect-architecture-setup",
    "Set up your contact center": "amazon-connect-instance-and-channels",
    "Set up Connect Customer Global Resiliency": "amazon-connect-global-resiliency",
    "Set up your network": "amazon-connect-networking-and-vdi",
    "Create flows": "amazon-connect-flows-and-lex",
    "Test and Simulate": "amazon-connect-test-and-simulate",
    "Metrics, dashboards, and insights": "amazon-connect-metrics-and-events",
    "Set up workspaces for your business users": "amazon-connect-agent-workspace",
    "Agent workspace": "amazon-connect-agent-workspace",
    "Step-by-step Guides": "amazon-connect-step-by-step-guides",
    "AI agents": "amazon-connect-ai-agents",
    "Cases": "amazon-connect-cases",
    "Conversational analytics": "amazon-connect-conversational-analytics",
    "Customer Profiles": "amazon-connect-customer-profiles",
    "Outbound campaigns": "amazon-connect-outbound-campaigns",
    "Forecasting & agent scheduling": "amazon-connect-workforce-management",
    "Voice ID": "amazon-connect-voice-id",
    "Data lake": "amazon-connect-data-lake",
    "Security": "amazon-connect-security-and-iam",
    "Agent training guide": "amazon-connect-agent-operations",
    "Troubleshooting": "amazon-connect-agent-operations",
    "New sign-in experience": "amazon-connect-agent-operations",
    "Release notes": "amazon-connect-docs-navigator",
    "Document history": "amazon-connect-docs-navigator",
}

# Secondary routing is intentionally broad. Primary routing proves complete ownership;
# secondary routing makes cross-cutting pages discoverable from implementation skills.
SECONDARY_RULES = {
    "amazon-connect-api-automation": r"\bapi\b|sdk|programmatic|action by resource",
    "amazon-connect-routing-and-telephony": r"queue|routing|phone|telephony|outbound call|callback|quick connect|hours of operation|prompt",
    "amazon-connect-email-sms-messaging": r"email|sms|whatsapp|apple messages|messaging|push notification",
    "amazon-connect-streams-ccp": r"\bccp\b|streams api|contact control panel",
    "amazon-connect-workspace-sdk": r"agent workspace|third-party application|3p app|workspace application",
    "amazon-connect-chatjs": r"startchatcontact|participant service|persistent chat|multi-party chat|chat api",
    "amazon-connect-chat-interface": r"chat widget|communications widget|chat user interface|web and mobile messaging",
    "amazon-connect-message-streaming": r"message streaming|real-time message|sns payload",
    "amazon-connect-taskjs": r"\btask\b|tasks",
    "amazon-connect-rtc-and-chime": r"webrtc|\brtc\b|audio|video calling|media streaming|screen recording",
    "amazon-connect-integrations-and-iac": r"lambda|eventbridge|kinesis|s3|appflow|integration|cloudformation|infrastructure as code|resource integration",
    "amazon-connect-security-and-iam": r"security|permission|iam|encryption|kms|compliance|access control|saml|identity",
    "amazon-connect-metrics-and-events": r"metric|dashboard|report|event stream|contact record|cloudwatch|cloudtrail",
    "amazon-connect-data-lake": r"data lake|analytics dataset|athena|resource link table",
    "amazon-connect-ai-agents": r"ai agent|agentic|q in connect|wisdom|knowledge base|mcp server|generative ai",
    "amazon-connect-conversational-analytics": r"contact lens|conversational analytics|evaluation|recording|redaction|transcript",
    "amazon-connect-customer-profiles": r"customer profile|identity resolution|calculated attribute|profile explorer|object type mapping",
    "amazon-connect-cases": r"\bcase\b|cases|sla breach",
    "amazon-connect-outbound-campaigns": r"campaign|putdialrequestbatch|dial request",
    "amazon-connect-workforce-management": r"forecast|capacity plan|schedule|time off|overtime|adherence",
    "amazon-connect-global-resiliency": r"global resiliency|traffic distribution|replica|cross-region",
    "amazon-connect-networking-and-vdi": r"network|vdi|citrix|workspaces|firewall|allowlist|latency",
    "amazon-connect-flows-and-lex": r"flow block|contact flow|flow module|lex|bot|contact attribute",
    "amazon-connect-test-and-simulate": r"test and simulate|simulation|test case|flow test",
    "amazon-connect-step-by-step-guides": r"step-by-step guide|ui builder|managed view|view resource",
}


def parse_args() -> argparse.Namespace:
    script = Path(__file__).resolve()
    plugin_root = script.parent.parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--plugin-root", type=Path, default=plugin_root)
    parser.add_argument("--developer-manifest", type=Path)
    parser.add_argument("--administrator-manifest", type=Path)
    return parser.parse_args()


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def normalize_dev(entry: dict) -> dict:
    ancestors = entry.get("ancestor_titles") or []
    top = ancestors[0] if ancestors else entry["title"]
    breadcrumb = [*ancestors, entry["title"]]
    return {
        "guide": "developer-guide",
        "page_index": entry["page_index"],
        "nav_index": entry["nav_index"],
        "depth": entry["depth"],
        "top_section": top,
        "breadcrumb": breadcrumb,
        "title": entry["title"],
        "source_url": entry["markdown_url"],
        "local_path": f"references/aws-docs/developer-guide/{entry['local_markdown_path']}",
        "sha256": entry["markdown_sha256"],
        "bytes": entry["markdown_bytes"],
    }


def normalize_admin(page: dict) -> dict:
    breadcrumb = page["breadcrumb"]
    return {
        "guide": "administrator-guide",
        "page_index": page["page_index"],
        "nav_index": page["first_nav_index"],
        "depth": page["depth"],
        "top_section": breadcrumb[0],
        "breadcrumb": breadcrumb,
        "title": page["title"],
        "source_url": page["markdown_fetch_url"],
        "advertised_source_url": page["markdown_url"],
        "local_path": f"references/aws-docs/administrator-guide/{page['markdown_file']}",
        "sha256": page["markdown_sha256"],
        "bytes": page["markdown_bytes"],
        "locale_fallback": bool(page.get("markdown_fallback_used")),
    }


def secondary_skills(page: dict, primary: str) -> list[str]:
    haystack = " / ".join(
        [
            *page["breadcrumb"],
            page.get("source_url", ""),
            page.get("advertised_source_url", ""),
        ]
    ).lower()
    return sorted(
        skill
        for skill, pattern in SECONDARY_RULES.items()
        if skill != primary and re.search(pattern, haystack, re.IGNORECASE)
    )


def render_source_map(skill: str, primary_pages: list[dict], secondary_pages: list[dict]) -> str:
    lines = [
        f"# AWS source map for `{skill}`",
        "",
        "Generated by `scripts/build_coverage_map.py`. Primary entries are the complete ownership boundary; secondary entries are cross-cutting search routes.",
        "",
        f"- Primary pages: {len(primary_pages)}",
        f"- Secondary pages: {len(secondary_pages)}",
        "",
    ]
    for heading, pages in (("Primary pages", primary_pages), ("Secondary pages", secondary_pages)):
        lines.extend([f"## {heading}", ""])
        if not pages:
            lines.extend(["None in the two AWS navigation snapshots. Use this skill's repository references.", ""])
            continue
        for page in pages:
            breadcrumb = " > ".join(page["breadcrumb"])
            fallback = " (explicit `/en_us/` fallback)" if page.get("locale_fallback") else ""
            lines.append(
                f"- [{breadcrumb}](../../../{page['local_path']}) — [{page['guide']} source]({page['source_url']}){fallback}"
            )
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    plugin_root = args.plugin_root.resolve()
    developer_manifest = args.developer_manifest or (
        plugin_root / "references/aws-docs/developer-guide/manifest.json"
    )
    administrator_manifest = args.administrator_manifest or (
        plugin_root / "references/aws-docs/administrator-guide/manifest.json"
    )

    dev = load_json(developer_manifest)
    admin = load_json(administrator_manifest)
    pages = [normalize_dev(entry) for entry in dev["entries"] if entry.get("success")]
    pages.extend(normalize_admin(page) for page in admin["pages"] if page.get("status") == "downloaded")

    skill_dirs = {
        path.name for path in (plugin_root / "skills").iterdir() if (path / "SKILL.md").is_file()
    }
    records: list[dict] = []
    for page in pages:
        primary_map = DEV_PRIMARY if page["guide"] == "developer-guide" else ADMIN_PRIMARY
        try:
            primary = primary_map[page["top_section"]]
        except KeyError as error:
            raise SystemExit(f"Unmapped top-level section: {page['guide']} / {page['top_section']}") from error
        if primary not in skill_dirs:
            raise SystemExit(f"Mapped skill directory is missing: {primary}")
        record = {
            **page,
            "primary_skill": primary,
            "secondary_skills": secondary_skills(page, primary),
        }
        missing = set(record["secondary_skills"]) - skill_dirs
        if missing:
            raise SystemExit(f"Secondary skill directories are missing: {sorted(missing)}")
        records.append(record)

    expected = {"developer-guide": 137, "administrator-guide": 1150}
    observed = Counter(record["guide"] for record in records)
    if dict(observed) != expected:
        raise SystemExit(f"Coverage mismatch: expected {expected}, observed {dict(observed)}")

    coverage_dir = plugin_root / "references/coverage"
    coverage_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "expected_pages": expected,
        "covered_pages": dict(observed),
        "all_pages_have_primary_skill": True,
        "pages": records,
    }
    (coverage_dir / "coverage-map.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    primary_counts = Counter(record["primary_skill"] for record in records)
    secondary_counts = Counter(
        skill for record in records for skill in record["secondary_skills"]
    )
    markdown = [
        "# Amazon Connect source coverage",
        "",
        "Every page in both requested AWS left-navigation snapshots has exactly one primary skill owner. Cross-cutting pages may have additional secondary routes.",
        "",
        f"- Developer Guide: {observed['developer-guide']}/137",
        f"- Administrator Guide: {observed['administrator-guide']}/1150",
        f"- Total: {len(records)}/1287",
        "",
        "## Skill counts",
        "",
        "| Skill | Primary | Secondary |",
        "|---|---:|---:|",
    ]
    for skill in sorted(skill_dirs):
        markdown.append(f"| `{skill}` | {primary_counts[skill]} | {secondary_counts[skill]} |")
    markdown.extend(["", "## Page ledger", "", "| Guide | Index | Primary skill | Breadcrumb |", "|---|---:|---|---|"])
    for record in records:
        breadcrumb = " &gt; ".join(record["breadcrumb"]).replace("|", "\\|")
        markdown.append(
            f"| {record['guide']} | {record['page_index']} | `{record['primary_skill']}` | "
            f"[{breadcrumb}](../aws-docs/{record['guide']}/{record['local_path'].split('/', 3)[-1]}) |"
        )
    (coverage_dir / "COVERAGE.md").write_text("\n".join(markdown) + "\n", encoding="utf-8")

    primary_by_skill: dict[str, list[dict]] = defaultdict(list)
    secondary_by_skill: dict[str, list[dict]] = defaultdict(list)
    for record in records:
        primary_by_skill[record["primary_skill"]].append(record)
        for skill in record["secondary_skills"]:
            secondary_by_skill[skill].append(record)
    for skill in skill_dirs:
        destination = plugin_root / "skills" / skill / "references" / "source-map.md"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            render_source_map(skill, primary_by_skill[skill], secondary_by_skill[skill]),
            encoding="utf-8",
        )

    print(f"Covered {len(records)} pages across {len(skill_dirs)} skills")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
