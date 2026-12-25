# Contributing

Keep changes small and reproducible. Explain the task or compatibility gap, record what you observed, and add a focused regression check whenever behavior changes.

## Before you open an issue

- **Wrong classification or a weak first check?** Use the [routing misclassification template](https://github.com/jyothiprajith1323/zolqari/issues/new?template=routing_misclassification.md). Include the exact command, the output fields that matter, and what you expected. Rewrite the task summary so it contains no private code, names or paths.
- **Bug?** Use the [bug report template](https://github.com/jyothiprajith1323/zolqari/issues/new?template=bug_report.md).
- **Idea?** Use the [feature request template](https://github.com/jyothiprajith1323/zolqari/issues/new?template=feature_request.md).
- **Security problem?** Follow [SECURITY.md](SECURITY.md). Do not open a public issue.

## Checks

From a clean checkout, run:

```sh
python3 -B scripts/check.py
./bin/codex-advisor validate
python3 -B -m unittest discover -s tests -v
python3 -B tests/scenarios.py --check
shellcheck bin/codex-advisor skills/advisor/bin/codex-advisor scripts/*.sh
```

`website/tests/docs-links.test.mjs` runs with `npm test` in `website/` (and in CI). It fails if a relative link or anchor in the README or `docs/` is broken, or if a "current stable" version disagrees with `marketplace/metadata.json`.

With a compatible Codex CLI on `PATH`, run `python3 -B tests/live_codex.py` for the isolated discovery and prompt test. The test creates a temporary home, checks the actual skill catalog and instruction context, and removes the fixture installation. It needs no login.

For website changes, run the commands in the [developer guide](docs/development.md#website).

## Rules

- Use conventional commits.
- Test installation changes in temporary homes, including existing and edited instruction files.
- Keep task fixtures synthetic.
- If you change the routing policy, update the relevant expectations and regenerate the scenario report with `python3 -B tests/scenarios.py`.
- Do not edit `docs/installation.md` or `docs/configuration.md` between releases. Both are packaged in the `full` archive. Add material to `docs/downloads.md` or `docs/settings.md` instead.
- Docs describe released behavior only. Planned or experimental work belongs in [docs/roadmap.md](docs/roadmap.md).
- Do not add claims about token savings, speed or cost unless a test or published benchmark backs them. See [evidence limits](docs/development.md#benchmark-protocol-and-evidence-limits).
- Add user-visible changes under `## Unreleased` in [CHANGELOG.md](CHANGELOG.md).

## More

[Developer guide](docs/development.md) · [File map](docs/file-map.md) · [Architecture](docs/architecture.md)
