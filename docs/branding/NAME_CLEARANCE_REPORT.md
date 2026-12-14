# Naming and trademark screening

## Superseded TernRelay proposal

**Search date:** 2026-12-13 UTC

**Publication decision:** **BLOCKED**. Tern, a product for orchestrating AI coding agents, publicly uses the spoken and spaced form **Tern Relay**. The proposed unspaced spelling preserves the same words and pronunciation. A second developer-tool project already uses **tern-relay**. This historical finding was superseded by the project owner’s decision to reject TernRelay as the public identity.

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

## Phase 15 naming recovery

**Search date:** 2026-12-13 UTC.

**Decision:** TernRelay is rejected as the public identity. **Zolqari** is the recommended replacement, with **Elqovin** and **Relyvex** as backups. The recommendation is a preliminary screen. Public changes require explicit approval of a candidate.

### Preliminary batch screen

Searched each proposed name as an exact web phrase with software, AI, developer tooling and trademark terms. Clear exact-name conflicts were removed before detailed registry work. For survivors, grouped word-break/spelling variants and likely phonetic spellings. Scoped listing queries searched Agensi, skills.sh and Claude plugin pages for the original batch and the shortlist. Their indexed results did not surface an exact listing for the finalists. Their live or account-gated catalogs were not exhaustively checked.

The exact slug check used GitHub repository-name search and an account or organization lookup, npm registry metadata, PyPI project JSON, crates.io crate metadata, Verisign .com RDAP, the OpenRepos register and reserved list, and a public DNS CNAME query for each `sourcepage.io` label. These observations are point-in-time checks. A lookup response does not reserve a name. [GitHub search](https://github.com/search), [npm registry](https://registry.npmjs.org/), [PyPI](https://pypi.org/), [crates.io](https://crates.io/), [Verisign RDAP](https://rdap.verisign.com/com/v1/), [OpenRepos register](https://github.com/openrepos-org/register).

| Original name | Disposition | Evidence that affected the decision |
| --- | --- | --- |
| Veytrix | Reject | Exact use by a software/AI studio and a consultancy advertising agentic AI. [Veytrix Tech](https://veytrix.tech/), [Veytrix Technologies](https://www.veytrix.co.uk/) |
| Orqiven | Hold outside shortlist | The exact .com exists in RDAP. The screen did not establish a conflicting software product or verify the domain operator's business. The name also has uncertain pronunciation and weaker exact-domain evidence than the leading candidates. [Registry record](https://rdap.verisign.com/com/v1/domain/orqiven.com) |
| Routiqo | Reject | Prior exact product use and multiple exact GitHub repository names. The product's closure notice leaves residual brand-use and rights questions. [Product closure notice](https://routiqo.app/closed/), [GitHub exact-named project](https://github.com/devansh6291/Routiqo) |
| Kernivo | Reject | Existing exact-name developer application platform with MCP support. [Kernivo](https://kernivo.dev/) |
| Nexvyr | Reject | Exact name used for commercial scheduling and management software. [Nexvyr](https://www.agendanexvry.com.br/) |
| Tavriq | Reject | Exact name used for AI automation and a near-homophone used for agent infrastructure and coding-agent tools. [Tavriq developer profile](https://github.com/tavriq), [Tavric Labs](https://github.com/tavric-labs) |
| Relyvex | Advance with caution | The adjacent spelling **ReliveX** is used for consumer wellness devices. The exact Relyvex .com exists. No software overlap was found in the reviewed sources. [Commercial use](https://relivex.com/en-gb/pages/company-legitimacy), [Registry record](https://rdap.verisign.com/com/v1/domain/relyvex.com) |
| Veyrune | Reject | Exact public use for browser game software and close **Vairune** use for an AI memory product. [Veyrune software project](https://github.com/umangvijay/VeyRune), [Vairune](https://www.vairune.com/) |

The eight original slugs all returned HTTP 404 in the exact npm, PyPI and crates.io lookups and HTTP 200 in .com RDAP. The available package identifiers did not override commercial conflicts. Of the new names, **Juvrilo** was set aside because an exact storefront already uses it. **Kelzuni** was set aside because results associated that string with reported phishing URLs on the intended hosting platform. Neither was pursued in trademark registries. [Juvrilo storefront](https://shop.tiktok.com/us/pdp/gothic-rose-skull-building-set-abs-material-collectors-gift/1732849246850093658), [Kelzuni indexed rule](https://dev.evebox.org/pub/julioliraup/antiphishing/6039968).

### Ranked shortlist

Scores are comparative judgments on a 0–10 scale, multiplied by the specified weights. Trademark scores discount missing jurisdictions and incomplete class review. A material conflict would disqualify a candidate regardless of score.

| Rank | Candidate | Commercial 30% | Trademark 30% | Distinctiveness 15% | Pronunciation 10% | Repo/package 10% | Free subdomain 5% | Weighted / 100 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | **Zolqari** · zol-KAR-ee | 9 | 7 | 9 | 7.5 | 9 | 8 | **82.0** |
| 2 | **Elqovin** · el-KOH-vin | 8.5 | 6.5 | 8.5 | 7.5 | 9 | 8 | **78.25** |
| 3 | **Relyvex** · reh-LIH-veks | 7 | 5 | 8 | 8.5 | 9 | 8 | **69.5** |

Zolqari is seven letters, separates the identity from model providers, makes a short lowercase command or listing slug, and has fewer substantive adjacent uses than the backups. The expected `q`/`k` spelling ambiguity was checked using `Zol Qari`, `Zolkari`, and `Zolcari`. Results found name/handle references rather than a material software use in the reviewed results. Elqovin's searches included `El Qovin`, `Elkovin`, and `Elcovin`. Elcovin appears in a Colombian industry directory for PVC resin, with no verified registry owner or current status. Relyvex variants included `Rely Vex`, `Relivex`, and `Relivexx`. Its close wellness-device spelling makes it the weaker backup. [Zolkari name reference](https://namesdir.com/S_Zolkar), [Elcovin industry directory](https://acoplasticos.org/wp-content/uploads/2023/12/PEC-2023_compressed.pdf#page=200), [ReliveX](https://relivex.com/en-gb/pages/company-legitimacy).

All three finalists returned no name matches in GitHub repository search, HTTP 404 for the same GitHub account slug and each exact package identifier, and no CNAME answer, merged claim or reserved label for their preferred `sourcepage.io` name. Zolqari and Elqovin returned HTTP 404 from .com RDAP. Relyvex returned 200. No `pages.dev` hostname is assigned. The future OpenRepos application needs its actual Cloudflare hostname and the project's published badge. OpenRepos permits one free claim per eligible project. [Registrar lookup for Zolqari](https://rdap.verisign.com/com/v1/domain/zolqari.com), [OpenRepos rules](https://github.com/openrepos-org/register), [OpenRepos terms](https://openrepos.org/terms).

### Finalist trademark screen and manual follow-up

The focus is Nice class **9** for downloadable software and **42** for software services. Also check related goods and services and unfiltered matches for the listed variants. Capture the authority, mark, applicant or owner, serial/registration ID, status, dates, classes, goods/services, and a direct public link for each relevant result.

| Jurisdiction | Observed access and exact follow-up |
| --- | --- |
| USPTO | The Wordmark form opened and accepted candidate inputs, but stable result counts were not verified. The separate RELIVEX docket was verified. For manual follow-up, use Wordmark for the individual spellings. Then use expert mode with `CM:"Zolqari"`, `CM:"Zolkari"`, and analogous terms for the backups, both unfiltered and with `AND IC:(009 042)`. Review related classes and open plausible matches in TSDR. [USPTO search](https://tmsearch.uspto.gov/), [official search guide](https://www.uspto.gov/trademarks/search/federal-trademark-searching) |
| WIPO | The Global Brand Database presented an anti-bot challenge. Open the official portal in a browser, complete the challenge, search under Brand Name for each exact and phonetic variant, then apply Nice classes 9 and 42 in turn. Also check unfiltered similar results and open candidate records for status and designated territories. [WIPO Global Brand Database](https://branddb.wipo.int/) |
| EUIPO and TMview | The official EUIPO basic results showed zero trade marks for Zolqari, Zolkari, Elqovin, Elkovin, Elcovin, Relyvex and Relivex. These were unfiltered basic queries. For class validation, use Advanced search → Trade marks, search the mark name in exact and similar modes, and apply Nice classes 9 and 42. In TMview choose the relevant offices or territories and repeat the searches. TMview did not resolve in the prior browser check and its coverage remains pending. [EUIPO Zolqari result](https://euipo.europa.eu/eSearch/#basic/1+1+1+1/100+100+100+100/Zolqari), [EUIPO search tools and TMview link](https://www.euipo.europa.eu/en/search-ip) |
| India | The IP India public portal requires CAPTCHA and OTP. Complete both in the portal, then search Wordmark and Phonetic for each candidate/variant, separately in classes 9 and 42. Open plausible matches to capture the proprietors and goods/services. Share public records and serial numbers only. [Indian Trade Marks Registry](https://tmrsearch.ipindia.gov.in/tmrpublicsearch/) |

The USPTO opposition docket verifies that **JS Commerce Group LLC** asserted the **RELIVEX** application **99678353**. The class-based filing source lists class **10**, including electric and other massage apparatus. The docket records **RELIVEX MASSAGER** application **99619636** as abandoned after the opposition decision. TSDR is the source for the current status of 99678353. Third-party status snapshots differ, so this screen makes no registration claim for it. The name similarity warrants keeping Relyvex below the two coined alternatives, even though the identified goods differ from the proposed tooling. [Official TTAB docket](https://ttabvue.uspto.gov/ttabvue/v?pno=91309235&pty=OPP), [official TSDR status record](https://tsdr.uspto.gov/#caseNumber=99678353&caseSearchType=US_APPLICATION&caseType=DEFAULT&searchType=statusSearch), [filed goods and class](https://trademarks.justia.com/996/78/relivex-99678353.html).

### Publication gate

Approval is required for one public identity before repository renaming, Cloudflare project creation, marketplace publication, or subdomain registration. Registry searches with pending access and class filters remain scope limits. No claim of legal clearance is made. The approved identity will replace the public display values in the [canonical configuration](IDENTITY_CONFIGURATION.md); the current installation and runtime IDs remain compatible. The current public repository and site continue under Codex Advisor.

## Phase 16 class-specific follow-up

**Search date:** 2026-12-13 UTC. **Selected identity:** Zolqari (zol-KAR-ee). The project owner chose to wait for the outstanding registry results before publication.

| Registry | Phase 16 result |
| --- | --- |
| USPTO | The public search UI showed **No results found** for the exact wordmark `Zolqari`, the class-specific expression `CM:(zolqari OR zolkari OR zolcari OR "zol qari") AND IC:(009 042)`, and the unfiltered spelling expansion `CM:(zolkari OR zolcari OR zolkary OR "zol qari")`. No relevant record was identified in those queries. [USPTO search](https://tmsearch.uspto.gov/) · [USPTO field-tag guide](https://www.uspto.gov/trademarks/search/federal-trademark-searching) |
| EUIPO and TMview | EUIPO's advanced trademark page timed out. The TMview hostname did not resolve in the browser. The previous basic zero results do not substitute for the class-specific and broader checks. [Official EU search tools](https://www.euipo.europa.eu/en/search-ip) |
| India | CAPTCHA and OTP require the account holder. In Public Search, finish both, then open **Wordmark**. Search `ZOLQARI`, `ZOL QARI`, `ZOLKARI` and `ZOLCARI` one at a time in class 9 and again in class 42. Repeat in **Phonetic** mode. [India Trade Marks Registry](https://tmrsearch.ipindia.gov.in/tmrpublicsearch/) |
| WIPO | The Global Brand Database browser challenge requires manual access. In **Brand Name**, use **Match exact expression**, **Fuzzy**, and **Phonetic** for Zolqari and the same variants. Apply Nice class 9 and class 42, then do an unfiltered pass to catch related goods outside those classes. [WIPO search](https://branddb.wipo.int/en) · [WIPO search strategy guide](https://www.wipo.int/documents/d/global-brand-database/docs-en-user-guide.pdf#page=11) |

If EU access is available in a regular browser, open **eSearch plus → Advanced search → Trade marks**, query the mark name with exact and contains matching, and run class 9 and class 42 separately. In TMview repeat these terms in the mark-name search, including EUIPO and relevant national offices. Save the result counts and any relevant official record IDs, owners, status, filed classes and goods/services. Public result links or redacted screenshots are sufficient. Credentials, OTPs and session data are unnecessary.

No material conflict was identified in the completed Zolqari searches. The incomplete jurisdictions can still contain similar marks or prior rights. The local product assets are ready for review. The public repository, hosting and domain remain at the publication gate.

## Phase 17 evidence intake

**2026-12-14 UTC:** No new manual trademark results were supplied. The completed USPTO class 9 and 42 checks and EUIPO basic check remain on record. The EUIPO advanced, TMview, WIPO and India searches remain incomplete. Accept public result counts, record URLs, registration details or redacted screenshots for review. The chosen name remains Zolqari and publication remains on hold. [Outstanding search instructions](#phase-16-class-specific-follow-up)

## Phase 18 launch gate

**14 December 2026 UTC · PENDING OWNER DECISION.** The project owner supplied an independent screening update. The prior completed USPTO searches and EUIPO basic searches remain on record. The supplementary public web search reported no relevant software trademark conflict for Zolqari. This is preliminary screening evidence.

| Source | Independently reported access and result |
| --- | --- |
| EUIPO advanced search | Inaccessible through web retrieval. Classes 9 and 42 remain unverified. [EUIPO search tools](https://www.euipo.europa.eu/en/search-ip) |
| TMview | Inaccessible through web retrieval. Classes 9 and 42 remain unverified. [TMview](https://www.tmdn.org/tmview/) |
| WIPO Global Brand Database | The official site opened. ALTCHA browser verification prevented retrieval of registry results. [WIPO search](https://branddb.wipo.int/en) |
| Indian Trade Marks Registry | The official registry opened. CAPTCHA and email or mobile OTP authentication prevented the searches from being run. [Indian public search](https://tmrsearch.ipindia.gov.in/tmrpublicsearch/) |

These four access failures have no verified result counts. Similar marks or prior rights could still exist in the unchecked sources. Formal legal clearance has not been obtained. Publication remains on hold pending the owner's explicit decision on whether to proceed with these gaps or defer for further registry or counsel review. [Outstanding search instructions](#phase-16-class-specific-follow-up) · [Consolidated publication decision](PUBLICATION_APPROVAL_DRAFT.md)

### Owner confirmation and final naming decision

**AUTHORIZED.** The owner reports previously completing manual searches in EUIPO, TMview, WIPO and the Indian Trade Marks Registry and finding no registrations under the name Zolqari. This is user-confirmed preliminary screening evidence. The underlying queries, class filters and registry records were not supplied for independent verification. The earlier web retrieval failures retain their separate status, and the completed USPTO and EUIPO basic-search results remain on record.

The owner acknowledged the remaining uncertainty and explicitly approved Zolqari for publication. Similar marks, prior rights and unregistered uses remain possible. Formal legal clearance has not been established.
