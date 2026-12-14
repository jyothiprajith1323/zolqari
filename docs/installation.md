# Installation and removal

Use Bash, Python 3.11+, and Codex CLI 0.177.4+. The Python standard library is the only runtime dependency. The installer detects Linux, macOS, or WSL and probes the Codex executable on your `PATH` using an empty temporary home. It uses the documented user and project skill roots. [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills)

Get the tagged source from the [Zolqari release history](https://github.com/jyothiprajith1323/zolqari/releases), or review the [install guide and preview downloads](https://zolqari.pages.dev/install/) for the development checkout.

| Mode | Command | Destination |
| --- | --- | --- |
| User-wide skill only (default) | `bash scripts/install.sh --global --skill-only` | `~/.agents/skills/advisor` |
| Project skill only | `bash scripts/install.sh --project /path/to/project --skill-only` | `/path/to/project/.agents/skills/advisor` |
| Project persistent | `bash scripts/install.sh --project /path/to/project --persistent` | Project skill plus the active project instruction file |
| User-wide persistent | `bash scripts/install.sh --global --persistent --allow-global-instructions` | User skill plus the active instruction file in `$CODEX_HOME` or `~/.codex` |

Add `--dry-run` to preview a command. Quote paths containing spaces. Run `./bin/zolqari` from the current checkout or full archive. The installed skill retains `bin/codex-advisor`, and the checkout-relative `bin/cadv` alias still works. Use `./bin/codex-advisor` in the historical v0.1.0 checkout. Both the checkout and installed launchers accept `--project DIRECTORY` before the subcommand to evaluate configuration from another directory.

Persistent activation appends a marked block to the nonempty `AGENTS.override.md` or to `AGENTS.md`. Codex reads instructions when constructing session context. Restart Codex after changing them. A project instruction chain has a byte limit. Advisor checks the target file against the default 32 KiB limit and leaves Codex's configured limits and trust settings in place. [Codex instruction precedence](https://learn.chatgpt.com/docs/agent-configuration/agents-md)

## Update

Fetch the intended tagged checkout using your normal Git workflow. Review it, then run the update command:

```sh
bash scripts/update.sh --global
bash scripts/update.sh --project "/path/to/my project"
```

Update preserves user and project TOML and the existing activation block. Add `--persistent` to introduce an activation block or restore a missing one. Global instruction edits require `--allow-global-instructions` on that invocation. Reinstalling an identical bundle is a no-op. An edited or unknown bundle file blocks replacement until you reconcile the changes.

## Uninstall

```sh
bash scripts/uninstall.sh --global
bash scripts/uninstall.sh --global --allow-global-instructions  # when removing the global instruction block
bash scripts/uninstall.sh --project "/path/to/my project"
```

The uninstaller works after Codex is removed. It verifies ownership and integrity, removes the managed skill, and removes the exact managed instruction block. Surrounding instructions, user preferences, and backups are preserved. If Advisor created the instruction file and it becomes empty, the file is removed. A pre-existing empty file is preserved.

## Diagnose and recover

- Run `./bin/codex-advisor doctor` from the relevant project. It exits with status 1 when the CLI is unsupported, configuration fails validation, no managed installation is found, or an installation has a problem.
- If an edited marker or unknown file prevents an update or removal, retain the edits and compare the installed files with a reviewed checkout. Remove the exact marked block or reconcile the files manually.
- Use the same `CODEX_HOME` for update and uninstall that you used to install user-wide activation. The skill discovery root stays under `$HOME/.agents/skills`.
- Backups are under `${XDG_CONFIG_HOME:-$HOME/.config}/codex-advisor/backups/`. Restore only the relevant content after comparing current instructions and subsequent edits.
- For an interrupted filesystem transaction, inspect `.advisor-transaction-*` under the affected `.agents` directory and the private backup directory. If `skills/advisor` is missing and `previous` matches the intended saved installation, move it back and rerun `doctor`. If the installed bundle exists and the instruction block is missing, rerun the install or update with `--persistent` and the required consent.
- A new `AGENTS.override.md` can shadow prior activation. Remove the old managed block with the uninstaller, using the required consent, then reinstall into the current instruction file.
