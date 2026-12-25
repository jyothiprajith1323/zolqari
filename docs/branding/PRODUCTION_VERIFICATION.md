# Zolqari production verification

> **Superseded (2026-12-24).** The repository and Cloudflare rows are a dated record from 2026-12-14. The marketplace row's SHA-256 (`3bf675e6…`) came from a preview build. It does **not** match the v0.2.0 release asset, which is `ae949990…` in the release `SHA256SUMS`. Take hashes only from the release's `SHA256SUMS`. The custom domain row is out of date. See [deployment](../deployment.md#custom-domain) and [downloads](../downloads.md#verify-checksums).

**14 December 2026 UTC.** The owner authorized publication following their preliminary screening. The manual registry results remain user-confirmed evidence. Formal legal clearance has not been established. [Final naming decision](NAME_CLEARANCE_REPORT.md#owner-confirmation-and-final-naming-decision)

| Deliverable | Status | Evidence |
| --- | --- | --- |
| Repository | **VERIFIED** | [jyothiprajith1323/zolqari](https://github.com/jyothiprajith1323/zolqari), default branch `main` at `76f8ccc`. The old repository URL returns a 301 to the new one. Repository ID `1494890219`, its star count, the MIT license, and release `v0.1.0` with ID `480296661` carried over. The old GitHub Pages project URL returned 404 after the rename. |
| Cloudflare | **VERIFIED** | Free Git-connected Pages project `zolqari`, production branch `main`, root `website`, output `dist`, base `/`. Deployment `3d841444-5697-4580-ac43-5af957f24f48` completed after the final `main` push. [Website](https://zolqari.pages.dev/) · [Playground](https://zolqari.pages.dev/playground/) |
| Custom domain | **PENDING** | [OpenRepos PR #93](https://github.com/openrepos-org/register/pull/93) is open. The sole requested CNAME is `zolqari.sourcepage.io` → `zolqari.pages.dev`. Cloudflare has the hostname attached and reports `pending` with `CNAME record not set`. The hostname returned an HTTP 302 to OpenRepos. Its HTTPS response therefore does not verify Zolqari serving on that domain. |
| Marketplace | **VERIFIED locally and on Pages** | [Standalone Agensi ZIP](https://zolqari.pages.dev/downloads/codex-advisor-agensi-0.2.0.zip) passed CRC and content checks. SHA-256 `3bf675e62dd0da1f1e8ad4827df64478dae31b319c33e16e9ede5446099d92c0`. Hosted Agensi compatibility is **NOT TESTED**. [Unsent email draft](../../marketplace/agensi/REBRANDING_EMAIL_DRAFT.md) |
| Recurring infrastructure | **$0/month target** | Pages is a static Free-plan project. OpenRepos provides the requested subdomain without a registration fee. No paid infrastructure was provisioned. |

## Production acceptance

The 14 Chromium tests passed on the final Pages deployment. Coverage included the ten site routes, mobile and desktop viewports, routing playground, keyboard and clipboard, reduced motion, light and dark accessibility checks, social image loading, canonical URLs, security and cache headers, sitemap, robots.txt, and ZIP downloads. The live installation command and repository link were verified. The local skill inventory and all three marketplace tests passed, and both `cadv` and `zolqari` returned version `0.2.0`. The Pages build also ran Astro type checking and all 2,700 routing comparisons.

## Production Lighthouse

Three sequential tests used Lighthouse 13.6.0, headless Chrome 159, the same default simulated mobile throttling, and cold browser profiles. The measured URL was `https://zolqari.pages.dev/`.

| Metric | Run 1 | Run 2 | Run 3 | Median |
| --- | ---: | ---: | ---: | ---: |
| Performance | 94 | 99 | 88 | 94 |
| Accessibility | 100 | 100 | 100 | 100 |
| Best practices | 100 | 100 | 100 | 100 |
| SEO | 100 | 100 | 100 | 100 |
| LCP (ms) | 1213 | 807 | 847 | 847 |
| Total Blocking Time (ms) | 261 | 129 | 472 | 261 |
| Cumulative layout shift | 0 | 0 | 0 | 0 |

Every run made seven same-origin requests and transferred about 2.36 KB of JavaScript. Lighthouse's browser benchmark index ranged from 458 to 984, and Total Blocking Time varied between runs. The production median is distinct from the earlier loopback median of 100. The variance and stable assets did not identify a reproducible code regression.

## Completion after OpenRepos review

After the PR merges, verify the CNAME, Cloudflare `active` status, valid HTTPS and successful Zolqari responses before switching the site's canonical origin. Keep the Pages HTTPS origin available during the change. For a release rollback, restore the prior successful Pages deployment. For a custom-domain rollback, restore `ADVISOR_SITE_URL` and public links to `https://zolqari.pages.dev/`. Historical Git URLs and installation identifiers retain their compatibility paths.
