---
name: advisor
description: Route engineering tasks, recommend model and reasoning settings, plan verification, or diagnose repeated failures. Use when explicitly asked for advisor commands or when persistent project guidance calls for a routing decision.
---

Use the terminal companion at `bin/codex-advisor` relative to this skill. A bare invocation reports `status`. Map named controls and diagnostics, including `conservation`, to the same terminal commands. Change persisted controls only at the user's request. Run the helper in the current project.

For an objective, use `plan` or `explain` with a short sanitized summary. Pass data as one safely quoted argument or through `--stdin`. Never build a shell command from the objective, logs, or model output. Use `--category` when project evidence corrects the keyword classification. Pass an explicitly user-selected model with `--selected-model`. For implicit routing, keep routine decisions internal and continue the original work. If disabled or unavailable, continue the user's task under its existing constraints.

Pass an observed remaining percentage with `--remaining-percent` and use `--policy` for an explicit task choice. Use `--usage-constrained` for qualitative evidence alone. At a checkpoint, record the current change, latest check and next step in the turn. Continue with `--essential` when the user's objective requires immediate completion. Keep the task's required verification and model effort floors in every mode.

Prefer deterministic tools and skip planner and specialist calls for routine work unless requested or a deciding risk emerges. Use targeted searches that exclude session history, caches, generated artifacts and unrelated files. Run the smallest relevant check first. Reuse a recorded pass while its inputs, command and environment still apply. Broaden checks when the change or a governing requirement calls for it.

Before starting a heavy build, count coordinated jobs and honor `resources.max_heavy_jobs`. Run one at a time by default. If the available slot is uncertain, use lightweight checks while confirming occupancy. Treat build processes in doctor as indicators because one build can launch many compiler workers.

For a repeat failure or proposed handoff, read [handoff](references/handoff.md). Keep one writer, retain the active model and permissions, and use observed runtime evidence for execution claims. Never start another Codex process, enable agent features, or change the sandbox.
