#!/usr/bin/env python3
"""Validate the plugin, the two AWS corpora, skill routing, and authored links."""

from __future__ import annotations

import hashlib
import json
import re
import sys
import ast
from pathlib import Path


EXPECTED_SKILLS = 35
EXPECTED_GUIDE_PAGES = {"developer-guide": 137, "administrator-guide": 1150}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path, errors: list[str]) -> dict:
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except Exception as error:  # validation should aggregate failures
        errors.append(f"Cannot parse {path}: {error}")
        return {}


def validate_page(path: Path, expected_bytes: int, expected_hash: str, errors: list[str]) -> None:
    if not path.is_file():
        errors.append(f"Missing page: {path}")
        return
    actual_bytes = path.stat().st_size
    if actual_bytes != expected_bytes:
        errors.append(f"Byte mismatch for {path}: {actual_bytes} != {expected_bytes}")
    actual_hash = sha256(path)
    if actual_hash != expected_hash:
        errors.append(f"SHA-256 mismatch for {path}: {actual_hash} != {expected_hash}")


def validate_corpora(root: Path, errors: list[str]) -> None:
    dev_root = root / "references/aws-docs/developer-guide"
    dev = load_json(dev_root / "manifest.json", errors)
    dev_entries = [entry for entry in dev.get("entries", []) if entry.get("success")]
    if len(dev_entries) != EXPECTED_GUIDE_PAGES["developer-guide"]:
        errors.append(f"Developer page count is {len(dev_entries)}, expected 137")
    for entry in dev_entries:
        validate_page(
            dev_root / entry["local_markdown_path"],
            entry["markdown_bytes"],
            entry["markdown_sha256"],
            errors,
        )

    admin_root = root / "references/aws-docs/administrator-guide"
    admin = load_json(admin_root / "manifest.json", errors)
    admin_pages = [page for page in admin.get("pages", []) if page.get("status") == "downloaded"]
    if len(admin_pages) != EXPECTED_GUIDE_PAGES["administrator-guide"]:
        errors.append(f"Administrator page count is {len(admin_pages)}, expected 1150")
    for page in admin_pages:
        if page.get("markdown_provenance") != "aws_native_text_markdown":
            errors.append(f"Non-native Markdown provenance at admin page {page.get('page_index')}")
        validate_page(
            admin_root / page["markdown_file"],
            page["markdown_bytes"],
            page["markdown_sha256"],
            errors,
        )

    fallback_pages = [page for page in admin_pages if page.get("markdown_fallback_used")]
    if len(fallback_pages) != 1 or fallback_pages[0].get("page_index") != 832:
        errors.append("Expected exactly the recorded page-832 `/en_us/` Markdown fallback")

    expected_artifacts = (
        dev_root / "amazon-connect-developer-guide-combined.md",
        dev_root / "validation.json",
        dev_root / "toc-tree.md",
        admin_root / "amazon-connect-administrator-guide.md",
        admin_root / "validation-report.json",
        admin_root / "nav-tree.md",
        admin_root / "anomalies/0832-mapping-shopify-objects-source.html",
    )
    for artifact in expected_artifacts:
        if not artifact.is_file():
            errors.append(f"Missing corpus artifact: {artifact}")


def frontmatter_name(text: str) -> str | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end < 0:
        return None
    match = re.search(r"(?m)^name:\s*['\"]?([^'\"\n]+)", text[4:end])
    return match.group(1).strip() if match else None


def validate_skills(root: Path, errors: list[str]) -> set[str]:
    skill_root = root / "skills"
    skills = sorted(path for path in skill_root.iterdir() if path.is_dir())
    if len(skills) != EXPECTED_SKILLS:
        errors.append(f"Skill count is {len(skills)}, expected {EXPECTED_SKILLS}")
    names: set[str] = set()
    for skill in skills:
        entrypoint = skill / "SKILL.md"
        ui = skill / "agents/openai.yaml"
        source_map = skill / "references/source-map.md"
        if not entrypoint.is_file():
            errors.append(f"Missing SKILL.md: {skill}")
            continue
        text = entrypoint.read_text(encoding="utf-8")
        name = frontmatter_name(text)
        if name != skill.name:
            errors.append(f"Skill name mismatch: {skill.name} has {name!r}")
        names.add(skill.name)
        if "[TODO:" in text or "TODO" in text:
            errors.append(f"Unfinished TODO in {entrypoint}")
        if len(text.splitlines()) < 20:
            errors.append(f"Skill entrypoint is unexpectedly thin: {entrypoint}")
        if not ui.is_file():
            errors.append(f"Missing agents/openai.yaml: {skill}")
        else:
            ui_text = ui.read_text(encoding="utf-8")
            if "default_prompt:" not in ui_text:
                errors.append(f"Missing default_prompt in {ui}")
            if f"${skill.name}" not in ui_text:
                errors.append(f"default_prompt does not invoke ${skill.name}: {ui}")
        if not source_map.is_file():
            errors.append(f"Missing generated source map: {source_map}")
    return names


def validate_coverage(root: Path, skill_names: set[str], errors: list[str]) -> None:
    coverage = load_json(root / "references/coverage/coverage-map.json", errors)
    pages = coverage.get("pages", [])
    expected_total = sum(EXPECTED_GUIDE_PAGES.values())
    if len(pages) != expected_total:
        errors.append(f"Coverage contains {len(pages)} pages, expected {expected_total}")
    seen = set()
    counts = {guide: 0 for guide in EXPECTED_GUIDE_PAGES}
    for page in pages:
        key = (page.get("guide"), page.get("page_index"))
        if key in seen:
            errors.append(f"Duplicate coverage key: {key}")
        seen.add(key)
        guide = page.get("guide")
        if guide in counts:
            counts[guide] += 1
        primary = page.get("primary_skill")
        if primary not in skill_names:
            errors.append(f"Unknown primary skill {primary!r} for {key}")
        for secondary in page.get("secondary_skills", []):
            if secondary not in skill_names:
                errors.append(f"Unknown secondary skill {secondary!r} for {key}")
        local = root / page.get("local_path", "")
        if not local.is_file():
            errors.append(f"Coverage points to missing page: {local}")
    if counts != EXPECTED_GUIDE_PAGES:
        errors.append(f"Coverage guide counts mismatch: {counts}")


LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
JSON_FENCE_RE = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)
PYTHON_FENCE_RE = re.compile(r"```python\s*\n(.*?)\n```", re.DOTALL)


def authored_markdown(root: Path) -> list[Path]:
    paths = [root / "README.md", root / "references/coverage/COVERAGE.md"]
    paths.extend((root / "skills").glob("*/SKILL.md"))
    paths.extend((root / "skills").glob("*/references/*.md"))
    paths.extend((root / "references/repositories").glob("*.md"))
    return [path for path in paths if path.is_file()]


def validate_authored_links(root: Path, errors: list[str]) -> None:
    for path in authored_markdown(root):
        text = path.read_text(encoding="utf-8")
        for raw_target in LINK_RE.findall(text):
            target = raw_target.strip().split("#", 1)[0]
            if not target or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                continue
            target = target.strip("<>")
            resolved = (path.parent / target).resolve()
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                errors.append(f"Authored link escapes plugin root in {path}: {raw_target}")
                continue
            if not resolved.exists():
                errors.append(f"Broken authored link in {path}: {raw_target}")


def validate_authored_code_examples(root: Path, errors: list[str]) -> None:
    json_count = 0
    python_count = 0
    for path in authored_markdown(root):
        text = path.read_text(encoding="utf-8")
        for index, match in enumerate(JSON_FENCE_RE.finditer(text), start=1):
            json_count += 1
            try:
                json.loads(match.group(1))
            except json.JSONDecodeError as error:
                errors.append(f"Invalid JSON fence {index} in {path}: {error}")
        for index, match in enumerate(PYTHON_FENCE_RE.finditer(text), start=1):
            python_count += 1
            try:
                ast.parse(match.group(1))
            except SyntaxError as error:
                errors.append(f"Invalid Python fence {index} in {path}: {error}")
    if json_count == 0:
        errors.append("No strict JSON examples found in authored guidance")
    if python_count == 0:
        errors.append("No Python examples found in authored guidance")


def validate_scripts(root: Path, errors: list[str]) -> None:
    for relative in (
        "scripts/build_coverage_map.py",
        "scripts/route_query.py",
        "scripts/validate_package.py",
        "references/aws-docs/developer-guide/crawl_devguide.py",
        "references/aws-docs/administrator-guide/crawl_adminguide.py",
    ):
        path = root / relative
        if not path.is_file():
            errors.append(f"Missing package script: {path}")
            continue
        try:
            ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError as error:
            errors.append(f"Invalid Python script {path}: {error}")


def validate_claude_package(root: Path, skill_names: set[str], errors: list[str]) -> None:
    """Validate the Claude Code plugin manifest and the self-hosted marketplace."""
    codex = load_json(root / ".codex-plugin/plugin.json", errors)
    plugin = load_json(root / ".claude-plugin/plugin.json", errors)
    market = load_json(root / ".claude-plugin/marketplace.json", errors)
    if not plugin or not market:
        return

    name = plugin.get("name")
    if codex and name != codex.get("name"):
        errors.append(
            f"Claude plugin name {name!r} does not match Codex name {codex.get('name')!r}"
        )
    if codex and plugin.get("version") != codex.get("version"):
        errors.append("Claude and Codex manifests disagree on version")
    if codex and plugin.get("description") != codex.get("description"):
        errors.append("Claude and Codex manifests disagree on description")
    if plugin.get("skills") != "./skills/":
        errors.append(".claude-plugin/plugin.json must expose ./skills/")

    entries = market.get("plugins")
    if not isinstance(entries, list) or len(entries) != 1:
        errors.append("marketplace.json must list exactly one plugin entry")
        return
    entry = entries[0]
    if entry.get("name") != name:
        errors.append(
            f"Marketplace entry {entry.get('name')!r} does not match plugin {name!r}"
        )
    if entry.get("source") != "./":
        errors.append("Marketplace entry must self-host the plugin with source './'")
    if entry.get("version") != plugin.get("version"):
        errors.append("Marketplace entry and plugin manifest disagree on version")
    if not market.get("owner", {}).get("name"):
        errors.append("marketplace.json requires an owner.name")

    # Claude discovers skills by directory; every Codex skill must be visible.
    discovered = {
        path.name
        for path in (root / "skills").iterdir()
        if path.is_dir() and (path / "SKILL.md").is_file()
    }
    missing = skill_names - discovered
    if missing:
        errors.append(f"Skills not discoverable by Claude: {sorted(missing)}")


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    errors: list[str] = []
    manifest = load_json(root / ".codex-plugin/plugin.json", errors)
    if manifest.get("name") != root.name:
        errors.append(f"Plugin name {manifest.get('name')!r} does not match {root.name!r}")
    if manifest.get("skills") != "./skills/":
        errors.append("plugin.json must expose ./skills/")

    skill_names = validate_skills(root, errors)
    validate_corpora(root, errors)
    validate_coverage(root, skill_names, errors)
    validate_authored_links(root, errors)
    validate_authored_code_examples(root, errors)
    validate_scripts(root, errors)
    validate_claude_package(root, skill_names, errors)

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"Validation failed with {len(errors)} error(s)", file=sys.stderr)
        return 1
    print(
        f"Validated {len(skill_names)} skills and {sum(EXPECTED_GUIDE_PAGES.values())} AWS pages"
        " for the Codex and Claude packages"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
