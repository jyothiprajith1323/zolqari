# Homepage performance recovery

**2026-12-14 UTC.** This is a local mobile lab study of the static homepage. Production timings remain pending the launch gate.

## Reproducing the comparisons

Build the original `8759d5e` and `f47c12e` trees and the optimized checkout with `ADVISOR_SITE_URL=https://zolqari.pages.dev/`. The URL is a root-build input. The benchmark serves each artifact on the same loopback origin within a series and never visits that candidate hostname. Use one matching locked npm installation for the archived trees. Run Lighthouse with the same executable and Chrome binary for all runs. Stop unrelated browser and build jobs during the measurement.

```sh
repo_dir=$(pwd)
for revision in 8759d5e f47c12e; do
  revision_dir=$(mktemp -d)
  git archive "$revision" | tar -x -C "$revision_dir"
  ln -s "$repo_dir/website/node_modules" "$revision_dir/website/node_modules"
  ADVISOR_SITE_URL=https://zolqari.pages.dev/ ASTRO_TELEMETRY_DISABLED=1 \
    npm --prefix "$revision_dir/website" run build
  printf '%s %s\n' "$revision" "$revision_dir/website/dist"
done
ADVISOR_SITE_URL=https://zolqari.pages.dev/ ASTRO_TELEMETRY_DISABLED=1 npm --prefix website run build
python3 -B website/scripts/benchmark.py \
  --lighthouse /path/to/lighthouse/cli/index.js --chrome /path/to/chrome \
  --artifact prebranding=/path/to/8759d5e/dist \
  --artifact branding=/path/to/f47c12e/dist \
  --artifact optimized=website/dist --output /tmp/zolqari-lighthouse-series
```

The harness runs serially, alternates artifact order, verifies the browser and configuration across runs and writes each raw report and a median summary. This study used Lighthouse **13.6.0** and headless Chrome **159.0.0.0**. Each run used the default mobile emulation at 412 × 823, simulated Slow 4G, 4× CPU slowdown and cold storage. No Lighthouse scoring or throttling flags were changed between revisions. Desktop browser layout was checked separately. [Lighthouse throttling](https://github.com/GoogleChrome/lighthouse/blob/main/docs/throttling.md) · [Lighthouse variability](https://github.com/GoogleChrome/lighthouse/blob/main/docs/variability.md)

## Controlled before-change results

| Commit | Performance runs | Median performance | FCP / LCP / Speed Index (ms) | Median TBT (ms) | Median CLS |
| --- | --- | ---: | --- | ---: | ---: |
| `8759d5e` pre-branding | 100, 96, 100 | 100 | 1036 / 1036 / 1036 | 87.5 | 0.000 |
| `f47c12e` Zolqari | 90, 94, 98 | 94 | 912 / 912 / 1025 | 232 | 0.086 |

Accessibility, best practices and SEO were 100 for each of these runs. The older single-run 98 score and the Phase 16 scores of 89, 81 and 84 are historical context. The alternating measurements above controlled more of the run-to-run variation.

## Diagnosis

- **The layout shift was reproducible.** Lighthouse attributed the movement of the terminal background to web fonts. At 412px, with font responses paused in Playwright, the actions occupied two rows and were 100px tall. The display font alone left that unchanged. The body font swap reduced the actions to one 45px row and moved the terminal up 55px. The branded median CLS was 0.086.
- **Blocking time also varied between runs.** Median TBT rose from 87.5 to 232 ms in the initial paired sample, but the two samples overlap (44–241 ms before branding and 89.5–340.25 ms after), and the browser device benchmark varied. Traces included style/layout and first-party or unattributed long tasks. They do not identify the new name or logo as the sole cause.
- **Transfers and rendering rejected some hypotheses.** Both revisions transferred the same 17,569 bytes of CSS, 7,335 bytes of startup JavaScript and 29,453 bytes of fonts, with headers included. The logo transfer grew from 498 to 895 bytes and the HTML transfer changed by ten bytes. FCP/LCP and Speed Index did not worsen in the initial median. The critical CSS was the render-blocking resource. There were no third-party page requests or hydrated framework components. Large screenshots and social PNGs are distribution assets and were not loaded for the homepage paint.
- **Caching is ready for hosting.** The benchmark starts cold. The local server uses normal conditional responses and does not replay Cloudflare's `_headers` rules. The production artifact applies one-year immutable caching to the fingerprinted `/_astro/` URL space. Verify server headers and repeat visits on the deployed hostname.

## Changes

The mobile action row now has stable columns at the affected widths; the narrow stacked layout is preserved. Both first-screen WOFF2 assets are preloaded on the homepage, retaining font swap. The static terminal is present immediately and its typing motion runs on pointer hover for users who allow motion; the redundant first-paint entrance animations were removed. The playground keeps SSR and its listeners, then loads the planner chunk on focus or the first request. The favicon shares the navigation mark URL and the equivalent dot geometry is stored in one compact SVG path. Runtime dependencies remain unchanged. The existing font dependencies serve the two local faces and the other dependencies provide the build, type and browser checks.

## Optimized results

The second alternating series repeated the pre-branding control on the same host alongside the optimized build. Each row represents three runs.

| Revision | Performance runs | Median performance | FCP / LCP / Speed Index (ms) | Median TBT (ms) | Median CLS |
| --- | --- | ---: | --- | ---: | ---: |
| `8759d5e` repeated control | 88, 97, 99 | 97 | 907 / 907 / 907 | 187.5 | 0.000 |
| Optimized Zolqari | 100, 100, 99 | **100** | 977 / 977 / 977 | **88.5** | **0.000** |

The optimized build met the local 95 target. Accessibility, best practices and SEO remained 100 across all runs. The median startup script transfer dropped from 7,335 to 4,026 bytes including headers (**45%**); the planner loads separately on first use. Median measured first-load image transfer fell from 895 to 532 bytes. Font transfer stayed at 29,453 bytes and the CSS transfer grew by 36 bytes. There were no off-origin requests. FCP/LCP were 70 ms slower than the repeated control; TBT and layout stability account for the improvement, with no established production score. Device benchmarks still varied between runs. [Per-run results, settings and medians](phase17-lighthouse.json)

All 14 local Chromium tests passed. The regression tests held font responses to verify stable mobile layout and checked that the planner is absent at startup and works on first interaction. The suite also covered all ten routes, 320–1920px layouts, keyboard, light/dark accessibility, reduced motion, static headers and package delivery. Astro's ten-page static build, type checking and all 2,700 policy comparisons passed.
