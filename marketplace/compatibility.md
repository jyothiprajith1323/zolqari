# Marketplace compatibility

- **Standalone Codex skill:** tested archive layout, Bash/Python launcher compatible with Codex skill discovery. Preserve the complete `advisor` directory.
- **Terminal companion:** Python 3.11+ and Bash. No active model, account key or installed skill is needed to use `plan`.
- **Native plugin:** experimental local marketplace import. Requires a compatible Codex CLI with native plugin commands. Keep the marketplace directory available.
- **Agensi:** see the [submission and runtime compatibility report](agensi/compatibility.md). Hosted execution and platform approval are pending.
- **Shared hosting:** underlying advisor engine remains a local planner. The static product preview runs in the browser, rather than exposing a planner service.
