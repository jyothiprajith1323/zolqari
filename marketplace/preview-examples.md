# Preview examples

These prompts are synthetic engineering tasks. The website and standalone script produce advisory routing decisions. An engineering implementation or check runs only when the user requests it in their own Codex session.

| Prompt | Deciding observation |
| --- | --- |
| Rename a variable | Use a focused mechanical check. |
| Implement a REST endpoint | Cover changed behavior and the integration boundary. |
| Investigate a concurrency bug | Reproduce the failure and verify a falsifiable hypothesis. |
| Perform a security review | Preserve the trust-boundary checks. |
| Review authorization at 12% remaining | Checkpoint nonessential work in the source-preview policy. |

## Actual local planner example for Agensi

The optional packaged Python script ran in a clean directory with no environment variables. The output below is the returned JSON. No model or specialist ran.

**Request**

```json
{
  "objective": "Investigate a concurrency bug in the queue worker",
  "remaining_percent": 23
}
```

**Result**

```json
{
  "enabled": true,
  "mode": "advisory",
  "policy": "balanced",
  "effective_policy": "conservation",
  "task": {
    "category": "debugging",
    "complexity": "complex",
    "risk": "high",
    "score": 4,
    "signals": [
      "debugging"
    ],
    "ambiguous": false
  },
  "recommendation": {
    "model": "current",
    "effort": "high",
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
    "source": "user-supplied",
    "remaining_percent": 23,
    "suggested_mode": "conservation",
    "checkpoint": false
  },
  "verification": "Reproduce the failure, test one falsifiable hypothesis, and rerun the same check and relevant regressions.",
  "focused_review": true,
  "execution": "none"
}
```
