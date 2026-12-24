# Tasks

## 1. Wave 2 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 Phase handoffs (`epic-3-configure-models-wave-2-phase-1-skill-and-cross-links` and `epic-3-configure-models-wave-2-phase-2-benchmarks-and-plugin-sync`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear cleanly in `openspec list`

## 2. Phase Planning and Execution Tracking

- [x] 2.1 Execute Phase 1 (`epic-3-configure-models-wave-2-phase-1-skill-and-cross-links`) via `apply-wave`: author `skills/configure-models/SKILL.md` and `skills/configure-models/agents/openai.yaml`, add concise cross-link in `skills/apply-wave/SKILL.md`, update `README.md` and `agent-plugin.json`, and verify with `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v` and `openspec validate epic-3-configure-models-wave-2-phase-1-skill-and-cross-links --strict`
- [x] 2.2 Execute Phase 2 (`epic-3-configure-models-wave-2-phase-2-benchmarks-and-plugin-sync`) via `apply-wave` after Phase 1: add `_CONFIGURE_MODELS_ANCHORS` and strip tests in `tests/token_benchmark.py` and `tests/test_token_benchmark.py`, sync all target manifests via `scripts/sync_plugin.py --root .`, refresh `docs/benchmarks/token-baseline.json`, and verify `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, `python3 tests/token_benchmark.py --check`, and all `unittest` suites exit 0 with zero warnings

## Workflow follow-up

- Execute Phases 1 and 2 in dependency order via `apply-wave`.
- Once all phases are archived and `[x]` above, validate `epic-3-configure-models-wave-2-configure-models-skill --strict`, sync `wave-execution-autonomy` and `token-footprint-benchmarking` specs cleanly, archive Wave 2, and run `decisions.py sync --change epic-3-configure-models-wave-2-configure-models-skill`.
