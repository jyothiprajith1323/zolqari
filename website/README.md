# Zolqari website

Static Astro site served from the root of https://zolqari.is-a.software/ (fallback https://zolqari.pages.dev/) on Cloudflare Pages. Use Node 24+, Python 3.11+ and the checked-in npm lockfile.

```sh
npm ci --ignore-scripts
ASTRO_TELEMETRY_DISABLED=1 npm run typecheck
npm test
ASTRO_TELEMETRY_DISABLED=1 npm run build
npm run test:browser
```

The browser suite uses Chromium installed with `./node_modules/.bin/playwright install chromium`. Run `python3 -B scripts/serve.py` and open the site root for production preview. The final site consists of the `dist/` artifact.

The checked-in default in `marketplace/metadata.json` is the Cloudflare root URL. Set `ADVISOR_SITE_URL` during builds and tests to exercise a different HTTPS origin and base path. The Pages workflow builds the legacy GitHub Pages subpath, which remains a manually dispatched fallback, and separately verifies the root path. See [hosting and rollback](../docs/branding/HOSTING_AND_ROLLBACK.md).

The release tag and shared listing metadata are in `marketplace/metadata.json`. The build exports browser policy inputs and parity fixtures from the Python planner, then generates the ZIP archives. Screenshots come from the built site and can be refreshed with `node scripts/capture.mjs` while the preview is running. See the [asset list and font licenses](../marketplace/assets/README.md).
