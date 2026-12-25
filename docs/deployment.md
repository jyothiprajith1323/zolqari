# Deployment, DNS and rollback

This page replaces the older notes in [`branding/HOSTING_AND_ROLLBACK.md`](branding/HOSTING_AND_ROLLBACK.md) and [`branding/DEPLOYMENT_READINESS.md`](branding/DEPLOYMENT_READINESS.md), which are kept as historical records.

## Production: Cloudflare Pages

| Setting | Value |
| --- | --- |
| Project | `zolqari`, a Git-integrated Cloudflare Pages project on the Free plan |
| Repository and production branch | `jyothiprajith1323/zolqari`, branch `main` |
| Root directory | `website` |
| Framework preset | Astro |
| Build command | `npm ci --ignore-scripts && npm run typecheck && npm test && npm run build` |
| Output directory | `dist`, relative to `website` |
| Environment variables | `ADVISOR_SITE_URL=https://zolqari.is-a.software/` (with the trailing slash), `NODE_VERSION=24.22.3`, `PYTHON_VERSION=3.13.3`, `SKIP_DEPENDENCY_INSTALL=1`, `ASTRO_TELEMETRY_DISABLED=1` |
| Canonical public URL | https://zolqari.is-a.software/ (playground at `/playground/`); https://zolqari.pages.dev/ stays available as the fallback |

The build needs the whole checkout, not only `website/`. `export.py` reads the Python planner, `marketplace/` and the packaging scripts. Cloudflare builds every push to `main`. Branch previews follow the project's preview setting in the dashboard. No deploy credentials are stored in this repository. These settings were recorded in [`branding/PRODUCTION_VERIFICATION.md`](branding/PRODUCTION_VERIFICATION.md) and `branding/DEPLOYMENT_READINESS.md`. Check them against the dashboard before you change anything.

`.github/workflows/pages.yml` checks the root-path build (`cloudflare-root` job) on pull requests and on `main`, but does not deploy to Cloudflare.

## GitHub Pages mirror

The `deploy` job in `pages.yml` publishes the subpath build to GitHub Pages. It runs only on a manual **workflow_dispatch** from `main`. It is a fallback, not the canonical site.

## Custom domain

`zolqari.is-a.software` is the **canonical host** and has been **active** since 2026-12-25. It is a DNS-only CNAME at is-a.software pointing to `zolqari.pages.dev`, attached as a custom domain on the Pages project.

Verification on 2026-12-25:

- 1.1.1.1 and 8.8.8.8 both resolve `zolqari.is-a.software` as a CNAME to `zolqari.pages.dev`.
- Cloudflare Pages shows the domain, its verification and its validation (HTTP method) as `active`. The certificate is issued by Google Trust Services.
- The certificate has subject and SAN `zolqari.is-a.software` and is valid from 2026-12-25 to 2027-02-23. Cloudflare renews it automatically.
- `http://` redirects to `https://` (301). The site serves Zolqari content.

The switch changed these together: `website` and `preferredHostname` in `marketplace/metadata.json`, the production `ADVISOR_SITE_URL` (`https://zolqari.is-a.software/`, with the trailing slash), the root-build CI job, the canonical test and the public links. Canonical tags, the sitemap, `robots.txt`, Open Graph, Twitter and JSON-LD URLs all derive from `ADVISOR_SITE_URL` at build time.

`https://zolqari.pages.dev/` stays available as the fallback and is not redirected. `expectedPagesHostname` and the legacy `/downloads/` paths are unchanged. `docs/installation.md` still links to pages.dev because that file is packed into the v0.2.0 archive, and the link keeps working.

The README keeps the OpenRepos badge only while the earlier `zolqari.sourcepage.io` claim (openrepos-org/register PR 93) is still open. It is not the current site.

## Rollback

- **Website.** In the Cloudflare dashboard, open **Workers & Pages → zolqari → Deployments**, choose the last good production deployment, and select **Rollback**. Then fix forward on `main` with a revert commit. The GitHub Pages mirror can also be dispatched manually from a known-good `main`. [Cloudflare rollbacks](https://developers.cloudflare.com/pages/configuration/rollbacks/)
- **Custom domain.** Remove the custom domain from the Pages project, or remove the CNAME. `zolqari.pages.dev` is not affected.
- **Releases.** Never delete, rewrite or re-upload assets on a published release, and never move a tag. Publish a new patch release with its own `SHA256SUMS` instead.
- **Users' installs.** See the [v0.2.0 rollback steps](release-v0.2.0.md#rollback).
