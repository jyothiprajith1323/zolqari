# Privacy, data retention and deletion

This page covers v0.2.0 of the terminal planner and the managed skill. Evidence for each statement is in [claims and evidence](claims.md).

## What Zolqari does not do

- It makes no network requests and calls no account API. The planner source (`skills/advisor/scripts/`) has no network code.
- It sends no telemetry and has no analytics.
- It does not store task text, prompts, source code or history. `test_privacy_logging_and_budget` checks that the objective does not appear in the output and that no file other than your own config is written.
- It does not read Codex credentials or account quotas.

## What it reads

- Your task summary, from argv or stdin, held in memory for one run.
- The TOML settings files described in [settings](settings.md).
- For `status` and `doctor`: the installed skill files and their manifest, the native plugin cache under `$CODEX_HOME/plugins/cache`, and the instruction files the installer manages.
- For `doctor`: the output of `codex --version` and its help text, run in an empty temporary home. It also reads same-user process counts and cgroup limits on Linux, and a redacted list of MCP server declarations from Codex config. MCP servers are not started. `test_doctor_mcp_inventory_redacts_configuration_and_does_not_start_servers` checks this.

## What it writes and how long it stays

| Data | Location | Written by | Kept until |
| --- | --- | --- | --- |
| Routing on/off and policy | `~/.config/codex-advisor/state.toml` (mode 0600) | `on`, `off`, `auto`, the policy commands | You delete it |
| Your settings and model registry | `~/.config/codex-advisor/config.toml`, project `.codex-advisor.toml` | You | You delete them |
| Installed skill and ownership manifest | `~/.agents/skills/advisor/` or `<project>/.agents/skills/advisor/` | `install.sh`, `update.sh` | `uninstall.sh` |
| Activation block in `AGENTS.md` or `AGENTS.override.md` | `$CODEX_HOME` or the project | `--persistent` installs | `uninstall.sh` (with `--allow-global-instructions` for the global file) |
| Instruction backups | `~/.config/codex-advisor/backups/` (private directory) | The installer, before any instruction edit | You delete them. Uninstall keeps them on purpose. |
| Optional diagnostics | stderr only: category, risk and action | `logging = "stderr"` | Wherever your terminal or harness keeps stderr |

`~/.config` stands for `${XDG_CONFIG_HOME:-$HOME/.config}`.

Backups can contain copies of your private instructions. Treat them like the originals.

## Delete your data

1. Remove the skill, using the scope you installed with:

   ```sh
   bash scripts/uninstall.sh --global
   bash scripts/uninstall.sh --global --allow-global-instructions   # if you used global persistent guidance
   bash scripts/uninstall.sh --project "/path/to/project"
   ```

2. Look at what is left, then delete it once you have checked it:

   ```sh
   ls -la "${XDG_CONFIG_HOME:-$HOME/.config}/codex-advisor"
   ```

   That directory holds `config.toml`, `state.toml` and `backups/`. Before you delete `backups/`, compare it with your current instruction files.

3. Delete any project `.codex-advisor.toml` files you created.

4. For the experimental native plugin, run `codex plugin remove codex-advisor@codex-advisor-local` and `codex plugin marketplace remove codex-advisor-local`.

## Website and playground

The playground runs the policy simulation in your browser (`website/src/lib/simulate.mjs`), and the task text you type stays on the page. The site is static and served by Cloudflare Pages, whose standard request logging applies. The site source contains no analytics or tracking scripts. A search of `website/src` for common analytics hooks found none. `website/public/_headers` sets `connect-src 'self'`, so the page can only connect back to its own origin. The browser may store the theme you pick.

## Agensi package

The standalone planner reads one JSON request on stdin, up to 20,000 characters, and prints a result without repeating the objective. See the [marketplace privacy summary](../marketplace/privacy.md).
