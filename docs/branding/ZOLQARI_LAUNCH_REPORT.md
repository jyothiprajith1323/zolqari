# Zolqari launch checkpoint

> **Superseded (2026-12-24).** Historical record from before publication. The repository was renamed and the site is live at https://zolqari.pages.dev/. For current status, see [deployment](../deployment.md) and the [launch kit](../launch/README.md).

**Status:** Local branding complete. Production publication is on hold at the project owner's direction until the outstanding registry results are available.

| Deliverable | Status and evidence |
| --- | --- |
| Naming investigation | The USPTO wordmark search and combined class 9 and 42 query showed no results for Zolqari and the checked variants. Earlier EUIPO basic results showed zero for the exact name and Zolkari. The EUIPO advanced page timed out, and TMview did not resolve. WIPO and India still require manual access. [Queries, limitations and manual steps](NAME_CLEARANCE_REPORT.md#phase-16-class-specific-follow-up) |
| Legal limitations | Related marks and prior rights could exist in jurisdictions or services outside the completed queries. No legal clearance determination has been made. The project owner selected Zolqari (zol-KAR-ee) and explicitly opted to wait before publication. |
| Repository and current public site | [Existing GitHub repository](https://github.com/jyothiprajith1323/codex-advisor) and [existing GitHub Pages site](https://jyothiprajith1323.github.io/codex-advisor/). The source retains these verified URLs. The staged slug is `zolqari`. Existing local commits and release tags are preserved. |
| Cloudflare and playground | The root-path preview builds locally. Production project, actual `pages.dev` URL and new production playground URL await the gate. The [existing public playground](https://jyothiprajith1323.github.io/codex-advisor/#demo) remains available. |
| OpenRepos and custom domain | The read-only register and reserved list showed no claim or reservation for `zolqari.sourcepage.io` and no existing claim for either repository spelling. The provider recognizes `sourcepage.io` and `pages.dev` targets. The snapshot reserves nothing. Registration has no PR or terms acceptance. |
| DNS, HTTPS and production performance | Proposed-domain DNS and HTTPS and Zolqari production Lighthouse measurements are not yet available. The expected hostname used to check the local canonical metadata was a staging input. |
| Branded artifacts | The source contains a geometric dot-matrix Z, updated wordmarks and favicon, 512px icon, cover, social previews, and captured website screenshots. [Artwork and screenshots](../../marketplace/assets/README.md) |
| Installation and package compatibility | The source checkout and full archive provide `bin/zolqari`. `bin/cadv`, the existing CLI, installer ownership manifests and runtime skill/plugin identifiers remain compatible. The generated Agensi ZIP is `website/public/downloads/codex-advisor-agensi-0.2.0.zip`. The ZIP displays Zolqari while retaining its validated skill ID and standalone planner. Hosted marketplace testing remains unverified. [Package guide](../../marketplace/installation.md) |
| Agensi email | [Unsent draft](../../marketplace/agensi/REBRANDING_EMAIL_DRAFT.md). The production URLs remain placeholders until verified. |
| Remaining manual actions | Complete and share the outstanding official registry records. Once reviewed, authorize the publication decision. Cloudflare authorization, if required, uses its official login or GitHub app flow. OpenRepos terms and PR submission need separate approval. |
| Rollback and ongoing costs | Existing production remains in service while staging stays local. If a later migration fails, retain the prior GitHub deployment and use the prior host metadata and tagged installation. Conditional estimate is USD 0/month within the selected free-plan limits. No new infrastructure charges were incurred by this phase. [Exact post-gate deployment and rollback](HOSTING_AND_ROLLBACK.md) |

## Local verification

- Three package tests, ten installer tests and skill inventory checks passed.
- All 2,700 routing comparisons passed. Astro type checking returned zero diagnostics, and the static build produced all ten pages.
- Parsed the staged artifact to verify its configured canonical and Open Graph URLs, asset paths, image dimensions, and the packaged brand and unchanged Agensi ID.
- Seven targeted Chromium tests passed, covering 390px and 1440px layouts, the playground, keyboard and theme handling, dark and light accessibility checks, all ten routes, the custom 404, package delivery and the static headers artifact.
- Lighthouse 13.6.0, local mobile root preview: performance **81** and **84** in two runs, with accessibility, best practices and SEO at **100** in both. A same-machine run of commit `8759d5e` scored **89** performance and **100** in the other categories. Device benchmark indices were 737.5 and 784.5 (Zolqari) and 639 (comparison), versus 1105 for the previous 98-performance checkpoint. The CSS and playground JavaScript hashes are unchanged and LCP was 0.9 s in the isolated Zolqari run and comparison. These lab runs do not establish parity with the earlier 98 or a production score.
