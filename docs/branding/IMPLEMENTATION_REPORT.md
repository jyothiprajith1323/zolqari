# Product migration implementation report

> **Superseded (2026-12-24).** Historical record of a local migration checkpoint. See the [developer guide](../development.md) for current procedures.

**Date:** 2026-12-13 UTC

**Local checkpoint:** `feat/ternrelay-migration`

**Public status:** The existing Codex Advisor repository and GitHub Pages site remain live. All migration changes are local.

| Deliverable | Status | Result |
| --- | --- | --- |
| Naming and trademark screening | **COMPLETE** preliminary screen | Documented registry access, public repository and package searches, and first-party evidence of Tern Relay and Hookflo's tern-relay. [Naming report](NAME_CLEARANCE_REPORT.md) |
| Legal decision and remaining risks | **PENDING EXTERNAL APPROVAL** | User chose to continue evaluating TernRelay. Official records and counsel's assessment are still needed. There is a material existing public-use overlap with an AI developer product. |
| Rebranding migration | **BLOCKED** for product identity | Inventory is complete. Proposed names, new graphics, CLI identifiers and plugin ownership migration await the naming decision. [Migration inventory](MIGRATION_INVENTORY.md) |
| Repository URL | **VERIFIED** existing public repository | [jyothiprajith1323/codex-advisor](https://github.com/jyothiprajith1323/codex-advisor). v0.1.0 remains the published release. Git history, tags and remote naming are preserved. |
| Backward compatibility | **VERIFIED** locally | Current CLI, skill metadata, native plugin IDs, persisted config and managed install ownership are intact. Added a checkout-only `bin/cadv` alias in the full archive. It forwards advisory CLI commands and does not replace an existing PATH tool. |
| Website | **COMPLETE** local staging | Static product, playground, docs, installation, compatibility, architecture, changelog, marketplace, privacy and custom 404 pages. Canonical, sitemap and social metadata follow the configured origin and base. Existing design and licensing are preserved. |
| Cloudflare Pages configuration | **COMPLETE** preparation, **BLOCKED** production | Prepared root-path build and Cloudflare static security/cache header artifact. No account login or project creation was attempted. [Hosting and rollback](HOSTING_AND_ROLLBACK.md) |
| Verified pages.dev production URL | **NOT TESTED** | A new production project has not been provisioned. Existing GitHub Pages remains the working production site. [Existing website](https://jyothiprajith1323.github.io/codex-advisor/) |
| OpenRepos claim PR | **BLOCKED** | No fork, change or PR. The preferred label and project were absent in the merged registry snapshot, the label was not reserved, and the provider accepts pages.dev. These findings reserve no domain. |
| Custom-domain approval | **BLOCKED** | No OpenRepos claim or Cloudflare domain attachment. Maintainer approval cannot be pending until an authorized PR exists. |
| DNS and HTTPS | **NOT TESTED** for proposed domain | No production CNAME or certificate was established. The existing GitHub Pages deployment had successful HTTPS checks for home, docs, metadata, assets and five archive digests. |
| Performance | **VERIFIED** local root build | Lighthouse 13.6.0 mobile, current brand on loopback: performance 98, best practices 100, SEO 100. LCP 0.9 s, total blocking time 160 ms, CLS 0. This is lab evidence rather than Cloudflare or field performance. |
| Accessibility | **VERIFIED** automated | Lighthouse 100 on the local root homepage. Playwright exercised 320, 375, 390, 768, 1024, 1440 and 1920 px. Axe found zero violations on home and docs in both themes. Keyboard, reduced motion, clipboard and live status assertions passed. Manual screen-reader testing is **NOT TESTED**. |
| Tests and package integrity | **VERIFIED** locally | 35 Python tests, 2,700 cross-language routing comparisons, full 12-case subpath browser suite and three focused root checks. Verified deep links, canonical URLs, declared headers, simulated input privacy and the custom missing-page response. No paid model calls. |
| Marketplace packages | **VERIFIED** local artifacts | Run `python3 -B scripts/package_marketplace.py <new-output-dir>` for full, standalone, companion, native and Agensi archives. The website build generates all five in `website/public/downloads/`. [Package guide](../../marketplace/installation.md) |
| Agensi readiness | **COMPLETE** local validation, **NOT TESTED** hosted | Standalone script and deterministic ZIP validated. Public listing and hosted execution await separate approval and platform testing. [Agensi report](../../marketplace/agensi/compatibility.md) |
| Portfolio and external references | **COMPLETE** inventory, **BLOCKED** edits | Identified the public portfolio content and screenshot. Updates await the naming decision and verified production URL. |
| Outstanding manual actions | **PENDING EXTERNAL APPROVAL** | Complete the remaining class-specific registry and holder/status checks, obtain counsel's assessment, and approve any later publication. For Cloudflare authentication, use the dashboard or official login after the gate is cleared. |
| Recurring cost estimate | **COMPLETE** conditional estimate | USD 0/month incremental at the intended free Pages limits and OpenRepos free subdomain. No plan, registration, or other purchase was made. |
| Rollback | **COMPLETE** documented | Keep the existing deployment during any authorized change, preserve the old Git tag and paths, and retain backups and ownership manifests before migrating config or aliases. [Rollback procedure](HOSTING_AND_ROLLBACK.md) |
