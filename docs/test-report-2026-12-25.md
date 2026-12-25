# Test report, 2026-12-25

Scope: the stable website and documentation release merged in pull request 5 (merge commit `d825554`) and the follow-up fixes. Released behaviour is v0.2.0. No release archives, tags or experimental code changed.

## Results

| Check | Where | Result |
| --- | --- | --- |
| `npm ci --ignore-scripts`, `npm run typecheck`, `npm test`, `npm run build`, `npm run test:browser` | GitHub Actions, root build (`cloudflare-root`) and GitHub Pages subpath build (`build`) | Pass |
| Same website commands, run as the underlying binaries | Local (npm itself was not run locally) | `astro check` 0 errors; `node --test` 4/4; Playwright 47/47 |
| Python unit tests, `scripts/check.py`, `validate`, `scenarios --check` | GitHub Actions on Ubuntu and macOS; local | Pass |
| Shell lint and secret scan | GitHub Actions `lint-and-secrets` | Pass |
| Cloudflare Pages preview | Pull request preview deployment | Pass |
| Production routes `/`, `/playground/`, `/install/`, `/docs/`, `/sitemap.xml`, `/robots.txt` | https://zolqari.pages.dev/ | HTTP 200 |
| Unknown route | https://zolqari.pages.dev/ | HTTP 404 with a home link |
| HTTP to HTTPS | `http://zolqari.pages.dev/` | 301 |
| Security headers | Production | CSP, `X-Content-Type-Options`, `Referrer-Policy` and `Permissions-Policy` present |
| Release assets | GitHub release v0.2.0 | All five archives match `SHA256SUMS` |
| Legacy `/downloads/` paths | Production vs. the previous production deployment | The same five archives are served with the release digests. Paths that returned 404 before still return 404 |
| Archive reproducibility | `scripts/package_marketplace.py` on the release tree | `SHA256SUMS` identical to the v0.2.0 release |

The browser suite covers: the hero and actions; each example's category, risk, effort, first check and reason; editing; both toggles, the changed-field markers and the live announcement; reset; empty input; keyboard-only use; deep links that accept only curated example IDs (user text never reaches the URL and no request leaves the page); copying, including the fallback when the clipboard is unavailable; the install selector; both themes; reduced motion; no-JavaScript rendering; axe checks in both themes on five pages; no horizontal overflow at 320, 375, 390, 768, 1024, 1366 and 1920 px; download links; sitemap and robots; and the 404 page.

## Known limitations

- **Font swap shift.** Metric-matched fallback faces remove the hero layout shift at most widths (0 px at 14 of 16 measured widths from 320 to 1920 px). Near about 380 px and 480 px, the hero can still move by 27–70 px when the web fonts arrive, because a heading line wraps differently. The browser test checks 320, 375, 390, 412 and 768 px.
- **Lighthouse.** Not run for this release; no performance figures are claimed.
- **Install commands.** The four Codex CLI skill variants shown in the selector (user-wide or one project, skill only or persistent guidance) were run end to end in a throwaway home directory on WSL with Codex 0.179.0. In every variant, the dry run wrote no files, and install, `plan`, `doctor`, update and uninstall all exited 0 with no skill left behind. The experimental native plugin variant was not executed, because its commands change the real Codex plugin configuration.
- **Custom domain.** `zolqari.is-a.software` is pending (see [deployment](deployment.md#custom-domain)).
- **macOS website build.** Not run; CI runs the website jobs on Ubuntu only.
