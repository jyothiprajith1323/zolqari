# Settings precedence, policies and overrides

This page adds to [configuration](configuration.md), which lists every key and its default. `configuration.md` and `installation.md` are packaged inside the `full` release archive. They are left as released, so that the archive the website builds stays byte-identical to the v0.2.0 release checksums. New material goes on this page and on [downloads](downloads.md) instead.

## Files and order

1. Built-in defaults (`Config` in `skills/advisor/scripts/config.py`).
2. The user config at `${XDG_CONFIG_HOME:-$HOME/.config}/codex-advisor/config.toml`.
3. The project override at `.codex-advisor.toml` in the Git root, or in the working directory when it is not in a Git repository.
4. The user `state.toml` in the same directory as the user config, written by `on`, `off`, `balanced`, `economy`, `quality`, `conservation` and `auto`.

Each file has a 64 KiB size limit. Symbolic links, non-regular files, unknown keys and out-of-range values are rejected with exit code 2. Run `./bin/zolqari validate` to check the merged result.

## Precedence

`load_config` in `skills/advisor/scripts/config.py` merges the layers. Most keys follow "project overrides user". Some keys have safety rules instead:

| Key | How the layers combine |
| --- | --- |
| `enabled` | Taken from `state.toml`, falling back to the user config. Routing stays off if the project sets `enabled = false`. |
| `mode` | `automatic` only when the user (in state or config) chooses it **and** the project does not set `mode = "advisory"`. A project cannot turn automatic mode on. |
| policy (`balanced`, `economy`, `quality`, `conservation`) | Set only through `state.toml` with the lowercase commands. It is not a TOML key. `plan --policy` overrides it for one task. |
| `max_escalations` | The lower of the user and project values. A project can lower it but not raise it. |
| `resources.max_specialists`, `resources.max_heavy_jobs` | The lower of the user and project values, for each key. |
| `review` | `always` wins if either layer sets it. |
| `logging` | Taken from the user config. A project setting of `"off"` forces it off, and a project cannot turn it on. |
| `thresholds.*`, `efforts.*` | Built-in defaults, then user, then project, key by key. |
| `preferred_model` | Project overrides user, but the model must already be in the **user** registry. |
| `models` | User config only. A project file that contains `models` is rejected. |

Evidence: `test_controls_preserve_preferences_and_respect_project`, `test_project_cannot_enable_logging_or_automatic_mode`, `test_project_cannot_raise_the_user_escalation_ceiling`, `test_resource_configuration_and_usage_observations` and `test_configuration_validation_and_overrides` in `tests/test_policy.py`.

## Sample files

User config, `~/.config/codex-advisor/config.toml`:

```toml
max_escalations = 2
review = "high-risk"
logging = "off"

[resources]
max_specialists = 1
max_heavy_jobs = 1

[efforts]
debugging = "high"
```

Project override, `<git root>/.codex-advisor.toml`:

```toml
# Tighter limits for this repository. These can only lower the user's values.
max_escalations = 1
review = "always"
```

The `state.toml` written by `./bin/zolqari economy`:

```toml
enabled = true
mode = "advisory"
policy = "economy"
```

For a model registry example, see [configuration](configuration.md#user-model-registry).

## Policies

| Policy | What changes |
| --- | --- |
| `balanced` (default) | Normal routing, with verification based on risk |
| `economy` | Local checks first. A native consultation qualifies only after an escalation on high-risk work. |
| `quality` | For medium- and high-risk work, adds: "Review the deciding risk and run a second check that covers a distinct failure mode." |
| `conservation` | Essential work and required checks only. Native handoffs are never eligible. |

Every policy keeps the task's effort floor and its required verification. Evidence: `test_usage_thresholds_checkpoint_and_verification_floors` and `test_presets_and_observed_usage`.

When you pass `--remaining-percent`, it suggests a policy: above 60% gives `balanced`, 30 to 60% gives `economy`, and below 30% gives `conservation`. Below 15%, the policy is forced to `conservation` and the action becomes `checkpoint` unless `--essential` is set. `--policy` overrides the suggestion, except at the checkpoint.

## Advisory and automatic modes

v0.2.0 has two modes. **Advisory** is the default. **Automatic** is turned on with `auto`. In both modes the planner only prints a recommendation, and `execution` is always `none`. Automatic mode changes two things:

1. The policy is chosen for each task. High-risk work or an escalation gets `quality`. Low-risk work, or work where a usage limit has been seen, gets `economy`. Everything else gets `balanced`.
2. A native read-only handoff can be marked `eligible_if_authorized`, but only if every gate in [architecture](architecture.md#fallback-errors-and-retry-limits) passes.

Neither mode switches models or starts processes. Separate "manual", "auto" and "hybrid" execution modes are not part of v0.2.0. They are listed in the [roadmap](roadmap.md) as planned work.

```sh
./bin/zolqari auto                                    # automatic mode
./bin/zolqari plan 'Review authorization boundaries'  # effective_policy: quality
./bin/zolqari balanced                                # back to advisory mode with the default policy
```

## Per-task overrides

| Need | Use |
| --- | --- |
| The classifier picked the wrong category | `plan --category debugging '<task>'` |
| Keep a model the user picked | `plan --selected-model provider/model '<task>'` |
| Use a different policy for one task | `plan --policy quality '<task>'` |
| Read configuration from another project | `./bin/zolqari --project /path/to/repo plan '<task>'` |
| Keep going past the usage checkpoint | `plan --essential --remaining-percent 10 '<task>'` |
