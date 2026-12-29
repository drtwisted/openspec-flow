# Tasks

## 1. Wave 1 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 phase handoffs (`epic-6-configure-flow-wave-1-phase-1-skill-and-cross-links` and `epic-6-configure-flow-wave-1-phase-2-benchmarks-and-plugin-sync`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear cleanly in `openspec list`

## 2. Phase Planning and Execution Tracking

- [x] 2.1 Execute Phase 1 (`epic-6-configure-flow-wave-1-phase-1-skill-and-cross-links`) via `apply-flow`: author `skills/configure-flow/SKILL.md` and `skills/configure-flow/agents/openai.yaml`, add concise `configure-flow` cross-link to `skills/apply-flow/SKILL.md` Flow Config Policy, update `README.md`, `agent-plugin.json`, and `docs/manual/flow-config.md`, sync `wave-execution-autonomy`, and verify existing unit tests (`python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s skills/plan-roadmap/scripts -p 'test_*.py' -v`, and `python3 -m unittest discover -s tests -p 'test_*.py' -v`)
- [x] 2.2 Execute Phase 2 (`epic-6-configure-flow-wave-1-phase-2-benchmarks-and-plugin-sync`) via `apply-flow`: add `_CONFIGURE_FLOW_ANCHORS` (5 anchor groups, raising total checks from `33` to `38` across 5 skills) in `tests/token_benchmark.py`, update assertions and add strip-mutation + anchor tests in `tests/test_token_benchmark.py`, refresh `docs/benchmarks/token-baseline.json`, sync `token-footprint-benchmarking`, run multi-harness plugin sync/validation/packaging (`python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`), and verify `python3 tests/token_benchmark.py --check` and all `unittest` suites exit 0 with zero warnings

## Workflow follow-up

- Execute Phases 1 and 2 sequentially via `apply-flow` (Tier 3).
- When Phase 2 completes, validate `epic-6-configure-flow-wave-1-configure-flow-skill --strict`, sync Wave 1 specs cleanly, archive Wave 1, and run `decisions.py sync --change epic-6-configure-flow-wave-1-configure-flow-skill`.
