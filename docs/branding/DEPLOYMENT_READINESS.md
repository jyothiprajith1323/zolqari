# Zolqari deployment readiness

**Status — AUTHORIZED.** The owner approved publication and authorized one OpenRepos registration PR subject to the provider's terms. [Publication decision](PUBLICATION_APPROVAL_DRAFT.md). The current public repository is [Codex Advisor](https://github.com/jyothiprajith1323/codex-advisor), with `main` as the default branch. Keep the existing [GitHub Pages site](https://jyothiprajith1323.github.io/codex-advisor/) available until the new production site passes verification. Retain history, tags, releases, issues and redirects.

## Exact Cloudflare Pages dashboard configuration

After approval, open **Workers & Pages → Create application → Pages → Connect to Git**. Authorize Cloudflare's GitHub app for only this repository if prompted. Inspect the account for an existing matching Pages project before creating a Free project. [Cloudflare Git integration](https://developers.cloudflare.com/pages/get-started/git-integration/)

| Dashboard field | Value |
| --- | --- |
| Account product and plan | Cloudflare Pages, Free |
| Project name | `zolqari`, subject to availability in the selected account |
| Git repository | `jyothiprajith1323/zolqari` after the authorized rename. Connect to the existing repository. |
| Production branch | `main`, the verified current GitHub default |
| Production deployments | Automatic deployments enabled for `main` |
| Preview deployments | Enable branch previews. Use the working migration branch or relevant PR branches. |
| Framework preset | Astro |
| Root directory | `website` in the full repository checkout. Policy and ZIP export scripts read sibling repository directories. |
| Build command | `npm ci --ignore-scripts && npm run typecheck && npm test && npm run build` |
| Build output directory | `dist`, relative to `website` |
| Build image | Version 3 |
| Environment in production and preview | `NODE_VERSION=24.22.3`, `PYTHON_VERSION=3.13.3`, `SKIP_DEPENDENCY_INSTALL=1`, `ASTRO_TELEMETRY_DISABLED=1` |
| Canonical origin and base | Set `ADVISOR_SITE_URL` to the actual verified HTTPS production origin, with a trailing slash. Use the same canonical origin for preview builds. This sets Astro's base to `/`. Inspect the assigned Pages hostname before promoting the build. |

The Cloudflare build image documents the runtime variables and the setting that suppresses automatic installation. The locked npm command supplies the website dependencies without running package lifecycle scripts. The build uses the existing Astro static configuration and no adapter or Pages Functions. [Build settings](https://developers.cloudflare.com/pages/configuration/build-configuration/) · [Build image and environment variables](https://developers.cloudflare.com/pages/configuration/build-image/) · [Branch previews](https://developers.cloudflare.com/pages/configuration/preview-deployments/)

The artifact contains `404.html` and `_headers`. Cloudflare applies site-wide security headers and one-year immutable caching to fingerprinted `/_astro/` content. Verify the live headers and the 404 status after deployment. The sitemap, canonical tags, and Open Graph image follow the verified origin. The configured brand logo, screenshots, marketplace assets and five download archives ship in the static artifact. The exposed compatibility command remains `cadv`. [Pages static headers](https://developers.cloudflare.com/pages/configuration/headers/) · [Install and archives](../../marketplace/installation.md)

## OpenRepos registration draft

[Prepared JSON entry](openrepos.zolqari.example.json) is a merge fragment for the existing provider register. The preferred label is **zolqari.sourcepage.io**. The repository slug and `zolqari.pages.dev` are intended values until GitHub and Cloudflare verify them. Re-read the live register and reserved list when ready to submit. The prior lookup showed no merged claim or reservation and did not reserve the name.

On 2026-12-14 UTC the draft domain, label, fields, and URL/hostname formats matched the live schema. A read-only check found no merged or reserved `zolqari` label and confirmed Cloudflare Pages in the target allowlist. Ownership, the published badge, the real origin, and the provider's PR checks still need verification at submission.

After verifying the actual Pages hostname and receiving permission for the provider terms and PR, add the required OpenRepos badge to the public README, merge only this entry into the provider's current `register.json` on an authorized fork, and validate it. Cloudflare Pages is an allowed target. After provider approval, attach the subdomain to the existing Pages project through **Custom domains → Set up a custom domain**, and confirm the DNS-only CNAME and certificate. Keep the working `pages.dev` address available while the review or certificate is pending. [Registration rules](https://github.com/openrepos-org/register) · [Registration schema](https://github.com/openrepos-org/register/blob/main/schema/register.schema.json) · [Cloudflare domain guide](https://openrepos.org/guides/cloudflare-pages) · [Provider terms](https://openrepos.org/terms)

## Final verification and rollback

- Verify all ten routes, the canonical origin, sitemap, social graphics, cache and security headers, cross-viewport and keyboard behavior, and ZIP checksums against the validated source. Measure Lighthouse against the actual HTTPS production origin and record that separately from the loopback benchmark.
- Update the GitHub repository description, topics and website, and verify the historical Git and release links redirect. Verify the old GitHub Pages URL independently. Update the canonical origin to the custom domain only after it serves a valid certificate. Complete the existing Agensi assets and [unsent email](../../marketplace/agensi/REBRANDING_EMAIL_DRAFT.md) using verified URLs.
- Preserve the existing GitHub Pages deployment during verification. Restore the previous Pages deploy and canonical URL if necessary, and keep the previous verified production hostname live during a custom-domain rollback. Existing CLI, configuration and skill/plugin IDs remain compatible. [Rollback details](HOSTING_AND_ROLLBACK.md)
- Expected incremental recurring cost is USD 0/month within the free Cloudflare Pages limits and OpenRepos eligibility. No hosting, registrar or paid plan action has been taken during this phase.
