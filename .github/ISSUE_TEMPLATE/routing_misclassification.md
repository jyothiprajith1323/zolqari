---
name: Routing misclassification
about: The category, risk, effort or first check did not fit the task
labels: routing
---

<!--
Redact first. Rewrite the task summary so it has no private code, product names, people, paths, tokens or logs.
Keep it as close as you can to the wording that caused the problem, because classification depends on wording.
-->

## Command

Paste the exact command you ran, with the task summary already redacted.

```sh
./bin/zolqari plan 'A queue worker sometimes processes the same job twice'
```

## Output fields

Paste only these fields, not the whole output:

```json
{
  "task": { "category": "routine", "risk": "low", "signals": [] },
  "recommendation": { "effort": "low" },
  "action": "start",
  "verification": "Run focused tests or the relevant lint check and inspect the diff."
}
```

## What you expected

For example: `debugging` and `high` risk, because jobs processed twice point to a concurrency or idempotency bug.

## Context

- Zolqari version (`./bin/zolqari --version`):
- Where it ran: terminal / `$advisor` in Codex / playground / Agensi
- Any flags (`--category`, `--event`, `--policy`, `--remaining-percent`):
- Did `--category` give a better result? Yes / no / not tried

## Checklist

- [ ] The task summary contains no private code, names, paths or credentials.
- [ ] I pasted only the relevant output fields, not `doctor` or `status` output.
