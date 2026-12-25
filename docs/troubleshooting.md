# Troubleshooting

Run the commands on this page from the project you are working in. `./bin/zolqari` works in a checkout or a `full` archive. After an install, the same program is at `~/.agents/skills/advisor/bin/codex-advisor`.

| Symptom | Likely cause | What to do |
| --- | --- | --- |
| `zolqari requires Python 3.11 or newer.` | `python3` on `PATH` is older than 3.11 | Install Python 3.11+ and make sure `python3` resolves to it |
| `zolqari: Provide an objective from 1 to 8000 characters.` | The objective is empty or too long | Pass a short summary in quotes, or use `--stdin` |
| `zolqari: --same-failure requires --corrected.` | You reported a repeat failure without reporting a correction first | Add `--corrected` after you have made one correction |
| `zolqari: Invalid TOML in config.toml` or `... must be a table with recognized keys` | A typo, an unknown key, or a key from a newer version | Run `./bin/zolqari validate` and compare against [configuration](configuration.md) |
| `preferred_model must reference the user model registry` | The project or user config names a model that is not under `[models]` in the user config | Add the model to the user registry, or remove `preferred_model` |
| `A manual operating mode requires advisory mode` | `state.toml` was edited by hand to combine `mode = "automatic"` with a policy | Run `./bin/zolqari balanced`, or another policy command |
| `Advisor state must be a table with recognized keys` after going back to v0.1.0 | v0.1.0 does not know about the policy key | Follow the [v0.2.0 rollback steps](release-v0.2.0.md#rollback) |
| `doctor` exits 1 with `Codex CLI is missing from PATH.` | `codex` is not on an absolute `PATH` entry | Install Codex CLI 0.177.4+ or fix `PATH` |
| `doctor` reports `AGENTS.override.md may shadow the activation block.` | A non-empty override file hides the managed block in `AGENTS.md` | Uninstall with the same consent flags, then reinstall so the block goes into the active file |
| `Advisor files were edited. Preserve or reconcile them before continuing` | Files in the installed skill differ from its manifest | Keep your edits somewhere safe, compare them with a reviewed checkout, then update or uninstall |
| `Installed files differ from this checkout. Use the update command.` | A different version is already installed | Use `bash scripts/update.sh` with the same scope |
| `Pass --allow-global-instructions to consent to the global instruction edit.` | A global `--persistent` install, update or uninstall | Add the flag if you mean to edit the global instruction file |
| `Activation block would exceed Codex's default 32 KiB instruction limit.` | The instruction file is close to Codex's default limit | Shorten the instruction file, or use `--skill-only` |
| The skill does not show in the `$` picker | Codex reads skills when a session starts | Start a new session and check `/skills`. Run `doctor`. |
| Every plan says `"model": "current"` | The registry ships empty | Expected. Add confirmed models as described in [configuration](configuration.md#user-model-registry). |
| A plan looks too shallow for the task | The keyword rules did not match your wording | Use `--category`, and [report the misclassification](https://github.com/jyothiprajith1323/zolqari/issues/new?template=routing_misclassification.md) with a redacted example |
| An interrupted install or update | A filesystem transaction was cut off | See "Diagnose and recover" in [installation](installation.md#diagnose-and-recover) |

## Exit codes

`0` means success. `1` comes only from `doctor`, when it finds a problem. `2` means an input, configuration or file error. Full table: [CLI reference](cli-reference.md#exit-codes).

## Still stuck

Open a [bug report](https://github.com/jyothiprajith1323/zolqari/issues/new?template=bug_report.md) and include the Zolqari version, Codex version, OS, Python version and install scope. Remove personal paths, account data and credentials first. Do not paste raw `doctor` output, because it includes host details. Copy only the fields that matter.
