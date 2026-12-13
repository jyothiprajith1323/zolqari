# Codex Advisor website

Static Astro site for the GitHub Pages repository path `/codex-advisor/`. Use Node 24+, Python 3.11+ and the checked-in npm lockfile.

```sh
npm ci --ignore-scripts
ASTRO_TELEMETRY_DISABLED=1 npm run typecheck
npm test
ASTRO_TELEMETRY_DISABLED=1 npm run build
npm run test:browser
```

The browser suite uses Chromium installed with `./node_modules/.bin/playwright install chromium`. Run `python3 -B scripts/serve.py` and open the project subpath for production preview. The final site consists of the `dist/` artifact. The GitHub Pages workflow validates and uploads it.

Set `ADVISOR_SITE_URL` during builds and tests to exercise a different HTTPS canonical origin and base path. Use a root URL when preparing static output for a root-hosted Pages project. The checked-in default keeps the current public site under its GitHub Pages subpath. See [hosting and rollback](../docs/branding/HOSTING_AND_ROLLBACK.md).

The release tag and shared listing metadata are in `marketplace/metadata.json`. The build exports browser policy inputs and parity fixtures from the Python planner, then generates preview ZIP archives. Screenshots come from the built site and can be refreshed with `node scripts/capture.mjs` while the preview is running. See the [asset list and font licenses](../marketplace/assets/README.md).
