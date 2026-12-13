# Codex Advisor v0.1.0

This release packages the engineering routing policy as a Codex skill and an offline terminal command. It includes a configurable model registry, effort recommendations, bounded escalation, verification guidance, and reversible installation.

## Install

Clone the release repository, check out `v0.1.0`, and run `bash scripts/install.sh`. Restart Codex and use `$advisor plan <task>`. Use `bash scripts/install.sh --dry-run` to preview changes. [Installation modes](installation.md)

## Compatibility and evidence

- Targets Linux, macOS, and WSL with Bash, Python 3.11+, and Codex CLI 0.177.4 or newer.
- Codex CLI 0.177.4 on WSL passed isolated user and project skill discovery, instruction prompt rendering, and uninstall verification. These tests use the real local Codex client without a model turn.
- The offline suite uses synthetic Codex and model fixtures. The release does not assert native Windows support or verified runtime compatibility for every later Codex version.

## Limitations and follow-up

Advisor recommends settings and can guide an authorized native handoff. The companion keeps the active model and reports account limits as unavailable. Availability is user-declared. Task classification uses English heuristics.

Future improvements include more field-tested Codex versions and platforms, stronger classification fixtures, and an explicitly opted-in integration with supported model metadata when portability and account consent can be preserved.
