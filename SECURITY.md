# Security policy

## Reporting

Use the repository's GitHub private vulnerability reporting page when available. Include the affected version, expected trust boundary, and a minimal synthetic reproduction. If private reporting is unavailable, open a public issue asking for a private contact channel and omit vulnerability details.

## Trust and data

- The runtime accepts task summaries as data. It runs no model process and uses no network or account API. The CLI probe executes only Codex version and help in an empty temporary home with a restricted environment. The estimator stores no prompts, source, or histories.
- User TOML holds capability declarations. Project settings use a fixed schema and cannot grant new model access, authorize delegation, or enable logging by themselves. Trust the Codex client and interpreter you place on your `PATH`.
- Native delegation requires explicit authorization in the live session and a configured read-only role. Existing sandbox and approval rules remain in effect.
- Skill installation affects the selected scope. The installer requires separate consent for global instruction edits, rejects symbolic links in managed paths, validates managed files, backs up edits, and refuses to overwrite independently modified data. Run lifecycle commands from a reviewed checkout as the intended file owner.
- Routing diagnostics are off by default. Opt-in stderr records category, risk, and action. Existing instruction backups may contain private guidance. They live in a private directory and remain after uninstall.
- Work within the project and trust settings you control. Avoid placing secrets in command-line task summaries, shell history, project TOML, or handoffs.

The current supported release line is `0.2.x`.

## Supported versions

| Version | Security fixes |
| --- | --- |
| 0.2.x | Yes |
| 0.1.x | No. Upgrade with `bash scripts/update.sh`. |
| Unreleased branches and the roadmap | No |

## Fixes and disclosure

Fixes ship as a new patch release with its own `SHA256SUMS`. Published release assets are never replaced. See [privacy and data](docs/privacy.md) for what Zolqari stores and how to delete it.
