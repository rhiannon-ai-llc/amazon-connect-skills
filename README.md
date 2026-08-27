# Amazon Connect Complete

Amazon Connect Complete is a self-contained plugin for designing, automating, extending, testing, securing, and operating Amazon Connect Customer. It combines an exhaustive snapshot of the two requested AWS documentation navigation trees with implementation evidence from eleven official Amazon Connect and Amazon Chime repositories.

The source snapshot was captured on August 26, 2026 (America/Chicago). Amazon Connect changes continuously; items such as Regions, quotas, pricing, model support, APIs, and previews remain live-verification facts. The bundled Voice ID material is retained for migration and audit only because AWS ended support on May 20, 2026.

## Install

The package ships one skill corpus with a manifest for each harness, so both
agents read the same `skills/` and `references/` trees.

### Claude Code

The repository is its own single-plugin marketplace:

```bash
claude plugin marketplace add /path/to/amazon-connect-complete
claude plugin install amazon-connect-complete@amazon-connect-complete
```

Claude Code discovers all 35 skills from `skills/*/SKILL.md` and activates them
by their `description` frontmatter. Skills appear as
`amazon-connect-complete:<skill-name>`.

Point the marketplace at a Git remote instead of a local path once the package
is hosted:

```bash
claude plugin marketplace add <owner>/<repo>
```

### Codex

Codex reads `.codex-plugin/plugin.json` and the per-skill `agents/openai.yaml`
interface files from the same tree. Cross-skill references in the guidance use
the Codex `$skill-name` invocation syntax; Claude Code resolves the same
references by skill name.

## What is included

- **35 focused skills** with discriminating activation descriptions, practical workflows, non-obvious constraints, and embedded code or configuration samples.
- **1,287 AWS navigation pages**: all 137 Developer Guide pages and all 1,150 Administrator Guide pages exposed by their browser TOCs at snapshot time.
- **Byte-preserved AWS Markdown** for every page. One malformed Administrator Guide link uses the page's working AWS `/en_us/` Markdown endpoint; no HTML-to-Markdown conversion is used.
- **Ordered manifests, nested TOCs, checksums, page-level provenance, combined guide files, and reproducible crawlers.**
- **Repository field guides** covering Streams, the Agent Workspace SDK, ChatJS, TaskJS, customer chat UI, message streaming, Connect RTC/Chime media, Customer Profiles, and the AI Agents Lab.

The corpus is a dated engineering snapshot, not a substitute for checking service availability, quotas, pricing, regional support, or deprecations immediately before a production change.

## Core artifacts

- [Developer Guide combined corpus](references/aws-docs/developer-guide/amazon-connect-developer-guide-combined.md) — 137/137 pages, 448,916 bytes, SHA-256 `a7b01b17282475e8f927bfc61880d6f92f3690087cc62082266a877af33c2cd7`.
- [Developer Guide crawl provenance](references/aws-docs/developer-guide/README.md) and [validation report](references/aws-docs/developer-guide/validation.json).
- [Administrator Guide combined corpus](references/aws-docs/administrator-guide/amazon-connect-administrator-guide.md) — 1,150/1,150 pages, 7,967,114 bytes, SHA-256 `0f238df6fbbc6b6b305703102ee2317eb646ea1b082567bb16e4a93c17e0c3a4`.
- [Administrator Guide crawl report](references/aws-docs/administrator-guide/crawl-report.md) and [validation report](references/aws-docs/administrator-guide/validation-report.json).
- [Complete page-to-skill coverage ledger](references/coverage/COVERAGE.md) — exactly one primary owner for each of 1,287 pages plus cross-domain secondary routes.
- [Repository evidence bundle](references/repositories/README.md) — exact revisions, implemented surfaces, execution planes, security boundaries, modernization warnings, and embedded examples for all eleven repositories.
- [Production public-web chat blueprint](skills/amazon-connect-chatjs/references/production-public-web-chat-blueprint.md) — an end-to-end backend, ChatJS, custom CCP, encrypted recovery, attachment, event, CDK v2, and release pattern produced and refined through the independent forward test.

## Skill map

### Authoring and automation

- `amazon-connect-api-automation`
- `amazon-connect-flow-language`
- `amazon-connect-rules-language`
- `amazon-connect-testing-language`
- `amazon-connect-flows-and-lex`
- `amazon-connect-test-and-simulate`
- `amazon-connect-integrations-and-iac`

### Platform architecture and administration

- `amazon-connect-docs-navigator`
- `amazon-connect-architecture-setup`
- `amazon-connect-instance-and-channels`
- `amazon-connect-routing-and-telephony`
- `amazon-connect-global-resiliency`
- `amazon-connect-networking-and-vdi`
- `amazon-connect-security-and-iam`
- `amazon-connect-metrics-and-events`
- `amazon-connect-data-lake`
- `amazon-connect-agent-operations`

### Agent and customer applications

- `amazon-connect-agent-workspace`
- `amazon-connect-step-by-step-guides`
- `amazon-connect-streams-ccp`
- `amazon-connect-workspace-sdk`
- `amazon-connect-chatjs`
- `amazon-connect-chat-interface`
- `amazon-connect-message-streaming`
- `amazon-connect-taskjs`
- `amazon-connect-rtc-and-chime`
- `amazon-connect-email-sms-messaging`

### AI, analytics, and business applications

- `amazon-connect-ai-agents`
- `amazon-connect-ai-agent-lab`
- `amazon-connect-cases`
- `amazon-connect-conversational-analytics`
- `amazon-connect-customer-profiles`
- `amazon-connect-outbound-campaigns`
- `amazon-connect-workforce-management`
- `amazon-connect-voice-id`

## Source layout

```text
amazon-connect-complete/
|-- .claude-plugin/
|   |-- plugin.json          # Claude Code plugin manifest
|   `-- marketplace.json     # self-hosted single-plugin marketplace
|-- .codex-plugin/plugin.json
|-- skills/<skill>/
|   |-- SKILL.md
|   |-- agents/openai.yaml
|   `-- references/
|-- references/
|   |-- aws-docs/
|   |   |-- developer-guide/
|   |   `-- administrator-guide/
|   |-- coverage/
|   `-- repositories/
`-- scripts/
```

Start with `amazon-connect-docs-navigator` when a request spans multiple domains. Use a domain skill directly when the task is already specific. Each skill tells the agent which focused references to load; the large combined corpora remain searchable without being injected wholesale into context.

## Refresh and validation

The bundled crawlers discover the browser TOC from the start page, traverse it in order, inspect every HTML page for its AWS-published `text/markdown` alternate, and validate page counts and hashes. Run the plugin validation scripts after refreshing a corpus or editing a skill. A refresh changes evidence, so review deprecations and routing before accepting generated skill updates.

```bash
python3 scripts/build_coverage_map.py
python3 scripts/route_query.py 'StartChatContact|persistent chat'
python3 scripts/validate_package.py
claude plugin validate . --strict
claude plugin validate skills --strict
```

The package validator checks all 35 entrypoints, UI prompts, 1,287 page hashes, complete primary routing, local authored links, the recorded locale fallback, required artifacts, and strict JSON/Python examples. It also checks that the Claude and Codex manifests agree on name, version, and description, that the marketplace entry self-hosts the plugin, and that every skill is discoverable by Claude Code. The standard plugin and per-skill validators should also be run before release.

This package does not deploy resources, alter an Amazon Connect instance, or imply authorization to do so. Production mutations still require explicit credentials, target identifiers, region/account confirmation, and the normal change-control boundary.
