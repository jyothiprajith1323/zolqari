# Configuration

Advisor reads optional TOML files in this order:

1. Built-in defaults.
2. User defaults from `${XDG_CONFIG_HOME:-$HOME/.config}/codex-advisor/config.toml`.
3. Project overrides from `.codex-advisor.toml` at the Git root, or the working directory outside Git.

The `on`, `off`, and `auto` commands write a separate user `state.toml`. `on` sets advisory mode, `auto` sets automatic mode, and `off` disables routing. A project may disable routing or restrict it to advisory mode. Automatic mode and logging require user-level opt-in. The installer leaves Advisor TOML and Codex's native TOML untouched.

| Setting | Default | Accepted values |
| --- | --- | --- |
| `enabled` | `true` | Boolean |
| `mode` | `"advisory"` | `"advisory"` or `"automatic"` |
| `preferred_model` | Current or best eligible | Identifier in the user registry |
| `max_escalations` | `2` | User ceiling from 0 to 16. A project may lower it |
| `resources.max_specialists` | `1` | User ceiling from 0 to 64. A project may lower it |
| `resources.max_heavy_jobs` | `1` | User ceiling from 0 to 64. A project may lower it |
| `review` | `"high-risk"` | `"high-risk"` or `"always"`. Either scope can require always |
| `logging` | `"off"` | `"off"` or `"stderr"`. Project settings can turn logging off |
| `thresholds.moderate` | `2` | Integer from 1 to 20, lower than the complex threshold |
| `thresholds.complex` | `4` | Integer from 1 to 20 |
| `efforts.<category>` | Based on observed complexity | Minimum requested effort. Policy safety floors still apply |

Categories are `trivial`, `routine`, `moderate`, `complex`, `architecture`, `security`, `debugging`, and `verification`. Efforts, in ascending order, are `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`, and `ultra`. Only list efforts advertised for that model. Planner scores start at 0 for trivial, 1 for routine, 2 for moderate or verification, and 4 for high-risk specialties. Additional distinct component labels and a long objective increase the score. Security, architecture, complex reasoning, and difficult debugging impose a high-risk floor.

## User model registry

The following model is fictional. Replace its identifier and settings with those verified in your own environment. Availability is a local assertion you maintain, and can change with the active provider, account, or workspace.

```toml
preferred_model = "example-provider/example-model"
max_escalations = 1

[thresholds]
moderate = 2
complex = 4

[efforts]
architecture = "high"
verification = "medium"

[models."example-provider/example-model"]
efforts = ["medium", "high"]
capability = 3
cost = 4
tools = true
availability = "unknown"
categories = ["architecture", "debugging"]
# context_tokens = 32000
# context_source = "Verified model documentation and provider identifier"
# agent = "my_read_only_advisor"
```

- `capability` ranks the model from 1 for routine work to 3 for complex work. `cost` is your relative rank from 1 to 100. It is an ordering input with no price, quota, or token interpretation.
- `efforts`, `capability`, `cost`, and `tools` are required. `availability` defaults to `unknown`. Set `confirmed` after checking the model in Codex, or `unavailable` to exclude an entry. Only confirmed entries qualify for routing.
- `categories` break otherwise equal matches. `context_tokens` is optional and requires `context_source`. If you give the planner a context requirement, it excludes entries without a declared sufficient context limit.
- `agent` optionally names a custom Codex role. Configure it through Codex's own scoped agent settings with the exact registry model, supported effort, and a read-only sandbox. Advisor never installs role definitions automatically. [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- Project TOML may prefer an existing user registry model. It cannot introduce a model or assert account availability.

Use `./bin/codex-advisor validate` after editing settings. Use `plan --help` for options, including `--category`, `--selected-model`, `--context-tokens`, and observed escalation evidence.

## Operating modes and usage

| Mode | Behavior |
| --- | --- |
| BALANCED | Normal routing and risk-based verification |
| ECONOMY | Local checks first. A native consultation can qualify after an evidenced high-risk escalation |
| QUALITY | Review the deciding risk and cover a distinct failure mode for medium- and high-risk work |
| CONSERVATION | Essential work and required verification with local execution |

The lowercase commands save the default mode. Use `plan --policy MODE` for a per-task override. `auto` opts into evaluating authorized native handoffs and uses task risk to pick a mode when usage is unavailable. A supplied percentage takes precedence over the persisted default. A per-task `--policy` takes precedence over the suggested mode except at the checkpoint threshold. Modes retain task risk floors, mandatory checks, and provider quota stops.

Use a remaining percentage from the active Codex usage view or another explicit user observation. The Advisor helper is offline and does not read account credentials or infer allowance from process or call counts. An integrated client can use the official App Server usage method when it has an existing connection and the relevant account context. The helper labels its input as user-supplied and does not persist it. `--usage-constrained` remains available for qualitative evidence. [Codex App Server account usage](https://github.com/openai/codex/blob/main/codex-rs/app-server/README.md#provider-spend-in-account-usage-reads)

| Remaining | Suggested mode |
| --- | --- |
| Above 60% | BALANCED |
| 30–60% inclusive | ECONOMY |
| 15% to below 30% | CONSERVATION |
| Below 15% | CONSERVATION and checkpoint. Use `--essential` for work that must continue |

```sh
codex-advisor budget --remaining-percent 23
codex-advisor plan 'Review authorization boundaries' --remaining-percent 23
codex-advisor doctor --active-specialists 0 --active-heavy-jobs 1
```

## Resource limits and project MCP

Pass `--active-specialists` from the current native agent view before considering a handoff and `--active-heavy-jobs` from the builds coordinated by the parent. An unknown count yields unknown capacity. Wait for an available slot before scheduling a heavy job. Use the build tool's worker limit as needed, such as `cargo test --jobs 1`, since one build can start many workers. Coordinate with other sessions when they share the same machine. On Linux and WSL, doctor reports same-user process counts from the visible namespace and cgroup v2 limits when visible. Those counts do not identify native agents, independent sessions, or individual build jobs.

For a trusted local checkout, put scoped settings in `.codex/config.toml`. The following opt-in example caps native specialist threads and skips initialization of two existing servers **in that checkout**. Include only servers that the project can omit, and keep their global transport and credentials in place. Add servers used by only one repository to its project configuration instead of the user configuration. Advisor never edits native configuration or starts MCP servers from doctor. [Codex configuration layers](https://learn.chatgpt.com/docs/config-file/config-basic), [native specialist limits](https://learn.chatgpt.com/docs/agent-configuration/subagents)

```toml
[agents]
max_concurrent_threads_per_session = 1

[mcp_servers.radare2]
enabled = false

[mcp_servers.semgrep]
enabled = false
```

When the checkout needs a server for a one-off task, explicitly enable it at the next interactive launch. For example, start `codex -c mcp_servers.radare2.enabled=true` from the checkout and inspect `/mcp` once the session opens. This uses Codex's normal trust, approval and startup controls. For browser, database, and cloud MCP servers, use the same scoped setting with the local server's configured name. Doctor reports static transport and executable discovery separately from live health. [Codex MCP setup and status](https://learn.chatgpt.com/docs/extend/mcp), [configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)
