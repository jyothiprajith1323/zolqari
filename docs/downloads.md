# Downloads and installation matrix

This page adds to [installation](installation.md), which covers scopes, update, uninstall and recovery.

## Release archives

The [v0.2.0 release](https://github.com/jyothiprajith1323/zolqari/releases/tag/v0.2.0) attaches five archives, an Agensi upload alias and `SHA256SUMS`. The archive names keep the `codex-advisor-` prefix. The contents come from `build()` in `scripts/package_marketplace.py`.

| Archive | Contents | Needs | How to use it | Status |
| --- | --- | --- | --- | --- |
| `codex-advisor-full-0.2.0.zip` (or `git clone --branch v0.2.0`) | The `advisor` skill, `bin/zolqari`, `bin/codex-advisor`, `bin/cadv`, the install, update and uninstall scripts, and the installation and configuration docs | Bash, Python 3.11+, and Codex CLI 0.177.4+ for a managed install | `bash scripts/install.sh --global --skill-only` | Released |
| `codex-advisor-skill-0.2.0.zip` | Only the `advisor` skill folder | A skill host. Python 3.11+ for the helper. | Copy `advisor/` into `~/.agents/skills/` or `<project>/.agents/skills/`. A copy made by hand has no ownership manifest, so `update.sh` and `uninstall.sh` do not manage it. | Released |
| `codex-advisor-companion-0.2.0.zip` | The planner (`advisor/bin` and `advisor/scripts`) | Python 3.11+ | `advisor/bin/codex-advisor plan '<task>'` | Released |
| `codex-advisor-native-0.2.0.zip` | A native Codex plugin marketplace | A Codex client with `codex plugin` commands | `codex plugin marketplace add <dir>`, then `codex plugin add codex-advisor@codex-advisor-local` | Experimental |
| `codex-advisor-agensi-0.2.0.zip`, and `zolqari-agensi-0.2.0.zip` with identical bytes | Standalone `zolqari` skill: `SKILL.md`, `scripts/route.py` and `LICENSE` | A skill host. Python 3.11+ is optional. | Agensi upload | Hosted testing pending |

## Platforms

| Platform | Status |
| --- | --- |
| Linux x86_64 | Supported. Covered by CI and local tests. |
| WSL2 | Supported. Live discovery with Codex CLI 0.177.4 was tested locally. |
| macOS | Offline CI only. Live integration not exercised. |
| Windows outside WSL | Unsupported |

## Verify checksums

Download `SHA256SUMS` from the same release and put it in the same folder as the archives:

```sh
sha256sum --check --ignore-missing SHA256SUMS          # Linux and WSL
shasum -a 256 --check --ignore-missing SHA256SUMS      # macOS
```

Each line should end in `OK`. If any archive fails, do not extract it. Download it again from the release page, and if it still fails, [open an issue](https://github.com/jyothiprajith1323/zolqari/issues). Get hashes only from the release's own `SHA256SUMS`. Do not copy them from other documents.

The website serves copies under `/downloads/`. `website/scripts/export.py` rebuilds them from the checked-out sources on every site build, so they match the release only while the packaged files (`skills/advisor/**`, `bin/*`, the lifecycle scripts, `docs/installation.md`, `docs/configuration.md`, `marketplace/agensi/*`, `LICENSE`) are unchanged since the tag. If a website copy does not match the release `SHA256SUMS`, use the release asset and report the mismatch.
