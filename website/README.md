# Codex Advisor website

Static Astro site for the GitHub Pages repository path `/codex-advisor/`. Use Node 24+, Python 3.11+ and the checked-in npm lockfile.

```sh
npm ci --ignore-scripts
ASTRO_TELEMETRY_DISABLED=1 npm run typecheck
npm test
ASTRO_TELEMETRY_DISABLED=1 npm run build
npm run test:browser
```

The browser suite uses Chromium installed with `./node_modules/.bin/playwright install chromium`. Run `npm exec -- astro preview --host 127.0.0.1 --port 4321` and open the project subpath for production preview. The final site consists of the `dist/` artifact. The GitHub Pages workflow validates and uploads it.

The release tag and shared listing metadata are in `marketplace/metadata.json`. The build exports browser policy inputs and parity fixtures from the Python planner, then generates preview ZIP archives. Screenshots come from the built site and can be refreshed with `node scripts/capture.mjs` while the preview is running. See the [asset list and font licenses](../marketplace/assets/README.md).
