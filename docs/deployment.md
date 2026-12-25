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

`zolqari.is-a.software` is **pending verification**. The intended setup is a CNAME at is-a.software pointing to `zolqari.pages.dev`, added as a custom domain on the Pages project. On 2026-12-25 the custom domain was attached to the Pages project but still **pending** ("CNAME record not set"): the is-a.software record is proxied, so `https://zolqari.is-a.software/` returns HTTP 403 with Cloudflare "error code: 1014" (cross-account CNAME). The fix is to make that record DNS-only.

Until every item below is checked, keep using `https://zolqari.pages.dev/` in the README, metadata, listings and posts:

1. The Pages project shows the custom domain as **Active**.
2. `https://zolqari.is-a.software/` and `/playground/` serve Zolqari content with a valid certificate.
3. With owner approval, `website` in `marketplace/metadata.json` and `ADVISOR_SITE_URL` are changed together, and the site is rebuilt and re-verified with `npm run test:browser`.
4. `zolqari.pages.dev` keeps working.

The owner chose `zolqari.is-a.software` as the custom host. The switch (metadata `website` and `preferredHostname`, `ADVISOR_SITE_URL`, the canonical test and public links) is prepared in a separate pull request that merges only after the checks above pass. The README keeps the OpenRepos badge only while the earlier `zolqari.sourcepage.io` claim (openrepos-org/register PR 93) is still open. It is not the current site.

## Rollback

- **Website.** In the Cloudflare dashboard, open **Workers & Pages → zolqari → Deployments**, choose the last good production deployment, and select **Rollback**. Then fix forward on `main` with a revert commit. The GitHub Pages mirror can also be dispatched manually from a known-good `main`. [Cloudflare rollbacks](https://developers.cloudflare.com/pages/configuration/rollbacks/)
- **Custom domain.** Remove the custom domain from the Pages project, or remove the CNAME. `zolqari.pages.dev` is not affected.
- **Releases.** Never delete, rewrite or re-upload assets on a published release, and never move a tag. Publish a new patch release with its own `SHA256SUMS` instead.
- **Users' installs.** See the [v0.2.0 rollback steps](release-v0.2.0.md#rollback).
