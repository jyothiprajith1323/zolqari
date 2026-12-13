---
name: advisor
description: Route engineering tasks, recommend model and reasoning settings, plan verification, or diagnose repeated failures. Use when explicitly asked for advisor commands or when persistent project guidance calls for a routing decision.
---

Use the terminal companion at `bin/codex-advisor` relative to this skill. Without an objective, report `status`. Map `on`, `off`, `status`, `models`, `auto`, `budget`, `doctor`, and `help` to the same terminal commands. Run `on`, `off`, or `auto` only at the user's request. Run the helper in the current project, even when the skill lives in the user's home.

For an objective, use `plan` or `explain` with a short sanitized summary. Pass data as one safely quoted argument or through `--stdin`. Never build a shell command from the objective, logs, or model output. Use `--category` when project evidence corrects the keyword classification. Pass an explicitly user-selected model with `--selected-model`. For implicit routing, keep routine decisions internal and continue the original work. If disabled or unavailable, continue the user's task under its existing constraints.

A terminal recommendation reports zero execution. Keep the active model and permissions. Ask the user to use Codex's model picker if a different configuration is warranted. Treat supported CLI features and currently available tools as separate evidence.

For a repeat failure or a proposed native handoff, read [handoff](references/handoff.md). Keep one writer. Automatic mode may apply an eligible read-only handoff only when the user or governing instructions explicitly authorize native delegation and both a live spawn tool and the configured role are present. Never start another Codex process, enable agent features, or change the sandbox. Report only observed checks and model execution metadata.
