---
name: codex-advisor
description: Classify engineering tasks, recommend reasoning effort, and plan verification and bounded escalation from observed evidence. Use when asked to route a coding task or diagnose a repeated failure.
version: @VERSION@
---
# Codex Advisor

Give an advisory routing decision for the current engineering task. Return its category and risk, suggested effort, first verification check, and any escalation condition. Use only the objective and the observations the user supplies. Keep permissions and the active model unchanged. Explain which observations would change the route. Do not claim that a model or specialist ran.

When your host offers an authorized Python 3.11+ runner that can pass stdin, fetch `scripts/route.py` using the host's skill-file mechanism. Run the supplied script unchanged with a small JSON object on standard input. The required key is `objective`. Optional keys are `remaining_percent`, `policy`, `event`, `corrected`, `same_failure`, `escalations`, and `essential`. Pass known values only. The script reads no project or account files. Example input:

```json
{"objective":"Investigate a concurrency bug in the queue worker","remaining_percent":23}
```

If Python, stdin, or supporting files are unavailable, apply the following routing guidance yourself and label the result as advisory. For ordinary edits, start with a focused check and low effort. Moderate changes call for medium effort. Architecture, security, difficult debugging and complex algorithms need higher effort and checks that cover the deciding risk. Preserve a user's explicit model choice. Do not infer entitlement or available quota. After one correction, seek a bounded diagnosis only if the same check fails for the same reason. Stop on quota, permission, unresolved requirements or an environmental blocker. Keep required correctness and security checks in every mode.

If the user supplies remaining usage, suggest Balanced above 60%, Economy from 30% through 60%, and Conservation from 15% to below 30%. Below 15%, record the current state and suggest pausing nonessential work. This skill provides guidance without installing the Advisor CLI or spawning specialist agents.
