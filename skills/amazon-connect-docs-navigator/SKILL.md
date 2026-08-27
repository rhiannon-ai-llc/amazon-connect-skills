---
name: amazon-connect-docs-navigator
description: Navigate the bundled Amazon Connect Developer and Administrator Guide snapshots, route cross-domain requests to the right Connect skill, and produce source-backed implementation plans. Use when a request spans several Connect features, asks what functionality exists, or needs exhaustive documentation coverage rather than one narrow SDK workflow.
---

# Navigate Amazon Connect

Use this skill as the front door for broad Amazon Connect work. Do not load either multi-megabyte combined guide into context by default. Narrow the request through the coverage ledger, then read only the owning skill and the relevant raw pages.

## Route the request

1. Identify the requested outcome: architecture, resource automation, flow behavior, agent/customer UI, analytics, AI, operations, or troubleshooting.
2. Read [the corpus and routing guide](references/corpus-and-routing.md) for path conventions and efficient search commands.
3. Search [the global 1,287-page coverage ledger](../../references/coverage/COVERAGE.md) by product term, API operation, console label, error, or breadcrumb. This skill's [local source map](references/source-map.md) contains only the four pages it directly owns.
4. Load the primary owning skill named by the ledger. Load a secondary skill only when the task genuinely crosses that implementation boundary.
5. For code, prefer the repository-derived field guide over inventing an API shape. For service configuration, prefer the Administrator Guide snapshot. For flow JSON, rules, test schemas, throttling, or resource-action mapping, prefer the Developer Guide snapshot.

## Evidence rules

- Treat the corpus as an August 2026 snapshot. Verify live before asserting current regions, quotas, pricing, model availability, supported countries, service status, or release behavior.
- Preserve the distinction between AWS-native Markdown, generated manifests, and original synthesis. Page 832 of the Administrator Guide uses an explicitly recorded AWS `/en_us/` Markdown fallback because its default-locale link is broken; it is still AWS-native Markdown.
- Do not claim that a repository implements a feature because its README or dependency list mentions it. The repository guides distinguish implemented call paths from permission lists and documentation-only references.
- Do not infer that a console workflow has a public API. Some workforce-management optimization actions are private implementation permissions.
- Use complete page ownership, not keyword counts, when stating coverage: 137 Developer Guide nav pages plus 1,150 Administrator Guide nav pages.

## Deliverable shape

For broad design work, return:

1. Assumptions and hard boundaries: account, Region, instance, channels, identity model, compliance, recovery objectives.
2. Resource graph and lifecycle order.
3. Data/control/media paths.
4. IAM and security-profile permissions.
5. Implementation choices with code or configuration.
6. Validation, observability, rollback, and quota checks.
7. Exact bundled sources used and any facts that require live verification.

Never treat analysis as deployment authorization. Mutating an instance, publishing a flow, starting a campaign, changing traffic distribution, or deleting data requires the user's explicit target and authorization.

## References

- [Corpus layout, search recipes, and routing](references/corpus-and-routing.md)
- [Generated page-to-skill source map](references/source-map.md)
- [Global 1,287-page coverage report](../../references/coverage/COVERAGE.md)
- [Developer Guide manifest](../../references/aws-docs/developer-guide/manifest.json)
- [Administrator Guide manifest](../../references/aws-docs/administrator-guide/manifest.json)
