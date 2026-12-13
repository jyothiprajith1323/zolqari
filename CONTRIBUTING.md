# Contributing

Keep changes small and reproducible. Explain the task or compatibility gap, record the observed behavior, and add a focused regression check when behavior changes.

From a clean checkout, run:

```sh
python3 -B scripts/check.py
./bin/codex-advisor validate
python3 -B -m unittest discover -s tests -v
python3 -B tests/scenarios.py --check
shellcheck bin/codex-advisor skills/advisor/bin/codex-advisor scripts/*.sh
```

With a compatible Codex CLI on `PATH`, run `python3 -B tests/live_codex.py` for the isolated discovery and prompt test. The test creates a temporary home, checks the actual skill catalog and instruction context, and removes the fixture installation. It needs no login.

Use conventional commits. Test installation changes in temporary homes, including existing and edited instructions. Keep task fixtures synthetic. Changes to the routing policy should update the relevant expectations and regenerate the scenario report with `python3 -B tests/scenarios.py`.
