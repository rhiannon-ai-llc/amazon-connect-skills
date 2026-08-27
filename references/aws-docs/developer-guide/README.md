# Amazon Connect Developer Guide crawl

This directory is a complete snapshot of the pages represented in the guide's
left navigation at crawl time. The start page exposed `toc-contents.json` through
`meta[name=tocs]`; that first-party JSON was traversed depth-first in display
order. Each HTML page was then fetched and its
`link[rel=alternate][type=text/markdown]` URL downloaded. No HTML-to-Markdown
conversion was used.

## Result

- Crawled: 2026-08-27T03:45:33+00:00 to 2026-08-27T03:45:35+00:00
- Navigation entries: 137
- Unique HTML pages: 137
- Successful authoritative Markdown pages: 137
- Duplicate navigation links: 0
- Failed navigation entries/pages: 0
- Entries with warnings: 0
- HTML redirects: 0
- Markdown redirects: 0
- Raw Markdown: 382214 bytes, 9282 lines
- HTML discovery snapshots: 2283925 bytes
- Complete: true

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
