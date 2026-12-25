# File map

Every maintained directory, plus the components whose purpose is not obvious from their names.

## Top level

| Path | Purpose |
| --- | --- |
| `README.md` | Short introduction, first command, examples and links |
| `CHANGELOG.md` | Release history. New work goes under `Unreleased`. |
| `CONTRIBUTING.md`, `SECURITY.md`, `LICENSE` | Contribution rules, vulnerability reporting, MIT license |
| `plugin.json` | Manifest for the native Codex plugin (`codex-advisor`, version 0.2.0). Used by `scripts/package_plugin.py`. |
| `.gitignore` | Excludes generated website output, the download ZIPs and local package builds |

## `bin/`: checkout launchers

| File | Purpose |
| --- | --- |
| `bin/zolqari` | Sets `ADVISOR_INVOKED_AS=zolqari`, so help and errors say `zolqari`, then runs `bin/codex-advisor` |
| `bin/codex-advisor` | Runs `skills/advisor/bin/codex-advisor` |
| `bin/cadv` | Short alias kept for compatibility |

## `skills/advisor/`: the shipped skill

This is the unit that gets installed. Its file list is fixed in `FILES` in `skills/advisor/scripts/integration.py` and checked by `scripts/check.py`.

| Path | Purpose |
| --- | --- |
| `SKILL.md` | Instructions for the skill host. Its `name: advisor` is the `$advisor` picker entry. |
| `bin/codex-advisor` | Runs `python3 -I -B scripts/main.py` |
| `scripts/main.py` | Argument parsing, subcommands, JSON output and exit codes |
| `scripts/policy.py` | Classification rules, effort floors, escalation, model matching, usage thresholds, the native handoff gate |
| `scripts/config.py` | Strict TOML loading, layer precedence, the model registry and `state.toml` writes. Holds `VERSION`. |
| `scripts/integration.py` | Codex discovery paths, the `doctor` probe, the install manifest, the plugin cache, host resources, MCP inventory |
| `references/handoff.md` | Protocol for a failure or handoff, read by the skill on a repeated failure |
| `references/agents/*.toml` | Optional read-only specialist role templates. Experimental, and never installed automatically. |

## `scripts/`: lifecycle and packaging

| File | Purpose |
| --- | --- |
| `install.sh`, `update.sh`, `uninstall.sh` | Thin wrappers around `manage.py` |
| `manage.py` | Install, update and uninstall with staging, ownership manifests, backups, consent for global edits, and a workspace lock |
| `check.py` | Validates the skill frontmatter and checks the bundle matches its inventory |
| `package_marketplace.py` | Builds the five release archives, the Agensi alias and `SHA256SUMS` |
| `package_plugin.py` | Exports the native plugin marketplace directory |

## `tests/`

| File | Purpose |
| --- | --- |
| `test_*.py` | Unittest suites run by CI. See the [developer guide](development.md#tests). |
| `fixtures.py` | Synthetic model registry and a fake `codex` executable |
| `scenarios.py` | Generates or checks `docs/scenarios.md` |
| `benchmark_routing.py` | Planner throughput and memory on synthetic inputs. No model calls. |
| `live_codex.py`, `live_native.py`, `live_model_fixture.py` | Manual tests against a real Codex CLI. Not run in CI. |

## `marketplace/`: distribution metadata

| Path | Purpose |
| --- | --- |
| `metadata.json` | **Source of truth** for the display name, URLs, tagline and `publishedRelease`. Read by the website build, the packager and `website/tests/docs-links.test.mjs`. |
| `agensi/skill.md`, `agensi/route_entrypoint.py` | Template and entry point for the standalone Agensi skill. The entry point is combined with `policy.py` into `scripts/route.py`. |
| `agensi/compatibility.md` | Agensi packaging requirements and status |
| `agensi/REBRANDING_EMAIL_DRAFT.md` | An unsent draft. Not for publication without owner approval. |
| `installation.md`, `listing.md`, `capabilities.md`, `compatibility.md`, `privacy.md`, `preview-examples.md` | Copy and guides for marketplace listings |
| `assets/README.md` | Where the icon, cover, social images and screenshots are, plus font licenses |
| `packages/README.md` | Placeholder for local package builds. The ZIPs here are gitignored. |

## `website/`: static Astro site

| Path | Purpose |
| --- | --- |
| `astro.config.mjs`, `site.config.mjs` | Astro config. `site.config.mjs` derives the origin and base path from `ADVISOR_SITE_URL` or from `metadata.json`. |
| `src/pages/` | Routes, including the `[section].astro` content pages, `docs/`, `404`, `robots.txt` and `sitemap.xml` |
| `src/lib/simulate.mjs` | The browser simulation of the policy, driven by data generated from the Python planner |
| `src/data/` | Page content and product copy. `generated/` is created by `scripts/export.py` and is gitignored. |
| `scripts/export.py` | Exports policy patterns and parity fixtures, and rebuilds the download ZIPs |
| `scripts/serve.py` | Local static server for the built `dist/` |
| `scripts/capture.mjs` | Screenshot capture |
| `scripts/benchmark.py` | Lighthouse comparison between builds |
| `tests/policy.test.mjs` | Parity between the browser simulation and the Python planner |
| `tests/browser/site.spec.ts` | Playwright navigation, accessibility and headers suite |
| `public/_headers` | Cloudflare static security and cache headers |
| `public/screenshots/` | Screenshots of the real site, used by the README and listings |

## `docs/`

| Path | Purpose |
| --- | --- |
| `README.md` | Documentation index |
| `installation.md`, `configuration.md` | Packaged inside the `full` archive. Leave them as released, so that site-built ZIPs keep matching the release checksums. Put new material in `downloads.md` and `settings.md`. |
| `scenarios.md` | Generated. Do not edit by hand. |
| `release-v*.md` | Release notes. Historical: never rewrite them. |
| `branding/` | Historical records of the rename and the first deployment. Files whose status changed carry a **Superseded** note. |
| `launch/` | Draft launch and promotion kit. Nothing in it may be posted without owner approval. |

## `.github/`

| Path | Purpose |
| --- | --- |
| `workflows/ci.yml` | Tests on Linux and macOS, ShellCheck, gitleaks |
| `workflows/pages.yml` | Website build and browser checks, plus the manual GitHub Pages mirror deploy |
| `ISSUE_TEMPLATE/` | Templates for bugs, feature requests and routing misclassifications |
| `pull_request_template.md` | PR checklist |
