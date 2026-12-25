# Zolqari deployment readiness

> **Superseded (2026-12-24).** The Pages settings below are still the recorded production configuration. The custom-domain plan (`zolqari.sourcepage.io`) is waiting on an owner decision, and `zolqari.is-a.software` is pending verification. See [deployment](../deployment.md#custom-domain).

**Status — Pages production verified.** The [Cloudflare Pages site](https://zolqari.pages.dev/) passed production browser verification before the repository was renamed to [jyothiprajith1323/zolqari](https://github.com/jyothiprajith1323/zolqari). The default branch is `main`. GitHub redirects the old repository URL to the renamed repository. The owner authorized one OpenRepos registration PR subject to the provider's terms. [Publication decision](PUBLICATION_APPROVAL_DRAFT.md)

## Exact Cloudflare Pages dashboard configuration

After approval, open **Workers & Pages → Create application → Pages → Connect to Git**. Authorize Cloudflare's GitHub app for only this repository if prompted. Inspect the account for an existing matching Pages project before creating a Free project. [Cloudflare Git integration](https://developers.cloudflare.com/pages/get-started/git-integration/)

| Dashboard field | Value |
| --- | --- |
| Account product and plan | Cloudflare Pages, Free |
| Project name | `zolqari` |
| Git repository | `jyothiprajith1323/zolqari` |
| Production branch | `main`, the verified current GitHub default |
| Production deployments | Automatic deployments enabled for `main` |
| Preview deployments | Enable branch previews. Use the working migration branch or relevant PR branches. |
| Framework preset | Astro |
| Root directory | `website` in the full repository checkout. Policy and ZIP export scripts read sibling repository directories. |
| Build command | `npm ci --ignore-scripts && npm run typecheck && npm test && npm run build` |
| Build output directory | `dist`, relative to `website` |
| Build image | Version 3 |
| Environment in production and preview | `NODE_VERSION=24.22.3`, `PYTHON_VERSION=3.13.3`, `SKIP_DEPENDENCY_INSTALL=1`, `ASTRO_TELEMETRY_DISABLED=1` |
| Canonical origin and base | `ADVISOR_SITE_URL=https://zolqari.pages.dev/` for production and preview builds. This sets Astro's base to `/`. |

The Cloudflare build image documents the runtime variables and the setting that suppresses automatic installation. The locked npm command supplies the website dependencies without running package lifecycle scripts. The build uses the existing Astro static configuration and no adapter or Pages Functions. [Build settings](https://developers.cloudflare.com/pages/configuration/build-configuration/) · [Build image and environment variables](https://developers.cloudflare.com/pages/configuration/build-image/) · [Branch previews](https://developers.cloudflare.com/pages/configuration/preview-deployments/)

The artifact contains `404.html` and `_headers`. Cloudflare applies site-wide security headers and one-year immutable caching to fingerprinted `/_astro/` content. Verify the live headers and the 404 status after deployment. The sitemap, canonical tags, and Open Graph image follow the verified origin. The configured brand logo, screenshots, marketplace assets and five download archives ship in the static artifact. The exposed compatibility command remains `cadv`. [Pages static headers](https://developers.cloudflare.com/pages/configuration/headers/) · [Install and archives](../../marketplace/installation.md)

## Workers Static Assets compatibility check

Use **Cloudflare Pages Free** for production and the planned `zolqari.sourcepage.io` claim. On 14 December 2026 the OpenRepos allowlist included `*.pages.dev`, omitted `*.workers.dev`, and had an empty `custom` list. OpenRepos can review a custom target, but adding a Workers Custom Domain also requires control of an active Cloudflare zone. A Workers route requires a proxied DNS record in such a zone. OpenRepos controls `sourcepage.io` and provisions external DNS-only CNAMEs. Pages has a supported workflow for this arrangement. [OpenRepos allowlist](https://github.com/openrepos-org/register/blob/main/targets.json) · [OpenRepos Pages setup](https://openrepos.org/guides/cloudflare-pages) · [Workers custom domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/) · [Workers routes](https://developers.cloudflare.com/workers/configuration/routing/routes/) · [Pages external subdomains](https://developers.cloudflare.com/pages/configuration/custom-domains/)

The existing build can also serve on an assets-only Worker. The [optional Wrangler example](wrangler.workers.example.jsonc) points to `website/dist` and declares no Worker script or bindings. It uses directory-style Astro routes and the existing `404.html` as the missing-page response. Astro copies the existing `_headers` into `dist` for Cloudflare to apply to static responses, including the security policy and immutable `/_astro/` caching. The ten-page build and the pinned Wrangler 4.173.1 dry run passed. Wrangler found 50 files and no bindings. Static asset requests are free in this configuration. [Workers static assets](https://developers.cloudflare.com/workers/static-assets/) · [Static response headers](https://developers.cloudflare.com/workers/static-assets/headers/) · [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)

For a future Workers-only deployment, the build settings are production branch `main`, root directory `website`, and build command `npm ci --ignore-scripts && npm run typecheck && npm test && npm run build`. Use the same build tool versions and skip-install setting as in the Pages configuration above. For the assigned Worker, the build-time `ADVISOR_SITE_URL` would be `https://zolqari.jyothiprajith1323.workers.dev/`, which sets the Astro base to `/` and generates matching canonicals, sitemap and social metadata. The following command would publish that Worker from `website/`. Add `--dry-run` for local validation. The example opts into its `workers.dev` endpoint through `workers_dev`. [Workers Builds configuration](https://developers.cloudflare.com/workers/ci-cd/builds/configuration/) · [Build environment](https://developers.cloudflare.com/workers/ci-cd/builds/build-image/)

```sh
npm exec --yes --ignore-scripts --package=wrangler@4.173.1 -- \
  wrangler deploy --config ../docs/branding/wrangler.workers.example.jsonc
```

Local Wrangler preview served all ten routes, security and immutable asset headers, the sitemap, `robots.txt`, and the standalone ZIP. A missing path returned the branded page with HTTP 404. Workers normalized a direct `/404.html` request to `/404`. The assigned public Worker endpoint returned HTTP 404. The dashboard's previous build log was unavailable, so its failure cause could not be confirmed. The example remains outside the site's default build. Rebuild with the verified Pages `ADVISOR_SITE_URL` before any Pages upload. The approved Pages cutover still gates the GitHub repository rename.

## OpenRepos registration draft

[Registration JSON entry](openrepos.zolqari.example.json) is a merge fragment for the existing provider register. It uses the preferred label **zolqari.sourcepage.io**, the verified renamed repository and the assigned **zolqari.pages.dev** production target. Re-read the live register and reserved list when ready to submit. The prior lookup showed no merged claim or reservation and did not reserve the name.

On 2026-12-14 UTC the draft domain, label, fields, and URL/hostname formats matched the live schema. A read-only check found no merged or reserved `zolqari` label and confirmed Cloudflare Pages in the target allowlist. Ownership, the published badge, the real origin, and the provider's PR checks still need verification at submission.

After verifying the actual Pages hostname and receiving permission for the provider terms and PR, add the required OpenRepos badge to the public README, merge only this entry into the provider's current `register.json` on an authorized fork, and validate it. Cloudflare Pages is an allowed target. After provider approval, attach the subdomain to the existing Pages project through **Custom domains → Set up a custom domain**, and confirm the DNS-only CNAME and certificate. Keep the working `pages.dev` address available while the review or certificate is pending. [Registration rules](https://github.com/openrepos-org/register) · [Registration schema](https://github.com/openrepos-org/register/blob/main/schema/register.schema.json) · [Cloudflare domain guide](https://openrepos.org/guides/cloudflare-pages) · [Provider terms](https://openrepos.org/terms)

## Final verification and rollback

- Verify all ten routes, the canonical origin, sitemap, social graphics, cache and security headers, cross-viewport and keyboard behavior, and ZIP checksums against the validated source. Measure Lighthouse against the actual HTTPS production origin and record that separately from the loopback benchmark.
- Update the GitHub repository description, topics and website, and verify the historical Git and release links redirect. Verify the old GitHub Pages URL independently. Update the canonical origin to the custom domain only after it serves a valid certificate. Complete the existing Agensi assets and [unsent email](../../marketplace/agensi/REBRANDING_EMAIL_DRAFT.md) using verified URLs.
- Preserve the existing GitHub Pages deployment during verification. Restore the previous Pages deploy and canonical URL if necessary, and keep the previous verified production hostname live during a custom-domain rollback. Existing CLI, configuration and skill/plugin IDs remain compatible. [Rollback details](HOSTING_AND_ROLLBACK.md)
- Expected incremental recurring cost is USD 0/month within the free Cloudflare Pages limits and OpenRepos eligibility. No hosting, registrar or paid plan action has been taken during this phase.
