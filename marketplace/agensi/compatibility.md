# Agensi compatibility and submission status

Reviewed public creator documentation on 2026-12-13 and rechecked the packaging and website submission pages on 2026-12-19. This work prepared a free MIT skill for evaluation. No account action, submission, hosted test, terms acceptance or approval occurred.

| Requirement | Verified public guidance and package choice |
| --- | --- |
| Archive | Website upload accepts ZIP files up to 50 MB and 1,000 files. A single SKILL.md creates one skill. This ZIP contains root SKILL.md, a single optional Python file and the MIT license. |
| Frontmatter and versions | Agensi requires a name and description and can prefill version and other metadata. This package uses the marketplace slug `zolqari` and the display name Zolqari, separate from the local `advisor` skill and `codex-advisor` plugin identifiers. No existing hosted identity could be verified, so confirm the detected name in the upload preview. The generator takes the version from the planner source. A replacement ZIP enters review as an update. |
| Listing fields | The name must be unique and no longer than 60 characters. Summary is at most 300. New listings require three to six concrete capabilities and a Markdown description. The form offers compatibility, an example session, pricing, categories and tags. |
| Images | Use a square logo up to 5 MB. 512 × 512 is recommended. Up to six screenshots can be uploaded, each up to 10 MB. Public instructions did not specify exact cover or screenshot dimensions, so the kit supplies reusable sizes. |
| Links | Buyer-visible listing text cannot link to external destinations, including this website and GitHub. The Agensi listing copy omits those links. The [public demo](https://zolqari.is-a.software/playground/) is available independently. |
| MCP loading | Agensi provides skill instructions after activation and offers text supporting files on demand. Agents can fetch the Python script and run it unchanged in temporary storage where their host permits stdin and Python. |
| Input limits | The optional planner accepts at most 20,000 characters of total standard input and an `objective` of at most 8,000. It reads no more than one character past the limit. Larger or invalid requests exit with code 2, print one fixed validation message and return no routing result. |
| Scripts | Each script runs in isolation. It cannot import the skill's other files or rely on a bundled environment. Agensi recommends keeping each script's logic below 20 KB. The generator assembles the canonical local policy into one file. |
| Terminal companion | The hosted skill runtime does not install a local CLI, alter shell or Codex configuration, or provide native Codex roles. The hosted package omits these dependencies and includes instruction-only fallback. |
| Testing | Agensi advises testing with your own agent first and serves an MCP listing after it goes live. Local tests verify the standalone script and documentation constraints. Hosted behavior and the platform scan require authorized account-owner testing. |

Official references: [Packaging and limits](https://www.agensi.io/docs/packaging), [website submission](https://www.agensi.io/docs/submit-on-the-website), [MCP loading](https://www.agensi.io/docs/how-agents-load-skills), [review and approval](https://www.agensi.io/docs/review-and-approval), [updates and versions](https://www.agensi.io/docs/updates).

## Remaining submission requirements

Verify name availability, review terms as account owner, choose free pricing, select platform categories, upload the Agensi ZIP and square logo, and inspect the detected permission summary. Use the supplied local example to fill the example-session field. Validate the platform-rendered listing preview and complete the scan and creator review only after approval to submit. Browser demo links stay in the public repository and product website.
