# Zolqari v0.2.0

Release candidate. Not yet published. v0.1.0 remains the latest release.

Zolqari, formerly Codex Advisor, helps you classify engineering work, choose a verification step and decide when a repeated failure warrants escalation. It provides a deterministic planner and is compatible with Codex CLI.

## What's included

- The source checkout and full archive provide `./bin/zolqari`. `./bin/cadv` and the existing `codex-advisor` launcher remain available.
- The standalone skill remains `$advisor`. Compatible Codex clients can use the native `codex-advisor@codex-advisor-local` plugin and its `$codex-advisor:advisor` skill.
- Five archives cover the full installation, standalone skill, terminal companion, native plugin, and Agensi skill. `zolqari-agensi-0.2.0.zip` and `codex-advisor-agensi-0.2.0.zip` contain identical bytes. `SHA256SUMS` covers the archives attached to the release.

## Changes since v0.1.0

- Zolqari name, logo and the `bin/zolqari` launcher.
- Economy, Quality and Conservation policies, and a user-supplied remaining-usage percentage.
- Experimental native plugin packaging and optional specialist templates.
- Five reproducible distribution archives.
- Product website and interactive routing simulation.
- The standalone Agensi planner rejects requests over 20,000 characters before parsing them. Earlier preview builds accepted some oversized input. The limit on `objective` stays at 8,000.
- The Agensi skill is named `zolqari`. Earlier preview ZIPs used `codex-advisor`, so their bytes and checksum differ from this candidate. Local identifiers are unchanged.

## Supported environments

Bash and Python 3.11 or newer. Managed installation needs Codex CLI 0.177.4 or newer. Linux and WSL2 are tested locally. macOS runs in offline CI only. Windows outside WSL is unsupported.

## Installation and migration

Review the tagged source or the full archive before installing. From the reviewed checkout, run `bash scripts/install.sh --global --skill-only` for a new standalone install. For an existing managed install, use `bash scripts/update.sh --global`, or pass the same `--project` directory used for the original installation. `install.sh` refuses to overwrite a different installed version, so use `update.sh` to upgrade. Leave existing configuration paths, skill names and plugin identifiers in place. [Installation, updating and rollback](https://github.com/jyothiprajith1323/zolqari/blob/v0.2.0/docs/installation.md)

Verify downloaded ZIP files in the same directory as `SHA256SUMS` with `sha256sum --check --ignore-missing SHA256SUMS`.

## Rollback

To return to v0.1.0, run `bash scripts/uninstall.sh` with the same scope from the v0.2.0 checkout, then `bash scripts/install.sh --skill-only` from a v0.1.0 checkout with that scope. Add `--persistent` again if you used it. Before uninstalling, if you saved `economy`, `quality` or `conservation`, run `./bin/zolqari balanced` in the same project. v0.1.0 cannot read a saved preset and reports `Advisor state must be a table with recognized keys`. Also remove any `policy` entry from your TOML files. User configuration files are otherwise kept.

## Compatibility and limitations

The terminal companion and standalone planner recommend settings. Apply supported model changes through the runtime. Native plugin and specialist behavior depends on the Codex client. The website playground simulates the routing policy locally. The native plugin and specialist roles are experimental. The planner makes no model calls and does not switch models, read account quotas or measure savings. The Agensi ZIP passed local integrity and isolated planner checks. Hosted Agensi testing, platform scan and review are pending.

[Website](https://zolqari.pages.dev/) · [Interactive playground](https://zolqari.pages.dev/playground/) · [GitHub repository](https://github.com/jyothiprajith1323/zolqari) · [Historical v0.1.0 release](https://github.com/jyothiprajith1323/zolqari/releases/tag/v0.1.0)
