# Product identity configuration

> **Superseded (2026-12-24).** Historical record. The repository and website URLs in `marketplace/metadata.json` now point to the renamed repository and https://zolqari.pages.dev/. See [deployment](../deployment.md).

`marketplace/metadata.json` is the source for the public display name, repository owner and slug, HTTPS website, displayed CLI label, headline, description, social metadata and asset paths. The Astro build consumes these fields for navigation, release links, page titles, structured data and site metadata. The marketplace packager uses the configured display name and description in the generated Agensi skill.

The migration checkout presents **Zolqari** (zol-KAR-ee). The tracked repository URL and website still point to the verified public Codex Advisor endpoints while publication is on hold. Use `ADVISOR_SITE_URL` to override the canonical origin and base together in a local preview. The expected Pages hostname is a candidate value. Update the tracked website and repository URLs only after the real production deployment and repository rename are verified.

The display label and repository slug are independent of package filenames, config paths and Codex skill/plugin identifiers. The checkout and full archive provide `bin/zolqari` alongside `bin/codex-advisor` and `bin/cadv`. An installed skill still provides its established terminal launcher. The wordmark, favicon, social and marketplace graphics are staged locally.

The Agensi handoff includes the [local package guide](../../marketplace/installation.md), [compatibility and listing requirements](../../marketplace/agensi/compatibility.md), [privacy summary](../../marketplace/privacy.md), and [unsent rebranding email draft](../../marketplace/agensi/REBRANDING_EMAIL_DRAFT.md). Rebuild the package after applying the approved identity and record the actual working production and playground links. The project license remains MIT.

## Verification checkpoint

The local production build produced all ten pages. Type checking passed with zero diagnostics. Three targeted Python package tests, all 2,700 routing comparisons, and three targeted Playwright checks passed. The browser checks covered 390px routing, dark-theme accessibility, canonical URLs, required routes, and the HTTP 404 response. The generated site's social metadata and all six configured asset paths were checked separately. The previous Lighthouse baseline was 98 mobile performance and 100 for accessibility, best practices and SEO. There is no new production measurement because this branch stops at naming approval.
