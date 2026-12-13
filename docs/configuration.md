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
| `max_escalations` | `2` | Integer from 0 to 2 |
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
