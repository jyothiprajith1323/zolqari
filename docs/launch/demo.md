# Demo storyboard and transcript

> **DRAFT. The owner must approve before recording or publishing.** Capture real output from the deployed site. Do not show credentials, terminal usernames, private paths or simulated savings counters. If the shipped product cannot do one of these steps, replace the step rather than faking it.

## Storyboard (about 30 seconds)

Checked against the deployed homepage and `/playground/` on 2026-12-25 (production deployment of commit `d825554`).

| Time | Screen | Caption |
| --- | --- | --- |
| 0–4 s | Open the homepage. **A typo** ("Fix a typo in an error message") is selected in the "Try a task" panel | What should I check first? |
| 4–10 s | Show the suggestion: Trivial change, Low risk, Low effort, first check "Inspect the diff and run the smallest relevant check." | Start with a focused check |
| 10–17 s | Select **A concurrency issue** ("Investigate a concurrency bug in the job queue worker"): Debugging, High risk, High effort | See why the risk changes |
| 17–23 s | Turn on **Same failure after a correction**. Only "Next step" animates and is marked "changed": "Escalate once: run one bounded diagnosis before retrying" | Decide when to escalate |
| 23–30 s | Press **Copy plan**, then **Install Zolqari** to open the install selector | Try Zolqari |

Optional extra beat: on the typo, turn on **Consequential**. Category, risk, effort and first check change, and the panel explains why.

## Transcript and captions

1. "What should I check first? Here's a typo." (Trivial change, low risk, low effort. First check: *Inspect the diff and run the smallest relevant check.*)
2. "Now a concurrency bug." (Debugging, high risk, high effort. First check: *Reproduce the failure, test one falsifiable hypothesis, and rerun the same check and relevant regressions.*)
3. "The same failure survived a correction." (Next step changes to *Escalate once: run one bounded diagnosis before retrying.*)
4. "It's advice only. It runs in your browser, nothing is sent, and the model doesn't change."

The decisions come from the v0.2.0 policy export that the site ships. Caption what is actually on screen.

Provide burned-in captions or a caption file, and a still image for platforms that don't autoplay.

## Still image

Use `website/public/screenshots/playground.png`: the concurrency example with "Same failure after a correction" turned on.

## Alt text

- **Playground screenshot** (`website/public/screenshots/playground.png`): "The Zolqari 'Try a task' panel. The concurrency example 'Investigate a concurrency bug in the job queue worker' is classified as Debugging with high risk and high suggested effort. 'Same failure after a correction' is on, and the next step, marked changed, says to escalate once with one bounded diagnosis. A note says the simulation runs locally and nothing is sent."
- **Overview screenshot** (`website/public/screenshots/overview.png`): "The Zolqari homepage. The headline asks 'How much work does this change need?' with buttons to try a task or install Zolqari, and the stable version v0.2.0. Beside it, the 'Try a task' panel shows the typo example classified as a trivial change with low risk and low effort."
- **Architecture screenshot** (`website/public/screenshots/architecture.png`): "The 'How it decides' section, titled 'From task to first check', with six stages from the task description to the suggested first check and escalation."
