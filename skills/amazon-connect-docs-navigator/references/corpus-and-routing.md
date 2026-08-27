# Corpus and routing guide

## Snapshot inventory

| Corpus | Browser-TOC pages | Raw AWS Markdown | Combined file |
|---|---:|---:|---|
| Developer Guide | 137 | 137 | `references/aws-docs/developer-guide/amazon-connect-developer-guide-combined.md` |
| Administrator Guide | 1,150 | 1,150 | `references/aws-docs/administrator-guide/amazon-connect-administrator-guide.md` |

Both crawls start from the requested HTML page, read `meta[name=tocs]`, recursively preserve the left-navigation order, fetch every HTML page, and follow that page's published `text/markdown` alternate. Page bodies under `pages/` are byte-preserved AWS responses. Combined files add source-boundary comments and are therefore generated artifacts.

The Administrator Guide has two recorded anomalies:

- Nav page 832 advertises a broken default-locale Markdown URL. The crawler uses the same page's working AWS `/en_us/` `text/markdown` endpoint and retains the source HTML as evidence.
- `ag-cp-search.html` redirects to `ag-cp-select.html`, so two nav positions have identical content. Both positions remain in the nav-complete combined file.

## Efficient search

Run searches from the plugin root. Use exact service/API tokens before broad prose:

```bash
rg -n -i 'StartChatContact|ListRealtimeContactAnalysisSegmentsV2' references/aws-docs/*/pages
rg -n -i 'traffic distribution|global resiliency' references/aws-docs/administrator-guide/pages
rg -n '"Type": "InvokeLambdaFunction"|UpdateContactAttributes' references/aws-docs/developer-guide/pages
rg -n -i 'HTTP 429|throttl|eventual consistency' references/aws-docs/developer-guide/pages
```

Search the machine-readable manifests when ordering and hierarchy matter:

```bash
jq -r '.pages[] | select(.breadcrumb | join(" ") | test("Customer Profiles"; "i")) | [.page_index, (.breadcrumb | join(" > ")), .markdown_file] | @tsv' references/aws-docs/administrator-guide/manifest.json
jq -r '.entries[] | select(.success) | [.nav_path, (.ancestor_titles + [.title] | join(" > ")), .local_markdown_path] | @tsv' references/aws-docs/developer-guide/manifest.json
```

Use `references/coverage/coverage-map.json` to find primary and secondary skill owners without fuzzy routing:

```bash
jq -r '.pages[] | select((.breadcrumb | join(" ")) | test("screen recording"; "i")) | [.primary_skill, (.secondary_skills | join(",")), .local_path] | @tsv' references/coverage/coverage-map.json
```

Or use the bundled router, which searches only the coverage ledger and reports both owning and cross-cutting skills:

```bash
python3 scripts/route_query.py 'persistent chat|StartChatContact'
python3 scripts/route_query.py 'recording ingestion' --guide administrator-guide --json
python3 scripts/route_query.py 'WebRTC' --skill amazon-connect-rtc-and-chime
```

The router returns exit code 1 when nothing matches, rejects invalid regular expressions, and never scans unrelated skill prose or sibling repositories.

## Source precedence

1. The user's actual environment, code, logs, and deployed configuration.
2. Live AWS service/API results for current, volatile facts.
3. Bundled AWS-native Markdown for service semantics and configuration.
4. Bundled official-repository evidence for concrete client behavior and samples.
5. Original field-guide synthesis for workflow and decision support.

When sources disagree, report the conflict and prefer the more direct/current evidence. Do not silently reconcile incompatible API generations.

## Domain router

| Request | Primary skill |
|---|---|
| SDK throttling, eventual consistency, resource operations | `amazon-connect-api-automation` |
| Imported/exported contact-flow JSON | `amazon-connect-flow-language` |
| Rules conditions and event functions | `amazon-connect-rules-language` |
| Developer flow-testing schema | `amazon-connect-testing-language` |
| Console flow design, Lex, Lambda, prompts, attributes | `amazon-connect-flows-and-lex` |
| Instance, users, channels, storage | `amazon-connect-instance-and-channels` |
| Queues, routing profiles, hours, numbers, callbacks | `amazon-connect-routing-and-telephony` |
| Custom CCP and agent contacts | `amazon-connect-streams-ccp` |
| Agent Workspace third-party apps | `amazon-connect-workspace-sdk` |
| Customer/agent chat sessions | `amazon-connect-chatjs` |
| Hosted/custom customer chat UI | `amazon-connect-chat-interface` |
| External SNS message streaming | `amazon-connect-message-streaming` |
| Tasks client | `amazon-connect-taskjs` |
| WebRTC/media internals | `amazon-connect-rtc-and-chime` |
| Q/Connect AI agents and MCP tools | `amazon-connect-ai-agents` |
| Agentic session trace/test application | `amazon-connect-ai-agent-lab` |
| Contact Lens, evaluations, recordings | `amazon-connect-conversational-analytics` |
| Profiles, identity resolution, calculated attributes | `amazon-connect-customer-profiles` |
| Cases, templates, layouts, event streams | `amazon-connect-cases` |
| Campaigns and journey flows | `amazon-connect-outbound-campaigns` |
| Forecasting, capacity, schedules | `amazon-connect-workforce-management` |
| IAM, encryption, compliance | `amazon-connect-security-and-iam` |
| Failover and traffic distribution | `amazon-connect-global-resiliency` |
| Network, WebRTC path, VDI | `amazon-connect-networking-and-vdi` |
| Metrics, CTRs, EventBridge, agent streams | `amazon-connect-metrics-and-events` |
| Analytics data lake tables and access | `amazon-connect-data-lake` |

## Volatility checklist

Always refresh live before a production decision involving:

- feature/Region/channel availability;
- service quotas or TPS limits;
- phone-number countries, porting rules, and calling permissions;
- model IDs, AI-agent prompt types, languages, or Bedrock AgentCore behavior;
- browser, operating-system, VDI, or codec support;
- public/private/deprecated API status;
- pricing, end-of-support dates, or release notes.
