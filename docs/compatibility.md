# Compatibility

This matrix describes **v0.2.0**. [Release history](https://github.com/jyothiprajith1323/zolqari/releases)

Status values: **Released** means shipped in v0.2.0 and covered by tests. **Experimental** means it ships, but depends on host features this project has not verified end to end. **Planned** means it is not in any release yet (see the [roadmap](roadmap.md)). **Unsupported** means it is out of scope.

## Feature matrix

| Feature | Status | Since | Tested with | Evidence and limits |
| --- | --- | --- | --- | --- |
| Offline policy, model registry and escalation | Released | 0.1.0 | Python 3.11 on ubuntu-24.04 and macos-15 (CI) | User-confirmed model eligibility, suggested reasoning effort, focused checks and repeat-failure decisions. The planner makes no model calls. `tests/test_policy.py` |
| Terminal planner `bin/zolqari` | Released | 0.2.0 | Same CI matrix | `bin/cadv` and `bin/codex-advisor` remain. `test_checkout_alias_forwards_to_current_planner` |
| Standalone Codex skill and managed install | Released | 0.1.0 | Codex CLI 0.177.4 on WSL2 (local isolated run); synthetic Codex fixtures in CI | Bash, Python 3.11+, and Codex CLI 0.177.4 or newer as the minimum tested version. User and repository scopes, plus opt-in persistent guidance. `tests/test_install.py`, `tests/live_codex.py` |
| Linux x86_64 and WSL2 | Supported | 0.1.0 | ubuntu-24.04 CI; WSL2 locally | Installer and regression tests run on Linux. The local native CLI integration was exercised on WSL. Linux diagnostics see only the visible cgroup and PID namespace. |
| macOS | Platform-dependent | 0.1.0 | macos-15 CI (offline tests only) | The portable installer and the test matrix target macOS. This release audit did not exercise live native integration on macOS. |
| Economy, Quality, Conservation and usage observations | Released | 0.2.0 | CI | The planner keeps required checks and accepts a remaining percentage you supply. It does not query account quotas. `test_usage_thresholds_checkpoint_and_verification_floors`, `test_presets_and_observed_usage` |
| Advisory and automatic modes | Released | 0.1.0 | CI | Automatic mode picks a policy per task and can mark a native handoff `eligible_if_authorized`. Both modes report `execution: none`. |
| Native plugin and optional agents | Experimental | 0.2.0 | Packaging tests only (`tests/test_plugin.py`); `tests/live_native.py` needs a host with native plugin commands | Sources and deterministic packaging are available. The host must expose and authorize native tools and the relevant role, and provide the required permissions. |
| Agensi ZIP | Platform testing pending | 0.2.0 | Local extraction and isolated planner (`tests/test_marketplace.py`) | ZIP structure and the isolated Python entrypoint are verified locally. Live delivery, review and creator-account checks are pending. |
| Browser playground | Released | 0.2.0 | Chromium through Playwright (`website/tests/browser`) | A local simulation of the policy, exported from the Python planner and checked against parity fixtures. Example model tiers are synthetic. |
| Separate manual, auto and hybrid execution modes | Planned | n/a | n/a | Not in v0.2.0. See the [roadmap](roadmap.md). |
| Windows outside WSL, global scheduling, shared server | Unsupported | n/a | n/a | There is no shared Advisor server, hosted model router or machine-wide job coordinator. |
| Automatic parent model changes and quota retrieval | Unsupported | n/a | n/a | Advisor recommends settings. Codex applies changes the user selects. |
| Public Agensi listing | Planned | n/a | n/a | Needs a review by the account owner and explicit authorization to submit. |

## Versions

| Component | Version or range |
| --- | --- |
| Zolqari | 0.2.0 (`VERSION` in `skills/advisor/scripts/config.py`) |
| Python | 3.11 or newer (checked at startup by `main.py`; CI uses 3.11) |
| Codex CLI | 0.177.4 minimum tested (`MIN_CODEX` in `skills/advisor/scripts/integration.py`). Later versions are not individually verified. |
| Node (website only) | 24 or newer (`website/package.json` engines; CI pins 24.22.3) |
