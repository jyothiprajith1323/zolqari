# Cloudflare Pages staging and rollback

> **Superseded (2026-12-24).** Historical record. The Cloudflare Pages project now exists and serves production at https://zolqari.pages.dev/. For current hosting, DNS and rollback steps, see [deployment](../deployment.md).

**BLOCKED on naming review and account authorization.** No Cloudflare project, production hostname, custom domain, DNS record, GitHub fork or OpenRepos claim was created. The existing GitHub Pages deployment continues to serve the current public brand.

## Prepared production build

- Git source: the existing repository. Detect its default branch after any approved rename. It is currently `main`.
- Builder: Astro static artifact, Python 3.11+, Node 24, locked dependencies under `website`.
- Pages root and artifact: `website` and `dist`. The full checkout is needed because the build exports policy data and distribution files from adjacent directories.
- Reproducible build command from the website directory: `npm ci --ignore-scripts && npm run typecheck && npm test && npm run build`. If using a Cloudflare build setting that skips automatic dependency installation, retain the explicit install command.
- Site path: set `ADVISOR_SITE_URL` to the verified HTTPS production origin and rebuild. A root URL serves at `/`. GitHub’s existing subpath remains the default when the variable is absent. No account credentials belong in this variable.
- Static headers: `website/public/_headers` carries anti-framing, nosniff, referrer, permissions and constrained connection policies. Fingerprinted Astro assets can be cached immutably. Default Cloudflare caching and invalidation still apply.

[Cloudflare Pages build settings](https://developers.cloudflare.com/pages/configuration/build-configuration/), [Git integration](https://developers.cloudflare.com/pages/get-started/git-integration/), [static headers](https://developers.cloudflare.com/pages/configuration/headers/).

## After a naming decision

1. Use the official Cloudflare dashboard to authenticate. Open **Workers & Pages → Create → Pages → Connect to Git**. If authorization is needed, select **Connect GitHub**, authorize the Cloudflare GitHub app for **Only select repositories**, select the existing project repository, and complete the authorization in GitHub. Return to Pages. Check for an existing project before creating one.
2. Use the approved project name only if available. Select the repository, detected production branch and build settings above. Enable preview deployments on the free plan. Verify the actual production hostname in the project and test its HTTPS routes before adding any domain.
3. Check the live OpenRepos register, reserved names, badge and ownership requirements against the approved identity and actual stable Pages production hostname. One claim is permitted per project. Share the registration terms for acceptance before opening a single PR. If the desired subdomain is unavailable, ask the owner about the requested alternatives in order.
4. Once authorized, add the required badge to the public default branch. Submit the smallest correct `register.json` change from an authenticated fork after running the provider’s checks. Confirm maintainer approval and DNS propagation independently. Add the approved subdomain under **Pages → Custom domains** on the selected project. Confirm an external DNS-only CNAME and valid HTTPS, then update the canonical website variable and rebuild.
5. Adopt the custom domain in the repository metadata, installation guides and marketplace assets only after it is active. Keep the verified `pages.dev` URL and existing GitHub Pages site available during the transition. The intended free deployment and subdomain have an expected incremental cost of **USD 0 per month** if within current limits. No plan was selected or charged in this work.

[Cloudflare custom domains](https://developers.cloudflare.com/pages/configuration/custom-domains/), [Pages limits](https://developers.cloudflare.com/pages/platform/limits/), [OpenRepos Cloudflare guide](https://openrepos.org/guides/cloudflare-pages), [OpenRepos register](https://github.com/openrepos-org/register).

The public OpenRepos register and reserved-name list were checked on 2026-12-13. The preferred label was absent from the merged `sourcepage.io` entries and the reserved list, and neither repository spelling appeared as an existing claim. The provider allowlist includes `pages.dev` and supports `sourcepage.io`. Recheck at submission because this does not reserve availability. OpenRepos treats claiming or using the subdomain as terms acceptance and requires repository ownership, continued open-source eligibility, reachable project content, and compliance with its content and redirect rules. No terms were accepted. [OpenRepos terms](https://openrepos.org/terms)

## Rollback

- Local staging: return to the existing branch or tagged checkout. The compatibility alias is additive and does not alter current configuration, installed files, or runtime settings.
- Public website: retain the existing GitHub Pages deployment until the new destination is verified. If a later migration fails, restore repository website metadata and canonical configuration to the last known working URL. Use the hosting provider's prior production artifact if appropriate.
- Repository: use the existing repository throughout. Keep historical tags and release notes. A future name rollback should be a repository setting change, subject to the old name still being available, followed by verifying remotes and redirects.
- Installer: never migrate or remove an independently installed command. Follow the existing managed uninstall procedure, retain the original configuration and record the release tag or manifest needed for restoration.
