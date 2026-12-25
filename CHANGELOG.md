# Changelog

## Unreleased

Website rebrand (no change to the planner, installer or release archives):

- New logo: a Z whose top stroke is a three-step effort meter, on a violet-to-amber tile. Favicon, wordmarks, social and marketplace images updated.
- New look: deep ink and soft lavender themes, gradient accents, glass header, animated hero background, scroll reveals and an animated effort meter in the simulator. Motion stops with reduced-motion settings.
- The hero no longer moves when web fonts load, at any width from 320 to 1023 px. The page sends `Strict-Transport-Security`.
- Lighter motion: decorative animations use only transform and opacity, the logo animates on hover, and the hero glow has a fixed size (no layout shift).

Documentation (no change to the planner, the installer or the release archives):

- Shorter README with a captured first-command output, examples, limitations and a documentation index.
- New pages: CLI and skill reference, settings precedence and policies, downloads and checksum verification, privacy and data deletion, troubleshooting, developer guide, deployment and rollback, file map, claims and evidence, and a roadmap marked as unreleased.
- Updated architecture (execution flow, data boundaries, fallback, retry limits and parallelism) and the compatibility matrix (status and versions tested).
- Superseded notes added to outdated records in `docs/branding/`.
- Issue template for routing misclassifications, and updated bug, feature and pull request templates.
- `website/tests/docs-links.test.mjs` checks documentation links and that "current stable" mentions match the published release.
- Draft launch kit in `docs/launch/`, not to be published without owner approval.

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
