# Naming and trademark screening — TernRelay

**Search date:** 2026-12-13 UTC

**Publication decision:** **BLOCKED**. Tern, a product for orchestrating AI coding agents, publicly uses the spoken and spaced form **Tern Relay**. The proposed unspaced spelling preserves the same words and pronunciation. A second developer-tool project already uses **tern-relay**. The project owner chose to continue evaluating the name with official results and trademark counsel. The current decision is a preliminary product naming screen.

## Scope and queries

Checked `TernRelay`, `Tern Relay`, `Tern-Relay`, `TernRelai`, `TurnRelay`, `Turn Relay`, and `Tern`. Public searches combined those expressions with `software`, `AI`, `developer tooling`, `coding agents`, `orchestration`, `relay`, and `trademark`. Registry checks focused on downloadable software in Nice class 9 and software/tooling and hosted software services in class 42, with adjacent telecommunications, network relays and related goods in scope when relevant. Trademark counsel should assess the actual goods and services and territories even when classes differ. [WIPO class 9](https://www.wipo.int/classifications/nice/nclpub/en/fr/?class_number=9), [WIPO Nice class 42](https://nclpub.mdcspub.ics.prd.web1.wipo.int/enfr/pdf-download.pdf?classNumber=42&dateInForce=20260101&lang=en&viewMode=flat#page=6)

## Material marketplace evidence

| Observed name | Source and observed use | Ownership and registration evidence | Assessment |
| --- | --- | --- | --- |
| **Tern Relay** | Tern lists the feature in its 4 October 2026 v0.7.0 changelog and teaches the `tern relay` CLI workflow. Tern serves software developers using coding agents, including Codex, and documents agent orchestration. The Relay feature connects a phone to the Tern environment. [Tern changelog](https://www.tern.build/changelog), [Tern CLI](https://tern.build/docs/cli), [Tern product](https://www.tern.build/) | The first-party site attributes use to Tern. Legal holder, jurisdiction, application number and current registration status are unverified. | Material naming conflict for a launch decision. The wording is identical after spacing is normalized, and the developer audience overlaps. |
| **tern-relay** | The public Hookflo project and Tern CLI distribution describe a self-hostable developer relay. Hookflo's Tern toolkit targets webhook tunneling and AI-assisted debugging. [Hookflo repository](https://github.com/Hookflo/tern-relay), [Hookflo Tern CLI](https://www.hookflo.com/tern-cli), [Hookflo npm package](https://www.npmjs.com/package/%40hookflo/tern-dev) | GitHub reports Hookflo as the organization owner and creation on 16 March 2026. Trademark owner and status are unverified. | Additional material marketplace and package-discovery collision. |
| **Ternimal / tern** | A separate terminal tool provides AI-agent MCP integration and a relay mode. Its documentation describes retained marks around its own tooling. [Ternimal project](https://github.com/ternimal/tern), [relay package](https://pkg.go.dev/github.com/ternimal/tern/cmd/rtern) | Maintainer statements are evidence of use and asserted rights. No registry result was verified. | Related proximity. The mark and core activity differ from the exact Tern Relay use. |
| **TurnRelay** | Multiple GitHub projects use the phonetic variant for TURN and network relay tooling. [Example public project](https://github.com/romanrublev/turnrelay) | Repository identities are observable. Trademark status is unverified. | Lower direct product overlap, but useful for phonetic and adjacent network-technology searches. |

## Checks and remaining record gaps

| Source | Observed result |
| --- | --- |
| [Indian Trade Marks Registry](https://tmrsearch.ipindia.gov.in/tmrpublicsearch/) and [alternate registry](https://tmsearch.ipindia.gov.in/) | **BLOCKED.** The first portal requires CAPTCHA and OTP. The alternate portal showed sign-in and OTP. No class, applicant, number, goods/services or status record was obtained. |
| [USPTO trademark search](https://tmsearch.uspto.gov/) | **BLOCKED.** The public page returned no readable records in the research view and a search result set could not be verified. The official search facility is the appropriate place for exact, fuzzy and phonetic variants. |
| [WIPO Global Brand Database](https://branddb.wipo.int/) | **BLOCKED.** The entry page presented an anti-bot challenge. No search result records were obtained. |
| [EUIPO availability](https://www.euipo.europa.eu/en/trade-marks/before-applying/availability), [eSearch plus](https://euipo.europa.eu/eSearch/) and [TMview](https://www.tmdn.org/tmview/) | **PARTIAL.** eSearch plus basic queries returned no results for `TernRelay`, `Tern Relay`, `Tern-Relay`, `TernRelai` and `TurnRelay`. A broader `TERN` query returned 12,647 trademark matches, including many unrelated substring results such as INTERNATIONAL. The advanced class-specific interface timed out and TMview did not resolve in the browser. No legally material holder, class or status record was established. |
| GitHub repository searches | **VERIFIED.** Searches for `ternrelay in:name` and `ternrelai in:name` returned no repositories in the observed result set. `tern-relay in:name` returned Hookflo and a separate Tern TURN relay. `turnrelay in:name` returned several network projects. |
| Public npm, PyPI, and crates.io APIs | **VERIFIED.** Direct exact identifier lookups returned HTTP 404 for `ternrelay`, `tern-relay`, `ternrelai`, and `turnrelay` in all three registries. `tern` returned live but distinct packages on each. npm's unscoped lookup does not cover scoped packages. PyPI has name normalization rules. These responses establish neither name availability for registration nor trademark status. |
| Agensi, skills.sh and Claude plugin listings | **PARTIAL.** Public indexed exact-variation queries did not return an exact marketplace listing. This was a discoverability check. Private listings, restricted indexes and new listings can be absent. |
| General web, existing products, and indexed registry pages | **VERIFIED public use, incomplete registry records.** The material named uses above appeared in first-party documentation. Exact-word queries restricted to registry domains did not produce a verifiable record. A missing indexed result is not evidence of clearance. |

## Records requested for counsel

Complete the interactive register searches for the listed variants, both with and without class filters, and prioritize classes 9 and 42. Record country or office, status, filing and priority dates, application or registration ID, named owner, goods and services, and the direct public record link. Review both live and relevant inactive records. The market overlap still requires assessment if the official searches return zero matches. Revisit unregistered uses, geographic scope, and exact or confusingly similar uses with counsel before any publication decision.

The current repository and production URL retain the existing name while review is pending. The branch contains only local, reversible engineering changes. Reassess the naming evidence before undertaking any Cloudflare project, DNS record, OpenRepos claim, repository rename, public preview, or marketplace listing.
