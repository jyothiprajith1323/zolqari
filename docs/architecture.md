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

## Decision record

**Adopt a skill with an offline policy and optional native delegation.** The previous local implementation could start a second Codex process, force provider settings, and save task checkpoints. A portable package would inherit account, permission, and trust assumptions from that approach. The release preserves the decision policy and the bounded advisory workflow. It uses native authorization when a suitable verified role is available. This also keeps prompts, credentials, and private task state out of lifecycle operations.

**Ship an empty registry.** A globally available model identifier or price assumption cannot establish what one user can select. Use declarations from the user's own verified Codex catalog. The offline ranking remains reproducible, and the skill calls its fallback advisory.

**Keep resource policy in the offline planner and enforce native thread limits in Codex.** A planner decision uses fresh occupancy and usage observations with explicit provenance. Native settings cap threads per session. Build coordination stays with the parent because the planner has no build executor and a process snapshot cannot reliably identify separate build jobs. Doctor inspects redacted declarations without initializing MCP or collecting process arguments. The standalone helper consumes a user-provided usage percentage and leaves authenticated usage reads to the connected client. This avoids a second Codex runtime for a routing decision.

**Ship independently authored code under MIT.** The original installed Advisor's redistribution rights could not be verified. Its classification, escalation, and verification behavior served as the extraction specification. This tree contains freshly written code, fixtures, and documentation. Codex binaries and upstream documentation are distributed by their original projects.
