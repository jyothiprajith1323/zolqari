# Launch kit

> **DRAFT. The owner must approve before anything is posted, submitted, emailed or purchased.** Nothing in this folder has been published. Keep every item a draft until the owner approves that specific item on that specific channel.

Adapted from the owner's launch and promotion plan. Every claim was checked against v0.2.0 (see [claims and evidence](../claims.md)). Where the plan's example did not match what v0.2.0 does, the example was replaced, and the change is noted.

| File | Contents |
| --- | --- |
| [Promotion kit](promotion-kit.md) | LinkedIn, Show HN, DEV Community, Product Hunt drafts, tags and feedback questions |
| [Agensi draft listing](agensi-listing.md) | Agensi checklist and listing copy |
| [Demo](demo.md) | Storyboard, transcript, captions and alt text |
| [Follow-up](follow-up.md) | Weekly measurable review, and the log for triaging reports |

## Objective

Get developers to try one realistic example, install the right package, and report whether the suggested first check helped. Start with a working demo. A new domain or another version number is not needed for this.

## Positioning

> Zolqari helps developers decide how deeply to investigate a coding task, what to check first, and when to escalate a repeated failure.

Describe the Agensi skill as advisory. Do not claim a launcher, model switching, parallelism or savings for v0.2.0. Those are reserved for separately verified versions (see the [roadmap](../roadmap.md)).

## Public URL

- Use **https://zolqari.is-a.software/** and **https://zolqari.is-a.software/playground/** in every post (the pages.dev address stays as a fallback).
- `https://zolqari.is-a.software/` is pending verification. On 2026-12-24 it returned HTTP 403. Switch to it only after it serves Zolqari content with a valid certificate and the steps in [deployment](../deployment.md#custom-domain) are done. Then use that host consistently everywhere.

## Known limitations to state plainly

- Advice only. It does not switch models, read quotas, run checks or start agents.
- Classification uses English keyword rules and is sensitive to wording. "A queue worker sometimes processes the same job twice" is classified as `routine`, low risk. "Investigate a concurrency bug in the job queue worker" is classified as `debugging`, high risk.
- The model registry ships empty, so the recommendation keeps the current model until you add confirmed models.
- Early owner-run pilots found that the advice added large token overhead on Codex and Claude. In one automatic Codex run, the agent reported an edit that had not been made. No savings, speed or quality claims are supported.
- The native plugin and specialist roles are experimental. Hosted Agensi delivery has not been tested.
- Tested on Linux and WSL2. macOS has offline CI only. Windows outside WSL is unsupported.

## Launch checklist

Each item needs a dated note of who checked it and the evidence.

### Before launch

- [ ] **GitHub.** The README is short and states the current stable version. The first command and its output are reproduced from a clean clone. The docs index, compatibility page and support links work. Screenshots are current. `python3 -B -m unittest discover -s tests -v` passes on `main`.
- [ ] **GitHub Releases.** The v0.2.0 assets and `SHA256SUMS` are untouched. `sha256sum --check SHA256SUMS` passes on a fresh download. Any new tag needs separate owner approval.
- [ ] **Cloudflare Pages.** Production `main` is deployed. The home page, `/playground/`, the install guide, `sitemap.xml` and the share images load on desktop and mobile. Website `/downloads/` hashes match the release `SHA256SUMS`.
- [ ] **Custom domain.** Either it is verified (HTTPS works, Zolqari content is served, metadata is updated with approval), or it is left out of every post.
- [ ] **Search consoles.** In Google Search Console and Bing Webmaster Tools, verify the exact canonical property and submit `/sitemap.xml`. Save the verification and submission receipts. Indexing is a separate outcome.
- [ ] **Playground examples.** Every example used in a post has been run on the deployed playground, and the result matches the copy.

### Day 0 to day 7

See the schedule in [follow-up](follow-up.md#promotion-schedule).

### Rules for every channel

- Use existing free accounts only. If an account is missing, leave it to the owner. Never pay for placement.
- Do not use invented testimonials, star counts, download counts, badges, savings, speed or cost claims.
- Do not include private paths, emails, credentials, reviewer messages, provider logs or internal notes.
- Do not list the skill as an MCP server, and do not publish placeholder packages to registries for formats Zolqari does not ship.
- Do not mass-post. Share in communities only where their self-promotion rules allow it.
