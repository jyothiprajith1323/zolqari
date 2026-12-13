# Compatibility

GitHub identifies **v0.1.0** as the latest published release. Development packages generated from the current source are marked **v0.2.0 preview**. [Release history](https://github.com/jyothiprajith1323/codex-advisor/releases)

| Surface | Status | Evidence and limits |
| --- | --- | --- |
| Offline policy, model registry and escalation | Released | User-confirmed model eligibility, recommended reasoning effort, focused checks and repeat-failure decisions. The planner makes zero model calls. |
| Standalone Codex skill and managed install | Released | Bash, Python 3.11+, and minimum tested Codex CLI 0.177.4. User and repository scopes, plus opt-in persistent guidance. |
| Linux x86_64 and WSL2 | Supported | Installer and regression tests run on Linux. The local native CLI integration was exercised on WSL. Linux diagnostics see only the visible cgroup and PID namespace. |
| macOS | Platform-dependent | The portable installer and test matrix target macOS. This release audit did not exercise live native integration on macOS. |
| Economy, Quality, Conservation and usage observations | Source preview | The current planner preserves required checks and accepts a user-supplied remaining percentage. It does not query account quotas. |
| Native plugin and optional agents | Experimental | Sources and deterministic packaging are available. The host must expose and authorize native tools and the relevant role, and provide the required permissions. |
| Agensi ZIP | Platform testing pending | ZIP structure and isolated Python entrypoint are verified locally. Live delivery, review and creator-account checks are pending. |
| Windows outside WSL, global scheduling, shared server | Unsupported | There is no shared Advisor server, hosted model router or machine-wide job coordinator. |
| Automatic parent model changes and quota retrieval | Unsupported | Advisor recommends settings. Codex applies user-selected changes. |
| Public Agensi listing | Planned | Account owner review and explicit submission authorization are required. |
