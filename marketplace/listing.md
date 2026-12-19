# Zolqari

**Summary**

Classify engineering tasks, choose an appropriate reasoning level, and plan the checks and escalation steps that fit the work.

**What it does**

- Classify engineering tasks by risk and complexity.
- Recommend an effort level suited to the task.
- Choose a focused verification check.
- Escalate repeated failures within a defined budget.

**Who it’s for**

Software developers who want a consistent way to plan a change, investigate failed checks, or decide when a task deserves deeper reasoning.

## About this skill

Small edits, compiler failures and high-risk changes deserve different verification. Zolqari turns a task objective into an explained routing recommendation. It identifies the task category and risk, proposes a reasoning level, and suggests the first check. If a correction fails for the same reason, it explains when a bounded diagnosis makes sense.

### How it works

Describe a task and include any confirmed failure evidence. For example, say “Investigate a concurrency bug in the queue worker. The same test still fails after one correction.” The skill suggests a category, effort, verification step and escalation decision. If you know your remaining usage, include the percentage for a policy recommendation.

### Frameworks and tools

The skill contains an optional Python 3.11+ script that runs with a small JSON input. It can give instruction-based guidance when the host offers no compatible script runner.

### Why use this skill

It applies the same risk and escalation policy across routine and complex work, so you can compare routes and see when a recommendation depends on missing evidence.

### Use cases

- Plan an endpoint change and identify the first relevant test.
- Triage a deadlock or failed build.
- Choose bounded verification for an authorization change.
- Decide whether to checkpoint work when usage is low.

### Known limitations

This package provides advice only. It does not switch models, launch specialist agents, run your tests, read account usage, modify configuration or access external services. It does not install a command-line tool. Without a compatible script runner, the guidance comes from your agent following the skill instructions, so results can vary between agents. Hosted execution has not yet been verified.

### Requirements

An agent that can load skills. The optional planner script also needs Python 3.11 or newer and permission to pass it standard input. No credentials, project access or network access are needed. Requests are limited to 20,000 characters, with an objective of at most 8,000.

### Example session

Request: “Investigate a concurrency bug in the queue worker. I have 23% of my usage left.”

Planner input:

```json
{"objective":"Investigate a concurrency bug in the queue worker","remaining_percent":23}
```

Result, abridged:

- Category: debugging. Risk: high.
- Suggested effort: high, keeping your current model.
- Policy: conservation, based on the 23% you supplied.
- First check: reproduce the failure, test one falsifiable hypothesis, and rerun the same check and relevant regressions.
- Nothing was executed.

- **Category:** Agents & Orchestration, Code Quality & Review
- **Tags:** Codex CLI, agent skills, model routing, verification, task delegation
- **License:** MIT
- **Privacy:** The included planner reads the routing request from standard input. It uses no telemetry, credentials, file access or network services. The host’s own privacy terms apply.
