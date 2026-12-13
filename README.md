# Codex Advisor

Codex Advisor is a local skill for choosing how much investigation an engineering task needs. It recommends a model and reasoning effort, specifies the checks that would verify the result, and gives a bounded next step when a correction fails.

A variable rename should usually need one focused check. A deadlock needs a reproducible failure and a hypothesis about the lock ordering. Advisor makes that distinction visible before you spend another turn on it.

## Install

Use Bash, Python 3.11 or newer, and Codex CLI 0.177.4 or newer. Clone this repository, then run:

```sh
cd codex-advisor
bash scripts/install.sh
```

This installs the skill in `~/.agents/skills/advisor`. For project installation, use `bash scripts/install.sh --project /path/to/project`. Use `--dry-run` to preview. Persistent guidance is opt-in. [Installation, updates, and removal](docs/installation.md)

## Quick start

Start a fresh Codex session in your project. Type these invocations into the Codex composer.

```text
$advisor plan Rename a variable and verify the affected test
$advisor explain Debug a concurrency issue in the worker
$advisor status
```

The terminal companion runs the same policy without a Codex conversation:

```sh
./bin/codex-advisor plan 'Implement a REST endpoint'
./bin/codex-advisor explain 'Diagnose repeated test failures' --event test --corrected --same-failure
./bin/codex-advisor doctor
```

The installed companion lives in the skill's `bin` directory. Use its full path from any working directory to apply that project's settings, or add the directory to your own `PATH`.

## Commands

| Codex composer | Terminal command | Result |
| --- | --- | --- |
| `$advisor`, `$advisor status` | `codex-advisor [status]` | Show effective settings and managed installations |
| `$advisor on` | `codex-advisor on` | Enable advisory mode in user state |
| `$advisor off` | `codex-advisor off` | Disable routing in user state |
| `$advisor plan <task>` | `codex-advisor plan '<task>'` | Classify the task, recommend a configuration, and specify verification |
| `$advisor models` | `codex-advisor models` | Show the local registry and its availability labels |
| `$advisor auto` | `codex-advisor auto` | Enable automatic routing policy for already authorized native handoffs |
| `$advisor explain <task>` | `codex-advisor explain '<task>'` | Show routing signals, constraints, and the escalation rule |
| `$advisor budget` | `codex-advisor budget` | Show the escalation ceiling and direct you to official usage views |
| `$advisor doctor` | `codex-advisor doctor` | Check CLI compatibility, TOML, files, and activation |
| `$advisor help` | `codex-advisor help` | Show available operations |

`$advisor` selects a skill. `codex-advisor` runs a shell command. Advisor registers no native slash command. Use Codex's built-in `/model` to apply a recommendation, `/status` to check session settings or token usage, and `/usage` where available for account limits. Remaining subscription limits are unavailable to the companion. [Codex developer commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli)

## Routing

The offline policy uses the objective, task category, risk signals, and observed failures. It checks model capability, supported effort, tool requirements, and any declared context requirement, then chooses the lowest configured relative cost among eligible candidates. A compatible model preference takes precedence. The default registry is empty. Advisor recommends an effort for the current model until you confirm model access in your own Codex installation.

```toml
# User config or project overrides
max_escalations = 1
review = "high-risk"

[efforts]
moderate = "medium"
debugging = "high"
```

Set user defaults in `${XDG_CONFIG_HOME:-$HOME/.config}/codex-advisor/config.toml`. Use `.codex-advisor.toml` at the Git root for project overrides. [Configuration and model registry example](docs/configuration.md)

```mermaid
flowchart LR
    A["$advisor or terminal"] --> B["Validate user and project TOML"]
    B --> C["Classify task and risk"]
    C --> D["Match confirmed model capabilities"]
    C --> E["Evaluate failures and escalation"]
    D --> F["Recommendation and verification"]
    E --> F
    F --> G["Optional authorized native read-only handoff"]
```

After one compiler fix, repeat the same check. If the same error remains, Advisor recommends one read-only diagnosis and returns implementation to the original writer. A changed error calls for diagnosis before escalation. Conflicting requirements, missing permissions, and quota limits stop the escalation path. [Architecture and handoff](docs/architecture.md) · [Ten simulated routing scenarios](docs/scenarios.md)

## Compatibility

| Environment | Status |
| --- | --- |
| WSL with Codex CLI 0.177.4 | Tested with real skill discovery, prompt activation, and removal |
| Linux and macOS | Installer targets these platforms. Linux and macOS CI jobs run the offline suite |
| Later Codex CLI releases | Local version and help checks apply. Verify with `doctor` |
| Native Windows | Unsupported |

Classification uses English keyword signals and caller-supplied observations. Use `--category` when local evidence points to a different category. Native subagents depend on the active session and confirmed role configuration. The companion cannot inspect account access, change the active model, start a model turn, or measure subscription savings.

## Troubleshooting

- If `$advisor` is missing, start a fresh session from the installed scope and check Codex's skill list.
- If persistent routing fails, run `doctor` and check for an instruction override or truncation. See [installation troubleshooting](docs/installation.md).
- If Advisor keeps the current model, check the model's availability and effort in Codex's model picker and then review `codex-advisor models`.

## Security and contribution

Advisor's runtime is local. It sends no telemetry and stores no task history. Optional routing diagnostics contain category, risk, and action on stderr. The installer backs up instruction edits and preserves unrelated files. [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

Codex Advisor is an independent community project and is unaffiliated with OpenAI. Distributed under the [MIT License](LICENSE).
