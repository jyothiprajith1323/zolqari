# Agensi draft listing

> **DRAFT. Owner approval is required before any submission or account action.** No submission, hosted test, terms acceptance or approval has happened. Agensi review time is outside the project's control.

## Package

The released reference is `zolqari-agensi-0.2.0.zip`. It is byte-identical to `codex-advisor-agensi-0.2.0.zip` on the [v0.2.0 release](https://github.com/jyothiprajith1323/zolqari/releases/tag/v0.2.0). Its SHA-256 is listed in that release's `SHA256SUMS`: `ae949990b0f3cd3eba02c1090f5e00d0abb3c56cf7370d416f05d42149edb96b`, checked against the release asset on 2026-12-24.

The source plan suggests submitting a separately versioned, reviewed correction instead. That correction does not exist as a release yet (see the [roadmap](../roadmap.md)). If one is built, give it its own version, record its own digest, and repeat every step below.

## Checklist

1. Confirm which version you are submitting and record its SHA-256 from the release's `SHA256SUMS`.
2. Confirm the ZIP layout: `SKILL.md` at the root (name `zolqari`, description, version), the optional `scripts/route.py`, and `LICENSE`. Nothing else: no launcher, test kit, private guide, earlier ZIPs, credentials, local paths or development archives. `test_archives_are_reproducible_and_agensi_script_runs_in_isolation` checks the file list.
3. Confirm that the buyer-facing text has no external links (an Agensi rule) and that the MIT license attribution is kept.
4. Extract into a fresh environment and test with Python and without it. Confirm no terminal companion is needed. Check the 20,000-character input limit, the risk examples below, and one real skill invocation. Report hosted testing separately from local testing.
5. In Creator Studio, choose a free listing and check the exact categories the current form offers. Upload `website/public/marketplace/icon-512.png` as the logo. Add one screenshot of a task recommendation and one of a repeated failure. Use the cover image only if the form supports it. Put project links on the creator profile, not in the listing.
6. Check the draft preview, readability on mobile, and any fields Agensi fills in automatically (name, version, permissions).
7. After the owner approves and submits, track platform review and any requests. Once it is published, test retrieval from a clean agent.

## Listing copy

**Name:** Zolqari

**Short description:** Plan a coding task, choose a reasoning effort and decide what to verify first.

**Description:**

Give Zolqari a change you need to make and any evidence from a failed attempt. It suggests the task category, risk, reasoning effort and first verification step. When the same check fails after a correction, it helps you decide whether to investigate further or stop for missing information.

- Plan a focused check for a small change.
- Identify work that deserves a deeper review.
- Describe a repeated failure and get an escalation recommendation.
- Keep the model you explicitly selected.

Zolqari classifies tasks with keyword rules. Naming the kind of problem, such as "concurrency bug", "security review" or "memory leak", gives a more accurate route.

**Try it:** "Investigate a concurrency bug in the job queue worker. What should I check first?" Then follow up with: "I changed the worker and the same test failed again. What should I check next?"

*Changed from the source plan:* the plan's first prompt was "A queue worker sometimes processes the same job twice." In v0.2.0 the bundled planner classifies that wording as `routine`, low risk, so the example would not show a deeper review. The replacement wording is classified as `debugging`, high risk.

**Requirements:** A compatible skill host. The optional local planner needs Python 3.11 or newer and access to standard input. Guidance from the instructions alone works without a script runner. The standalone skill gives advice only. It does not install the companion, switch models automatically, measure account quotas or guarantee lower usage.

**Suggested tags:** coding assistant, debugging, code review, task planning, verification, reasoning effort. Select only tags the form supports.

**Example session (local, v0.2.0 planner):**

```text
Input:  {"objective": "Investigate a concurrency bug in the job queue worker"}
Result: category debugging, risk high, effort high, action start
        Verify: Reproduce the failure, test one falsifiable hypothesis, and rerun the same check and relevant regressions.

Input:  {"objective": "Investigate a concurrency bug in the job queue worker", "event": "test", "corrected": true, "same_failure": true}
Result: action escalate
        Seek one read-only diagnosis, then return the bounded plan to the original implementer.
```

Run these again against the exact ZIP you submit, before you paste the results into the form.
