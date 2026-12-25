# Architecture

The skill and shell launcher share one Python policy. The terminal program is advisory even in automatic mode. It classifies objectives and accepts observations as input, produces a plan, and exits. The skill is the integration with a running Codex session.

| Component | Responsibility |
| --- | --- |
| `skills/advisor/scripts/config.py` | Validate and layer TOML, validate registry declarations, and atomically store user controls |
| `skills/advisor/scripts/policy.py` | Classify risk, select an effort floor, match models, evaluate escalation, and state the verification requirement |
| `skills/advisor/scripts/integration.py` | Detect native CLI surfaces, resolve discovery paths, and verify managed installation metadata |
| `skills/advisor/scripts/main.py` | Terminal commands consumed by users and the skill |
| `scripts/manage.py` | Stage and verify lifecycle changes, preserve originals, and protect independently edited files |

Routing starts with category and component evidence. The configured effort and capability floors apply before relative cost. If a user pins their model, Advisor keeps it and reports any unverified effort. If the registry offers no confirmed fit, the current model stays selected and the effort is a recommendation. The role's advertised configuration and the planner's decision must agree before a native handoff can use that role.

The escalation rule permits one correction of an observed implementation or acceptance failure. A repeated cause on the same check can prompt one upward diagnosis, bounded by `max_escalations`. Architecture and security evidence can warrant an immediate read-only consultation. The original implementer retains write ownership. The handoff carries the objective, criteria, revision, touched paths, sanitized error, attempts, constraints, and next check in the existing turn. [Handoff protocol](../skills/advisor/references/handoff.md)

## Execution flow

```mermaid
flowchart LR
    A["$advisor in Codex, or ./bin/zolqari"] --> B["main.py parses arguments"]
    B --> C["config.py loads defaults, user TOML, project TOML and state.toml"]
    C --> D["policy.classify: keyword rules give category, risk and score"]
    D --> E["policy.escalation: the event and failure history give an action"]
    E --> F["policy.match_model: the confirmed registry gives a model and effort, or keeps the current model"]
    F --> G["JSON on stdout, with execution set to none"]
```

1. The launcher runs `python3 -I -B skills/advisor/scripts/main.py`. Isolated mode ignores `PYTHON*` environment variables and the user site-packages directory.
2. `load_config` reads and validates every layer. Any error stops the run with exit code 2 before routing begins.
3. `decide` in `policy.py` classifies the objective, applies the escalation rule, applies the usage checkpoint and the policy, sets effort floors, and matches a registry model.
4. The result is printed as JSON. When `logging = "stderr"`, only category, risk and action go to stderr.
5. The process exits. Nothing persists, except that `on`, `off` and the policy commands write `state.toml`.

## Data boundaries

| Data | Where it goes | Persisted? |
| --- | --- | --- |
| Task objective | Read from argv or stdin and classified in memory | No |
| Usage percentage and occupancy counts | Taken as user-supplied observations and echoed in the output | No |
| Settings | `~/.config/codex-advisor/config.toml`, `state.toml`, project `.codex-advisor.toml` | Yes, written by you or by the lowercase commands |
| Instruction backups | `~/.config/codex-advisor/backups/`, created by the installer | Yes, kept after uninstall |
| Install manifest | `.codex-advisor-install.json` inside the installed skill | Yes, removed by uninstall |
| `doctor` probe | Runs `codex` version and help in an empty temporary home with a restricted environment and a 5-second timeout | No |
| Network | None. The planner has no network or account API code. | No |

See [privacy and data](privacy.md) for retention and deletion.

## Provider and harness responsibilities

Zolqari only advises. The harness (Codex CLI or another skill host) and the model provider do the work.

| Concern | Zolqari | Harness or provider |
| --- | --- | --- |
| Classify the task and suggest effort and a first check | Yes | No |
| Change the active model or reasoning effort | No. It only recommends. | Yes, through `/model` or the host's settings |
| Read account quotas or usage | No. It accepts a percentage you supply. | Yes, through `/status`, `/usage` or the host's app server |
| Start a specialist or subagent | No. At most it marks a handoff `eligible_if_authorized`. | Yes, if the host exposes native agents and the user authorizes it |
| Enforce thread limits and the sandbox | No | Yes, through native configuration |
| Run tests and builds | No | Yes |

## Fallback, errors and retry limits

- **No suitable model.** If no confirmed registry entry meets the capability, tools, context and effort requirements, `recommendation.model` is `current` and `availability` is `unverified`. Evidence: `test_advisory_only_fallback_and_native_gate`.
- **Disabled.** When routing is off, `plan` returns `{"enabled": false, "action": "disabled", "execution": "none"}`.
- **Invalid input or configuration.** The program exits with status 2 and a single-line message on stderr. No partial output is printed.
- **Retry rule.** For `test`, `compiler`, `implementation` and `acceptance` events: the first failure gives `correct`, which means make one correction backed by evidence. If the same check then fails with the same cause (`--corrected --same-failure`), the action is `escalate`, meaning one read-only diagnosis. A different failure gives `stop`, so you establish the cause first. Escalations stop at `max_escalations`, which defaults to 2. The user can set it between 0 and 16, and a project can only lower it. Evidence: `test_escalation_and_blockers`.
- **Blockers.** `requirements`, `environment`, `permission` and `quota` always give `stop`. Wording that signals ambiguity, such as "unclear", "contradictory" or "unsure", is treated as a requirements blocker.
- **Usage checkpoint.** If the supplied remaining usage is below 15%, the policy becomes `conservation` and the action becomes `checkpoint`, unless `--essential` is set.
- **Native handoff gate.** All of these must hold: automatic mode, `--native-delegation`, a registry model with an `agent`, no usage constraint, a free specialist slot, no running specialists (unless `--independent`), a policy other than `conservation`, escalations below the limit, and either an escalation or a high-risk start. In `economy`, only an escalation on high-risk work qualifies.
- **`doctor` probe timeout.** Each `codex` probe call has a 5-second timeout and is not retried.

## Parallelism and its limits

The planner is a single process with no threads and no scheduler. `resources.max_specialists` and `resources.max_heavy_jobs` both default to 1, and the user can set each from 0 to 64. They limit what the planner will *recommend*. The planner computes free slots from counts you pass with `--active-specialists` and `--active-heavy-jobs`. If you pass no count, the number of free slots is reported as unknown, not as free. Zolqari cannot see other sessions, cannot coordinate jobs across the machine, and cannot tell how many compiler workers one build starts. Codex's own `agents.max_concurrent_threads_per_session` setting enforces the real thread limit. Evidence: `test_resource_slots_require_capacity_and_independent_work`.

## Tradeoffs

| Choice | Benefit | Cost |
| --- | --- | --- |
| Keyword classification | Deterministic, offline and explainable | Wording-sensitive and English-only. Paraphrased concurrency bugs can be classified as `routine`. |
| Empty default registry | No unverified claims about which models you can use | Until you add confirmed entries, every recommendation keeps the current model |
| Advice only, no execution | No second Codex process and no credential access | You apply each recommendation yourself |
| One correction before escalating | Repeated failures stay bounded | Some tasks would benefit from a second correction before diagnosis |
| Strict TOML schema | Typos and attempts to raise limits fail loudly | Unknown keys from newer versions are rejected (see the v0.2.0 rollback notes) |
| Extra advice in the session | A clearer first check | Owner-run pilots measured extra token overhead. No savings are claimed. |

## Decision record

**Adopt a skill with an offline policy and optional native delegation.** The previous local implementation could start a second Codex process, force provider settings, and save task checkpoints. A portable package would inherit account, permission, and trust assumptions from that approach. The release preserves the decision policy and the bounded advisory workflow. It uses native authorization when a suitable verified role is available. This also keeps prompts, credentials, and private task state out of lifecycle operations.

**Ship an empty registry.** A globally available model identifier or price assumption cannot establish what one user can select. Use declarations from the user's own verified Codex catalog. The offline ranking remains reproducible, and the skill calls its fallback advisory.

**Keep resource policy in the offline planner and enforce native thread limits in Codex.** A planner decision uses fresh occupancy and usage observations with explicit provenance. Native settings cap threads per session. Build coordination stays with the parent because the planner has no build executor and a process snapshot cannot reliably identify separate build jobs. Doctor inspects redacted declarations without initializing MCP or collecting process arguments. The standalone helper consumes a user-provided usage percentage and leaves authenticated usage reads to the connected client. This avoids a second Codex runtime for a routing decision.

**Ship independently authored code under MIT.** The original installed Advisor's redistribution rights could not be verified. Its classification, escalation, and verification behavior served as the extraction specification. This tree contains freshly written code, fixtures, and documentation. Codex binaries and upstream documentation are distributed by their original projects.
