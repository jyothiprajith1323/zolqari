# Claims and evidence

Each claim made in the README and the docs, with its evidence: a test, a source path, or a stated limitation. Checked against the v0.2.0 source at commit `87f1f87`. When you add a claim to the docs, add a row here.

| Claim | Evidence | Status |
| --- | --- | --- |
| The planner makes no model calls and runs nothing (`execution: none`) | `decide()` in `skills/advisor/scripts/policy.py` always returns `"execution": "none"`. Checked in `test_representative_scenarios`. `tests/benchmark_routing.py` reports `"model_calls": 0`. | Verified |
| No network use, no telemetry | No network modules are imported in `skills/advisor/scripts/`. The `doctor` probe runs only `codex` version and help in an empty temporary home (`probe()` in `integration.py`). | Verified by source review. No dedicated network-denial test. |
| No task history is stored. The objective is not echoed in logs. | `test_privacy_logging_and_budget` | Verified |
| Optional stderr logging contains only category, risk and action | `task_output()` in `main.py`, `test_privacy_logging_and_budget` | Verified |
| `./bin/zolqari plan 'Rename a variable'` prints the output shown in the README | Run on 2026-12-24 with an empty `XDG_CONFIG_HOME`. Category, effort and action are covered by `test_representative_scenarios`. | Verified, captured output |
| Concurrency and debugging wording is classified as high risk. A repeated identical failure gives `escalate`. A changed failure gives `stop`. | `test_escalation_and_blockers`, and the README examples, run on 2026-12-24 | Verified |
| Classification is keyword-based and sensitive to wording ("A queue worker sometimes processes the same job twice" gives `routine`) | `RULES` in `policy.py`. Run on 2026-12-24 with the CLI and the released Agensi `route.py`. | Stated limitation |
| Python 3.11+ is required | Startup check in `main.py`. CI uses 3.11. | Verified |
| Codex CLI 0.177.4 is the minimum tested version | `MIN_CODEX` in `integration.py`. The v0.1.0 notes record that "Codex CLI 0.177.4 on WSL passed isolated user and project skill discovery". The v0.2.0 notes say "Linux and WSL2 are tested locally." | Owner-reported. Not repeated in this pass. |
| Linux and macOS are tested in CI | Matrix in `.github/workflows/ci.yml`: ubuntu-24.04, macos-15 | Verified (workflow definition) |
| Windows outside WSL is unsupported | `manage.py` rejects other platforms ("Supported platforms are Linux, macOS, and WSL.") | Verified |
| Configuration precedence (a project can only lower limits, cannot enable logging or automatic mode, and `always` review wins) | `load_config()` in `config.py`. `test_project_cannot_enable_logging_or_automatic_mode`, `test_project_cannot_raise_the_user_escalation_ceiling`, `test_resource_configuration_and_usage_observations` | Verified |
| `max_escalations` defaults to 2, and the user can set 0 to 16 | `Config` and `ESCALATION_CEILING` in `config.py`. `test_configuration_validation_and_overrides` rejects 17. | Verified |
| Usage thresholds: above 60% balanced, 30–60% economy, below 30% conservation, below 15% checkpoint | `usage_status()` in `policy.py`. `test_usage_thresholds_checkpoint_and_verification_floors` | Verified |
| Every policy keeps the effort floor and required verification | `test_usage_thresholds_checkpoint_and_verification_floors`, `test_presets_and_observed_usage` | Verified |
| The registry ships empty, and the current model is kept when nothing fits | `Config.models` defaults to `{}`. `test_advisory_only_fallback_and_native_gate`. `models` output from 2026-12-24. | Verified |
| A native handoff needs automatic mode, a free slot, a configured agent and authorization | `native_eligible` in `decide()`. `test_advisory_only_fallback_and_native_gate`, `test_resource_slots_require_capacity_and_independent_work` | Verified |
| Manual, auto and hybrid execution modes | Not present in the v0.2.0 source | Planned (roadmap) |
| Install, update and uninstall keep user files, back up instruction edits and refuse to overwrite edited files | `tests/test_install.py` (ten tests) | Verified |
| Exit codes 0, 1 (`doctor` only) and 2 | `main()` and the `__main__` handler in `main.py` | Verified by source review |
| Five archives plus `SHA256SUMS`. The two Agensi ZIP names are identical. | v0.2.0 release asset list and `SHA256SUMS` (fetched 2026-12-24). `test_release_adds_identical_upload_alias_and_verifiable_checksums` | Verified |
| Website `/downloads/` ZIPs match the release | On 2026-12-24, `scripts/package_marketplace.py` run on this tree produced a `SHA256SUMS` identical to the release's. The production `agensi` and `full` ZIPs from zolqari.pages.dev hashed to the release values. | Verified. Holds only while the packaged files are unchanged. |
| The Agensi planner rejects input over 20,000 characters | `test_standalone_planner_rejects_oversized_and_invalid_requests` | Verified |
| The browser playground matches the Python policy | `website/tests/policy.test.mjs` (parity fixtures) | Covered by CI. npm is blocked in this pass, so not run here. |
| The website passes automated accessibility checks | axe checks in `website/tests/browser/site.spec.ts`, run by `pages.yml` | Covered by CI. Not run here. |
| Native plugin and specialist roles | `tests/test_plugin.py` covers packaging only | Experimental |
| Hosted Agensi delivery | Not tested | Pending |
| `zolqari.is-a.software` serves the site | Active on 2026-12-25: CNAME, Pages status and certificate verified; see [test report](test-report-2026-12-25.md) | Verified |
| Token, cost or speed savings | Owner-run pilots found advice overhead, and one automatic Codex run falsely reported an edit | **Not supported. Must not be claimed.** |
