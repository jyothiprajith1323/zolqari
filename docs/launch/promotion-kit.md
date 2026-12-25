# Promotion kit

> **DRAFT. The owner must approve before posting.** Replace [demo] with `https://zolqari.is-a.software/playground/` (or the verified custom host). Before you share, run each example on the deployed playground and confirm it gives the result the copy describes.

## Changes from the source plan

- The plan's LinkedIn line said a README edit and a queue worker that processes jobs twice "call for different checks". In v0.2.0, "A queue worker sometimes processes the same job twice" is classified as `routine`, the same as a README edit. The draft below uses wording that v0.2.0 classifies as high risk, and names the wording sensitivity as a limitation.
- The Show HN comment asks readers to try two wordings of the same bug. The draft gives a concrete pair that shows the difference.

## LinkedIn

I built Zolqari to answer a question I keep running into when coding with AI: how much investigation does this change deserve?

A typo fix and a concurrency bug in a job queue worker call for different first checks. Zolqari suggests where to start, and explains when another failed attempt deserves a deeper look instead of one more quick fix.

The first thing I learned from benchmarking it was humbling: adding the advice could make the agent use more tokens. I'm sharing the checks and the limitations alongside the tool. It is advisory and runs locally, and the classifier is keyword-based, so wording matters.

Try the playground with a public example at [demo]. What kind of task would you want it to handle better?

*Attach:* the playground screenshot (alt text in [demo](demo.md#alt-text)). *Use one link, ask one question, and reply to genuine feedback.*

## Show HN

**Title:** Show HN: Zolqari – A local planner for coding tasks and verification

**Link:** [demo] (the playground needs no sign-in)

**First comment:**

I wanted a repeatable way to decide when a focused test is enough and when a bug deserves more investigation. Zolqari classifies a task description, suggests a reasoning effort and a first check, and after a correction fails on the same check, recommends one read-only diagnosis rather than more retries.

The browser playground runs the routing rules locally. It's a simulation with no model tiers configured, like the default registry, and nothing you type leaves the page. The same rules run in a stdlib-only Python CLI (`./bin/zolqari plan '...'`) and in a Codex CLI skill.

Try two wordings of the same bug. In v0.2.0, "A queue worker sometimes processes the same job twice" comes back as routine and low risk, while "Investigate a concurrency bug in the job queue worker" comes back as debugging and high risk. The classifier is keyword rules, so I'm especially interested in cases where the wording changes the risk estimate.

Early CLI pilots showed that the extra context could be expensive, so I'm leaving efficiency claims out until I have stronger evidence. Source (MIT): https://github.com/jyothiprajith1323/zolqari

*Stay available to answer questions after posting.*

## DEV Community

**Title:** I benchmarked my coding-agent skill and discovered the cost of extra context

**Outline:**

1. **The task.** What Zolqari does (classify, suggest effort, first check, bounded escalation), and the one question the benchmark asked.
2. **Fixed baseline.** Repository commit, task text, Codex CLI and model versions, and the number of runs with and without the skill.
3. **One failure.** What went wrong in the first benchmark: large advice overhead, and one automatic run that reported an edit that never happened.
4. **One correction.** What changed in the method. Check the diff and the test result instead of trusting the agent's summary.
5. **Separating a real edit from a no-op.** The exact checks used.
6. **Tokens versus money.** Report cached input separately from new input, give token totals separately from cost, and state the actual denominators.
7. **What remains unproven.** Savings, speed and quality. Include positive and negative observations.
8. **Reproduce it.** Commands such as `./bin/zolqari plan 'Debug a concurrency issue in the worker' --event test --corrected --same-failure`, plus `python3 -B tests/benchmark_routing.py` (planner only, no model calls).

Keep private provider logs out of the post. Use real numbers only if the owner has them and approves publishing them.

## Product Hunt (only after initial feedback)

**Tagline:** Find the first check for your next coding task.

**Maker comment:** I built Zolqari because I wanted a second opinion on how deeply to investigate a change. It's advisory, runs locally, and doesn't switch models or run anything for you. Try a small edit, then a difficult bug. Which recommendation would you change?

Go ahead only when install, documentation and support are stable. Use polished screenshots and the short demo.

## Tags

coding assistant, debugging, code review, task planning, verification, reasoning effort, developer tools, Codex CLI. Use only tags the platform's form supports.

## Feedback questions

Ask one per post:

1. Which recommendation would you change, and why?
2. Did the suggested first check match what you would have run?
3. Was there a task where the wording changed the risk estimate in a way that surprised you?
4. When the same test failed twice, was "one read-only diagnosis" the right next step?
5. What stopped you from installing it?
