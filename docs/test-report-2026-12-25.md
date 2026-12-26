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

- **Font swap shift.** Fixed after this report: the hero reserves the taller of the fallback and web-font wraps, so a sweep of every 4 px from 320 to 1023 px measured no movement. The browser test checks 320, 375, 390, 412 and 768 px.
- **Lighthouse.** Not run before the release; see the production measurements below.
- **Install commands.** The four Codex CLI skill variants shown in the selector (user-wide or one project, skill only or persistent guidance) were run end to end in a throwaway home directory on WSL with Codex 0.179.0. In every variant, the dry run wrote no files, and install, `plan`, `doctor`, update and uninstall all exited 0 with no skill left behind. The experimental native plugin variant was not executed, because its commands change the real Codex plugin configuration.
- **Custom domain.** `zolqari.is-a.software` is pending (see [deployment](deployment.md#custom-domain)).
- **macOS website build.** Not run; CI runs the website jobs on Ubuntu only.

## Production verification after the host switch (2026-12-25)

Production deployment of merge commit `5db6d25` (pull request 6), with production `ADVISOR_SITE_URL=https://zolqari.is-a.software/`.

| Check | Result |
| --- | --- |
| DNS (1.1.1.1 and 8.8.8.8) | CNAME `zolqari.is-a.software` → `zolqari.pages.dev` |
| Cloudflare Pages custom domain | `active` (verification and HTTP validation) |
| Certificate | Subject and SAN `zolqari.is-a.software`; Google Trust Services WE6; valid 2026-12-25 to 2027-02-23 |
| HTTP | Redirects to HTTPS (301) |
| Nine sitemap routes (`/`, `/docs/`, `/playground/`, `/install/`, `/compatibility/`, `/architecture/`, `/changelog/`, `/marketplace/`, `/privacy/`) plus `sitemap.xml` and `robots.txt` | HTTP 200 on both `zolqari.is-a.software` and the `zolqari.pages.dev` fallback |
| Unknown route | 404 on both hosts |
| Canonical, `og:url`, `og:image`, `twitter:image`, JSON-LD `url`, sitemap `<loc>`, robots `Sitemap:` | All `https://zolqari.is-a.software/...`, including pages served from the fallback host |
| Security headers | CSP, `X-Frame-Options: DENY`, `X-Content-Type-Options`, `Referrer-Policy` and `Permissions-Policy` present. `Strict-Transport-Security` (one year, subdomains, no preload) added after this report |
| Downloads | Five legacy `/downloads/` archives and the GitHub release assets match the v0.2.0 `SHA256SUMS` |
| Browser suite on the production configuration | 47/47 (axe in both themes, seven widths, no-JavaScript, keyboard, clipboard fallback, 404) |

### Lighthouse (mobile, Lighthouse 12.8.2, default simulated throttling)

Three runs against `https://zolqari.is-a.software/`. Medians:

| Performance | Accessibility | Best practices | SEO | FCP | LCP | TBT | CLS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 52 | 100 | 100 | 100 | 2.4 s | 3.7 s | 2.5 s | 0 |

The runs used a shared two-core machine with a load average of about 4.5 to 6, so the performance numbers are noisy. Three runs on the previous production deployment, from the same machine and session, scored 26, 60 and 73 (median 60). These figures support no before-and-after performance claim. Rerun on an idle machine before quoting any of them.

### Google PageSpeed Insights (2026-12-26)

After the rebrand (pull request 10) and the HSTS, font-shift and motion changes (pull request 11), the owner ran PageSpeed Insights against `https://zolqari.is-a.software/` through the PageSpeed Insights API. Google runs these tests on its own servers, so they are not affected by local machine load.

| Run | Performance | Accessibility | Best practices | SEO | LCP | TBT | CLS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Mobile (three runs, identical) | 100 | 100 | 100 | 100 | 0.9 s | 0 ms | 0 |
| Desktop (one run) | 100 | 100 | 100 | 100 | 0.2 s | 0 ms | 0.001 |

These are lab results for the home page on one day, not field data from real visitors. Results can change with Google's test conditions and with later site changes.
