# Changelog

## 0.2.0

- Zolqari branding and a `bin/zolqari` launcher for the source checkout and full archive. Existing `cadv`, installed command, skill and plugin identifiers remain compatible.
- Native Codex plugin distribution for clients that support native plugins, plus separate full, standalone skill, terminal companion and Agensi archives.
- Economy, Quality and Conservation policies with a user-supplied remaining-usage percentage.
- Static product documentation and an interactive browser routing simulation.
- Fixed: the standalone Agensi planner accepted some requests larger than its read size. Input over 20,000 characters is now rejected.
- The Agensi skill is named `zolqari`.

[Release notes and migration instructions](docs/release-v0.2.0.md)

## 0.1.0

- Portable `advisor` skill with explicit invocation and optional persistent Codex guidance.
- Offline task classification, model and effort recommendations, verification checks, and bounded escalation.
- User model registry, project TOML overrides, and a terminal companion.
- Idempotent lifecycle commands with opt-in global instruction changes, backups, ownership checks, and dry runs.
- Isolated Codex discovery and prompt-activation checks, simulated routing scenarios, and CI for Linux and macOS.

[Release notes](docs/release-v0.1.0.md)
