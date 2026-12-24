# Tasks

## 1. Wave 1 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 Phase handoffs (`epic-3-configure-models-wave-1-phase-1-presets-and-mutations` and `epic-3-configure-models-wave-1-phase-2-attribution-diff-and-specs`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear cleanly in `openspec list`

## 2. Phase Planning and Execution Tracking

- [x] 2.1 Execute Phase 1 (`epic-3-configure-models-wave-1-phase-1-presets-and-mutations`) via `apply-wave`: implement built-in presets (`economy`, `balanced`, `quality`), canonical full/sparse YAML serializer, `presets`, `init --preset`, `set`, `unset`, and `reset` with `--dry-run`, pre-write strict validation, empty sparse-file cleanup, and unit tests; verify with `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_model_policy.py' -v`
- [x] 2.2 Execute Phase 2 (`epic-3-configure-models-wave-1-phase-2-attribution-diff-and-specs`) via `apply-wave` after Phase 1: implement layer-attribution provenance tracking, `show --layers`, `diff` with live-enum vs. abstract-tier fallback simulation, unit tests, `model-policy-cli` spec updates, and full repo checks; verify with `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s tests -p 'test_*.py' -v`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check`

## Workflow follow-up

- Execute Phases 1 and 2 in dependency order via `apply-wave`.
- Once all phases are archived and `[x]` above, validate `epic-3-configure-models-wave-1-policy-cli-mutations --strict`, sync `model-policy-cli` specs cleanly, archive Wave 1, and run `decisions.py sync --change epic-3-configure-models-wave-1-policy-cli-mutations`.
