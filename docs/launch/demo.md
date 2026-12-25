# Demo storyboard and transcript

> **DRAFT. The owner must approve before recording or publishing.** Capture real output from the deployed playground. Do not show credentials, terminal usernames, private paths or simulated savings counters. If the shipped product cannot do one of these steps, replace the step rather than faking it.

## Storyboard (about 30 seconds)

| Time | Screen | Caption |
| --- | --- | --- |
| 0–4 s | Open the public playground at `/playground/`, where the example task "Rename a variable" is selected by default | What should I check first? |
| 4–10 s | Select **Run routing preview** and show the classification, risk, effort and verification panels | Start with a focused check |
| 10–17 s | Switch the example task to "Investigate a concurrency bug" and run it (Debugging, high risk, high effort) | See why the risk changes |
| 17–23 s | Set "Previous matching failures" to "1 · after correction" and run again (Escalation: Escalate) | Decide when to escalate |
| 23–30 s | Open the install page and press **Copy** on an install command | Try Zolqari |

*Changed from the source plan:* the last step originally said "Copy a plan". The deployed playground has no button for copying a plan, but the install page's command blocks have a **Copy** button (checked on https://zolqari.pages.dev/ on 2026-12-24), so the step uses that instead. Before recording, check the labels against the deployed site, because the website may change separately from this kit.

## Transcript and captions

1. "What should I check first? Here's a variable rename." (Result: trivial, low risk, low effort. Verification: *Inspect the diff and run the smallest relevant check.*)
2. "Now a concurrency bug." (Result: debugging, high risk, high effort. Verification: *Reproduce the failure, test one falsifiable hypothesis, and rerun the same check and relevant regressions.*)
3. "The same failure survived a correction." (Result: escalate. *Seek one read-only diagnosis, then return the bounded plan to the original implementer.*)
4. "It's advice only. Nothing runs, and the model doesn't change. Try it at zolqari.pages.dev."

These lines match the v0.2.0 planner's output for the same inputs. The playground's labels can be worded differently. Caption what is actually on screen.

Provide burned-in captions or a caption file, and a still image for platforms that don't autoplay.

## Still image

Use `website/public/screenshots/playground.png`, which shows the concurrency example with escalation.

## Alt text

- **Playground screenshot:** "The Zolqari playground. A concurrency bug example is classified as Debugging with high risk and high reasoning effort. The advisory output says to escalate after a repeated failure and to reproduce the failure and test one falsifiable hypothesis. The output is labeled as a local simulation with no execution."
- **Overview screenshot** (`website/public/screenshots/overview.png`): "The Zolqari home page. The headline reads 'Every task. The right intelligence.' Beside it, an example plan for 'Debug a concurrency issue in the worker' shows Debugging, high risk, high reasoning effort, the current session model, and the next check, labeled advisory only."
- **Architecture screenshot** (`website/public/screenshots/architecture.png`): "The 'Follow the route' section. A timeline runs from user task through classification, routing policy, specialist selection, execution and verification to completion or escalation, with the routing policy stage selected and described."

The overview screenshot carries the tagline "Open-source routing for Codex CLI". Its wording is older than the launch positioning, so in posts, pair it with the positioning sentence.
