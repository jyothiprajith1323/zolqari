# Failure and handoff protocol

1. Record the acceptance check, revision or baseline, modified paths, one bounded hypothesis, and a short sanitized error. Omit private code, secrets, unrelated history, and raw logs.
2. For failing tests, compiler errors, implementation failures, or unmet acceptance checks, rerun the same check after one evidenced correction. Use `--event test|compiler|implementation|acceptance` and add `--corrected --same-failure` only when both the check and normalized cause match. If the cause changed, investigate before raising effort.
3. Use `--event architecture` or `--event security` for a newly observed design or trust-boundary decision. Use `requirements`, `environment`, `permission`, or `quota` to represent a blocker. Increment `--escalations` for each upward transition taken for this task. Stop at the configured ceiling, and stop if an expert-tier consultation has already answered the same question.
4. Pass `--native-delegation` only when the interface exposes native delegation. Count occupied specialist slots from the runtime and pass `--active-specialists`. Recheck before spawning. Use `--independent` for genuinely independent work when a specialist already occupies a slot. Delegate only when the route is eligible, the user or governing instructions authorize it, and runtime controls verify the role, model, effort and read-only sandbox.
5. Start fresh native context where supported. If the interface requires a full history fork, keep the decision advisory. Use only the following fields, with revision, attempted checks and a sanitized error under evidence when relevant.

   - Objective
   - Relevant constraints, including read-only and no further delegation
   - Required files
   - Existing evidence
   - Acceptance criteria
   - Expected output

   Wait for the specialist's bounded answer. The original implementer runs the targeted check.
6. Record the result as pass, fail, or unverified. Use actual native metadata for a model execution claim. Keep the handoff in the current task; the companion stores no task history.
