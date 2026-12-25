# Zolqari

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="website/public/icons/logo-light.svg">
  <img src="website/public/icons/logo-dark.svg" width="208" height="64" alt="Zolqari">
</picture>

**Zolqari helps developers decide how deeply to investigate a coding task, what to check first, and when to escalate a repeated failure.**

Zolqari is an advisory, open-source skill and terminal planner, compatible with Codex CLI. It classifies a task description and returns a category, a risk level, a suggested reasoning effort, a first verification check, and a bounded next step after a failed correction. It runs locally, makes no model calls, and does not switch models or run anything for you.

Current stable release: v0.2.0 · [Website](https://zolqari.is-a.software/) · [Playground](https://zolqari.is-a.software/playground/) · [Releases](https://github.com/jyothiprajith1323/zolqari/releases) · [Documentation](docs/README.md)

[![OpenRepos](https://img.shields.io/endpoint?url=https://openrepos.org/status/zolqari.sourcepage.io.json&style=flat-square)](https://zolqari.sourcepage.io/)

![The Zolqari playground. A concurrency bug example is classified as Debugging with high risk and high reasoning effort, and the verification panel says to reproduce the failure and test one falsifiable hypothesis.](website/public/screenshots/playground.png)

The screenshot shows the browser playground, a local simulation of the same policy with no model tiers configured, like the default registry. Nothing you type there leaves the page.

## Requirements

| Use | You need |
| --- | --- |
| Terminal planner (`./bin/zolqari`) | Bash and Python 3.11 or newer. No third-party Python packages. |
| Managed skill install | The above, plus Codex CLI 0.177.4 or newer on `PATH`. |
| Platforms | Linux and WSL2 are tested locally. macOS runs in offline CI only. Windows outside WSL is unsupported. |

More detail: [compatibility matrix](docs/compatibility.md).

## First command

This command changes nothing. It prints a plan as JSON.

```sh
git clone --branch v0.2.0 https://github.com/jyothiprajith1323/zolqari.git
cd zolqari
./bin/zolqari plan 'Rename a variable'
```

The output below was captured from the v0.2.0 source with an empty user configuration. If you have added models to your own registry, `model` and `availability` will be different.

<details>
<summary>Expected output</summary>

```json
{
  "enabled": true,
  "mode": "advisory",
  "policy": "balanced",
  "effective_policy": "balanced",
  "task": {
    "category": "trivial",
    "complexity": "routine",
    "risk": "low",
    "score": 0,
    "signals": [
      "trivial"
    ],
    "ambiguous": false
  },
  "recommendation": {
    "model": "current",
    "effort": "low",
    "availability": "unverified",
    "justification": "Keep the current model. No confirmed registry entry meets the requirements."
  },
  "delegation": "advisory_only",
  "native_agent": null,
  "action": "start",
  "reason": "Use the initial route.",
  "escalations_used": 0,
  "max_escalations": 2,
  "resources": {
    "max_specialists": {
      "limit": 1,
      "active": null,
      "available": null
    },
    "max_heavy_jobs": {
      "limit": 1,
      "active": null,
      "available": null
    }
  },
  "usage": {
    "source": "unavailable",
    "remaining_percent": null,
    "suggested_mode": null,
    "checkpoint": false
  },
  "verification": "Inspect the diff and run the smallest relevant check.",
  "focused_review": false,
  "execution": "none"
}
```

</details>

The fields to read first are `task.category`, `task.risk`, `recommendation.effort`, `verification` and `action`. `"execution": "none"` means nothing was run.

## Install the skill

From the checkout, preview the install and then run it:

```sh
bash scripts/install.sh --global --skill-only --dry-run
bash scripts/install.sh --global --skill-only
```

Start a fresh Codex session and pick `$advisor` from the `$` picker. To install into a single project, use `--project /path/to/project` in place of `--global`. [Installation guide](docs/installation.md)

## Examples

```sh
# A risky task: debugging, high risk, high effort
./bin/zolqari plan 'Debug a concurrency issue in the worker'

# The same test failed again after one correction: recommends one read-only diagnosis
./bin/zolqari plan 'Debug a concurrency issue in the worker' --event test --corrected --same-failure

# The failure changed after the correction: stop and work out whether it has the same cause
./bin/zolqari plan 'Debug a concurrency issue in the worker' --event test --corrected
```

In a Codex session, run `$advisor plan Rename a variable and verify the affected test`. Every command and flag is in the [CLI and skill reference](docs/cli-reference.md).

Classification uses English keyword rules. The way a task is worded changes the result. For example, "A queue worker sometimes processes the same job twice" comes back as `routine` and low risk, while "Investigate a concurrency bug in the job queue worker" comes back as `debugging` and high risk. If the result looks wrong, pass `--category`, and please [report the misclassification](https://github.com/jyothiprajith1323/zolqari/issues/new?template=routing_misclassification.md).

## Upgrade

Check out the new tag, review it, and run `bash scripts/update.sh --global`, or `--project DIR` with the same directory you installed into. `install.sh` will not overwrite an installed version that differs from the checkout. See [upgrade and migration](docs/installation.md#update).

## Troubleshooting

- **The skill is missing in Codex.** Start a new session. Then run `./bin/zolqari doctor` from the project.
- **`doctor` exits with status 1.** The Codex CLI is missing or older than 0.177.4, the configuration is invalid, or there is no managed install. The JSON output names the problem.
- **The command exits with status 2.** There was an input or configuration error, and the message is on stderr. Run `./bin/zolqari validate`.
- **The recommendation always says `"model": "current"`.** This is expected. The model registry ships empty. See [configuration](docs/configuration.md#user-model-registry).

More cases: [troubleshooting](docs/troubleshooting.md).

## Uninstall

```sh
bash scripts/uninstall.sh --global
```

Use the same scope you installed with. Your settings and instruction backups are kept. [Uninstall and data removal](docs/privacy.md#delete-your-data)

## Limitations

- Zolqari gives advice. It does not change models, read account quotas, run checks or measure savings.
- It does not claim lower token use or faster work. In early owner-run pilots, adding the advice increased overhead. [Evidence and limits](docs/development.md#benchmark-protocol-and-evidence-limits)
- The native plugin and the optional specialist roles are experimental.

## License and contributing

MIT, see [LICENSE](LICENSE). Zolqari is an independent open-source project with no affiliation with or endorsement by OpenAI.

[Contributing](CONTRIBUTING.md) · [Security policy](SECURITY.md) · [Changelog](CHANGELOG.md) · [Developer guide](docs/development.md) · [Roadmap](docs/roadmap.md)
