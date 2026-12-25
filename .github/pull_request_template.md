## Change and motivation

## Verification

List commands and observed outcomes. Mark simulated and live Codex checks separately.

- [ ] `python3 -B -m unittest discover -s tests -v`
- [ ] `python3 -B tests/scenarios.py --check` (and regenerated if the policy changed)
- [ ] Website checks from `docs/development.md`, if `website/` changed

## Compatibility and security

List any changed trust boundary, installer side effect, or configuration behavior.

## Documentation

- [ ] User-visible changes are under `## Unreleased` in `CHANGELOG.md`.
- [ ] Docs describe released behavior only. Planned work is in `docs/roadmap.md`.
- [ ] `docs/installation.md` and `docs/configuration.md` are unchanged, unless this PR is a release.
- [ ] No unsupported claims about savings, speed or cost.
