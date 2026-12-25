# Promotion schedule and weekly follow-up

> **DRAFT. The owner must approve every post and submission.** Days are counted from launch readiness, not calendar dates. Do not hold up independent work while waiting on an external review.

## Promotion schedule

| When | Destination | Deliverable | Done when |
| --- | --- | --- | --- |
| Before launch | GitHub repository | Short README, canonical homepage link, one reproducible example, compatibility page and docs index, support links, current screenshots | Someone with a fresh account can understand and install the stable version without guessing |
| Before launch | GitHub Releases | Versioned archives, `SHA256SUMS`, release notes, limitations and upgrade instructions | Historical hashes are untouched. Any new tag has separate approval. |
| Before launch | Cloudflare Pages and the domain dashboard | Verified production site, mobile demo, install guide, sitemap and share images. Custom domain only once verified. | HTTPS and the canonical host agree, and downloads match the release assets |
| Before launch | Google Search Console and Bing Webmaster Tools | Verify the exact property and submit the canonical `/sitemap.xml` | Receipts saved. Indexing is a separate outcome. |
| Day 0 | Agensi Creator Studio | One approved free standalone skill ZIP with store copy, previewed on desktop and phone ([draft](agensi-listing.md)) | Detected identity, price, package version and scan status checked. Hosted delivery tested after approval. |
| Day 1 | LinkedIn | Personal build story and one short UI demo ([draft](promotion-kit.md#linkedin)) | One verified link and one question. Genuine feedback answered. |
| Day 2 | Show HN | Direct link to the sign-in-free playground and a technical first comment ([draft](promotion-kit.md#show-hn)) | The demo works without credentials, and someone is available to answer questions |
| Day 3–4 | DEV Community | Engineering write-up of the first benchmark ([outline](promotion-kit.md#dev-community)) | Method, limitations, reproducible commands, and both positive and negative observations included |
| Day 5–7 | GitHub Issues and relevant communities | A short feedback summary and fixes | Reproducible problems filed with redacted examples. No mass-posting. |
| After initial feedback | Product Hunt (optional) | Polished screenshots, short demo, maker comment ([draft](promotion-kit.md#product-hunt-only-after-initial-feedback)) | Install, docs and support are stable |

## Weekly review

Record one dated snapshot each week. Write "unknown" when a number is not available. Do not estimate.

| Metric | Source | Note |
| --- | --- | --- |
| Repository views and unique visitors | GitHub Insights → Traffic (14-day window) | Aggregate only |
| Clones and unique cloners | GitHub Insights → Traffic | Clones do not prove installs |
| Release asset downloads | GitHub releases API `download_count` per asset | Downloads do not prove installs |
| Marketplace views and installs | Agensi dashboard, after the listing is published | Record "not listed" until then |
| First-use feedback | Issues, post replies | Count reports, not reactions |
| Issue categories | GitHub labels: `bug`, `routing`, `enhancement` | Track misclassifications separately |

Do not collect task content and do not add trackers to the site or the tool.

## Triage log for each useful report

| Field | Example |
| --- | --- |
| Version | 0.2.0 |
| Harness | Terminal / Codex `$advisor` / playground / Agensi |
| Expected | `debugging`, high risk |
| Actual | `routine`, low risk |
| Minimal redacted reproduction | `./bin/zolqari plan 'A queue worker sometimes processes the same job twice'` |
| Decision | Fix / document / won't fix, with the reason |
| Fix and test | Commit, plus the regression test name |

After seven days, pick the one friction point that blocked the most real users. Fix it, verify the fix, and publish a short changelog entry. Do not announce a fix before it has been verified.
