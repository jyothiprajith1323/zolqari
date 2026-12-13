# Product identity configuration

`marketplace/metadata.json` is the source for the public display name, repository owner and slug, HTTPS website, displayed CLI label, headline, description, social metadata and asset paths. The Astro build consumes these fields for navigation, release links, page titles, structured data and site metadata. The marketplace packager uses the configured display name and description in the generated Agensi skill.

The checkout still presents **Codex Advisor**. A future approved brand change can edit the metadata and replace the artwork at its configured paths, then build locally before publishing. The `ADVISOR_SITE_URL` build setting overrides the canonical origin and base together so a temporary preview need not change tracked data. Keep the production host set to the verified deployment URL.

The display label and repository slug are independent of the existing command entry points, package filenames, config paths and Codex skill/plugin identifiers. The current `codex-advisor` launcher and `cadv` alias remain available. Leave these compatibility identifiers in place unless there is a separate technical reason and migration plan to change them. Existing baked-in PNG wordmarks are intentionally unchanged until the public identity is approved.

The Agensi handoff includes the [local package guide](../../marketplace/installation.md), [compatibility and listing requirements](../../marketplace/agensi/compatibility.md), [privacy summary](../../marketplace/privacy.md), and [unsent rebranding email draft](../../marketplace/agensi/REBRANDING_EMAIL_DRAFT.md). Rebuild the package after applying the approved identity and record the actual working production and playground links. The project license remains MIT.

## Verification checkpoint

The local production build produced all ten pages. Type checking passed with zero diagnostics. Three targeted Python package tests, all 2,700 routing comparisons, and three targeted Playwright checks passed. The browser checks covered 390px routing, dark-theme accessibility, canonical URLs, required routes, and the HTTP 404 response. The generated site's social metadata and all six configured asset paths were checked separately. The previous Lighthouse baseline was 98 mobile performance and 100 for accessibility, best practices and SEO. There is no new production measurement because this branch stops at naming approval.
