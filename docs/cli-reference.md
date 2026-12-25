# CLI and skill reference

This page covers v0.2.0. The source of truth is `skills/advisor/scripts/main.py`. You can see the same list with `./bin/zolqari --help` and `./bin/zolqari plan --help`.

## Launchers

| Launcher | Where it exists | Notes |
| --- | --- | --- |
| `./bin/zolqari` | Source checkout and `full` archive | Sets the program name to `zolqari` in help and error text |
| `./bin/codex-advisor` | Source checkout and `full` archive | Same program, under the v0.1.0 name |
| `./bin/cadv` | Source checkout | Short alias for `bin/codex-advisor` |
| `<skill>/bin/codex-advisor` | Installed skill, for example `~/.agents/skills/advisor/bin/codex-advisor` | What the `$advisor` skill calls |

All four run the same Python with `python3 -I -B`: isolated mode, no bytecode files.

## Global options

| Option | Meaning |
| --- | --- |
| `--version` | Print the version (`0.2.0`) |
| `--project DIRECTORY` | Read project configuration from this directory instead of the current one. Put it before the subcommand. |
| `-h`, `--help` | Print help |

## Subcommands

With no subcommand, the program runs `status`.

| Command | What it does | Writes anything? |
| --- | --- | --- |
| `status` | Shows effective settings, installs found, native plugin cache, version and usage observations | No |
| `on` | Turns routing on in advisory mode | Yes, the user `state.toml` |
| `off` | Turns routing off | Yes, the user `state.toml` |
| `balanced` | Turns routing on with the default policy | Yes, the user `state.toml` |
| `economy` | Prefers focused checks and keeps extra review to a minimum | Yes, the user `state.toml` |
| `quality` | Adds verification for medium- and high-risk work | Yes, the user `state.toml` |
| `conservation` | Limits work to essentials and keeps overhead down | Yes, the user `state.toml` |
| `auto` | Switches to automatic mode. A policy is chosen for each task, and already authorized native handoffs are considered. | Yes, the user `state.toml` |
| `models` | Lists the models in your user registry | No |
| `budget` | Shows the escalation limit and where to find official usage figures | No |
| `doctor` | Checks the Codex CLI, your configuration, installs, plugin cache, host resources and MCP declarations | No |
| `validate` | Validates the merged TOML configuration | No |
| `help` | Prints help | No |
| `plan [objective]` | Classifies a task and returns a recommendation | No |
| `explain [objective]` | Same as `plan`, but also shows the thresholds and rules used. With no objective and no flags, it summarizes the active policy. | No |

`status`, `budget` and `doctor` also take `--remaining-percent`, `--active-specialists` and `--active-heavy-jobs`.

## `plan` and `explain` options

| Option | Values | Meaning |
| --- | --- | --- |
| `objective` | 1 to 8,000 characters | A short task summary. Pass it as one quoted argument. |
| `--stdin` | flag | Read the objective from standard input. You cannot also pass `objective`. |
| `--category` | `trivial`, `routine`, `moderate`, `complex`, `architecture`, `security`, `debugging`, `verification` | Use this category instead of the keyword classifier |
| `--selected-model ID` | registry identifier | Keep a model the user picked explicitly |
| `--context-tokens N` | 0 to 100,000,000 | Leave out any registry model that does not declare at least N context tokens |
| `--event` | `none`, `test`, `compiler`, `implementation`, `acceptance`, `architecture`, `security`, `requirements`, `environment`, `permission`, `quota`, `pass` | What was just observed |
| `--corrected` | flag | One correction backed by evidence has been tried |
| `--same-failure` | flag | After the correction, the same check failed with the same normalized error. Requires `--corrected`. |
| `--escalations N` | 0 to 16 | How many upward escalations this task has already used |
| `--native-delegation` | flag | The current turn exposes a native agent tool |
| `--usage-constrained` | flag | A usage limit has been seen, but no exact remaining figure is known |
| `--remaining-percent P` | 0 to 100 | Remaining usage as reported by the user |
| `--active-specialists N` | 0 to 1,000,000 | Specialists that are busy now, per the native agent view |
| `--active-heavy-jobs N` | 0 to 1,000,000 | Heavy builds running now in this workspace |
| `--policy` | `balanced`, `economy`, `quality`, `conservation` | Policy for this task only |
| `--essential` | flag | Keep going with essential work even past the checkpoint threshold |
| `--independent` | flag | This work does not depend on any specialist that is already running |

## Output fields (`plan`)

| Field | Meaning |
| --- | --- |
| `task.category`, `task.complexity`, `task.risk`, `task.score`, `task.signals`, `task.ambiguous` | The classification and the keywords that matched |
| `recommendation.model` | A confirmed registry model, or `current` when none fits |
| `recommendation.effort` | Suggested reasoning effort |
| `recommendation.availability` | `user-confirmed` when a registry entry matched, otherwise `unverified` |
| `action` | `start`, `correct`, `escalate`, `stop`, `checkpoint`, `complete` or `disabled` |
| `reason` | One sentence explaining `action` |
| `verification` | The first check to run |
| `focused_review` | `true` for high-risk work, for security events, or when `review = "always"` |
| `delegation`, `native_agent` | `eligible_if_authorized` only when every condition for a native handoff holds. Otherwise `advisory_only`. |
| `usage`, `resources` | The observations you passed in, plus the configured limits |
| `execution` | Always `none`. The planner never runs anything. |

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Success |
| 1 | `doctor` only: the Codex CLI is unsupported or missing, the configuration is invalid, no managed install or native plugin was found, or an install has a problem |
| 2 | An input, configuration or file error, reported on stderr as `zolqari: <message>`, or an invalid argument |

## Skill commands

In Codex, select `$advisor` (or `$codex-advisor:advisor` for the experimental native plugin) and give it a command. The skill runs the matching terminal command in the current project.

| In the session | Terminal equivalent |
| --- | --- |
| `$advisor` or `$advisor status` | `codex-advisor status` |
| `$advisor on`, `off`, `balanced`, `economy`, `quality`, `conservation`, `auto` | the command of the same name |
| `$advisor plan <task>` | `codex-advisor plan '<task>'` |
| `$advisor explain [task]` | `codex-advisor explain ['<task>']` |
| `$advisor doctor`, `models`, `budget`, `help` | the command of the same name |

Zolqari adds no slash commands. Codex's own `/model` changes the model, `/status` shows session settings and token use, and `/usage` shows account limits where they are available. [Codex developer commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli)
