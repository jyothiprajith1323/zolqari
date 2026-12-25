# Roadmap

> **Planned and experimental. Unreleased.** Nothing on this page is in v0.2.0, the current release. Items may change or be dropped. Do not install, document or promote any item here as available until it ships in a tagged release with its own notes and checksums.

## Under consideration

| Item | Status | Notes |
| --- | --- | --- |
| Better classification of reworded high-risk bugs | Planned | In v0.2.0, "A queue worker sometimes processes the same job twice" is classified as `routine`, low risk. Misclassification reports with redacted examples are the main input. |
| Separate manual, auto and hybrid execution modes | Planned | v0.2.0 has only advisory and automatic modes, and neither executes anything. Any execution mode would need its own permission and evidence model before release. |
| A corrected standalone Agensi package | Planned | The v0.2.0 Agensi ZIP is the released reference. A corrected package would get a new version, a new checksum, a live hosted test and owner approval. |
| A launcher that applies recommendations, switches models or runs parallel work | Experimental, unverified | No claims about this are made for any release. It needs a separately verified version first. |
| Evidence about token use or speed | Open question | Early owner-run pilots found advice overhead. There is no evidence of savings. See [benchmark limits](development.md#benchmark-protocol-and-evidence-limits). |
| More tested platforms and Codex versions | Planned | Live macOS integration, and Codex releases after 0.177.4 |
| Custom domain `zolqari.is-a.software` | Done (active 2026-12-25) | See [deployment](deployment.md#custom-domain). |

## How items move to released

1. Implemented on a branch, with tests.
2. Documented in an `Unreleased` section of the [changelog](../CHANGELOG.md).
3. Tagged after separate owner approval, with release notes, archives and `SHA256SUMS`.
4. Moved to **Released** in the [compatibility matrix](compatibility.md) and removed from this page.
