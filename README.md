# Zolqari

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="website/public/icons/logo-light.svg">
  <img src="website/public/icons/logo-dark.svg" width="208" height="64" alt="Zolqari">
</picture>

**Every task. The right intelligence.**

Zolqari is an open-source routing toolkit for AI-assisted engineering. It is compatible with Codex CLI. It recommends model and reasoning settings, identifies the checks that would verify a change, and gives a bounded next step when a correction fails.

[Product website](https://zolqari.pages.dev/) · [Interactive routing demo](https://zolqari.pages.dev/playground/) · [Releases](https://github.com/jyothiprajith1323/zolqari/releases)

[![OpenRepos](https://img.shields.io/endpoint?url=https://openrepos.org/status/zolqari.sourcepage.io.json&style=flat-square)](https://zolqari.sourcepage.io/)

A variable rename can start with one focused check. A deadlock needs a reproducible failure and a hypothesis about lock ordering. Advisor helps choose the investigation that fits the work. The planner is deterministic and the browser demo is a local policy simulation.

## Install the latest release

Use Bash, Python 3.11 or newer, and Codex CLI 0.177.4 or newer. The v0.1.0 release was published as Codex Advisor and uses its original CLI name. Review the tagged checkout before installing:

```sh
git clone --branch v0.1.0 https://github.com/jyothiprajith1323/zolqari.git
cd zolqari
bash scripts/install.sh --global --skill-only
```

Open a fresh Codex session and select `$advisor` from the skill picker. See [installation, updates and removal](docs/installation.md) for scoped and persistent options.

## Native plugin preview

The development checkout includes the optional native plugin for clients with native plugin commands. From a reviewed source checkout:

```sh
python3 -B scripts/package_plugin.py ../codex-advisor-marketplace-0.2.0
codex plugin marketplace add ../codex-advisor-marketplace-0.2.0
codex plugin add codex-advisor@codex-advisor-local
```

Keep the exported marketplace directory for discovery and updates.

## Quick start

Start a fresh Codex session and select `$codex-advisor:advisor` from the `$` picker. Select `$advisor` with the standalone installer.

```text
$codex-advisor:advisor plan Rename a variable and verify the affected test
$codex-advisor:advisor explain Debug a concurrency issue in the worker
$codex-advisor:advisor status
```

The terminal companion runs the same policy without a Codex conversation:

```sh
./bin/zolqari plan 'Implement a REST endpoint'
./bin/zolqari explain 'Diagnose repeated test failures' --event test --corrected --same-failure
./bin/zolqari doctor
```

The Zolqari launcher ships in the source checkout and full local archive. The installed companion remains `codex-advisor` in the skill’s `bin` directory, and the checkout-relative `cadv` alias still works. Use its full path from any project to apply that project's settings. `codex plugin list --marketplace codex-advisor-local --json` reports the native plugin's installed and enabled state.

## Commands

| After selecting the skill | Terminal command | Result |
| --- | --- | --- |
| Bare invocation or `status` | `codex-advisor [status]` | Show settings and installation evidence |
| `balanced` or `on` | `codex-advisor balanced` | Enable the default policy |
| `economy` | `codex-advisor economy` | Prefer focused checks and limit extra review |
| `conservation` | `codex-advisor conservation` | Prioritize essential work and required checks |
| `quality` | `codex-advisor quality` | Add verification for medium- and high-risk work |
| `auto` | `codex-advisor auto` | Select a policy per task and consider explicitly authorized native handoffs |
| `off` | `codex-advisor off` | Disable Advisor routing in user state |
| `explain [task]` | `codex-advisor explain ['<task>']` | Show the policy or explain a particular recommendation |
| `plan <task>` | `codex-advisor plan '<task>'` | Classify the task, recommend settings, and specify verification |
| `doctor` | `codex-advisor doctor` | Check CLI and installation evidence, resource availability, policy, and MCP declarations |
| `models`, `budget`, `help` | `codex-advisor models`, `budget`, or `help` | Inspect the local registry, policy limits, or command help |

The installed CLI exposes a fixed set of native slash commands. Use the `$` skill picker for Advisor. Codex's built-in `/model` applies user-selected model changes, `/status` shows session settings and token usage, and `/usage` shows account limits where available. [Codex developer commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli)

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

WSL2 provides the local integration evidence for Codex CLI 0.177.4. Linux and macOS are included in offline CI. The native plugin and optional specialist roles remain source-preview features. Custom agents ship as optional templates for Codex's documented agent directories. Confirm your model and role availability in your session before delegating. [Feature and version matrix](docs/compatibility.md)

## Marketplace distribution

The [distribution guide](marketplace/installation.md) covers the full installation, standalone skill, terminal companion, native marketplace preview, and an isolated Agensi test package. The standalone Agensi build can provide guidance without local installation. Review the [Agensi compatibility report](marketplace/agensi/compatibility.md) before submitting.

## Troubleshooting

- If the skill is missing, start a fresh session and check `/plugins` or `/skills` for the installed scope.
- If persistent routing fails, run `doctor` and check for an instruction override or truncation. See [installation troubleshooting](docs/installation.md).
- If Advisor keeps the current model, check the model's availability and effort in Codex's model picker and then review `codex-advisor models`.

## Security and contribution

Advisor's runtime is local. It sends no telemetry and stores no task history. Optional routing diagnostics contain category, risk, and action on stderr. The installer backs up instruction edits and preserves unrelated files. [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

Zolqari is an independent open-source project with no affiliation with or endorsement by OpenAI. Distributed under the [MIT License](LICENSE).
