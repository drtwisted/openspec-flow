# Tasks

## 1. Wave 1 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 Phase handoffs (`epic-4-flow-restructure-wave-1-phase-1-skill-rename-and-generalization` and `epic-4-flow-restructure-wave-1-phase-2-benchmarks-manifests-and-specs`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear cleanly in `openspec list`

## 2. Phase Planning and Execution Tracking

- [x] 2.1 Plan, implement, verify, and archive Phase 1 (`epic-4-flow-restructure-wave-1-phase-1-skill-rename-and-generalization`) via `apply-wave` / `apply-flow`: move `skills/apply-wave/` to `skills/apply-flow/`, generalize standalone + wave-phase execution with narrow frontmatter triggers, update `plan-waves`, `configure-models`, `README.md`, `agent-plugin.json`, `scripts/release.py`, and `tests/test_release.py`, and verify with `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v` and `python3 -m unittest tests/test_release.py -v`
- [ ] 2.2 Plan, implement, verify, and archive Phase 2 (`epic-4-flow-restructure-wave-1-phase-2-benchmarks-manifests-and-specs`) via `apply-flow` (Depends on: 2.1): migrate `tests/token_benchmark.py` and `tests/test_token_benchmark.py` (including zero-stale-`apply-wave` regression test), refresh `docs/benchmarks/token-baseline.json`, sync & validate multi-harness manifests (`scripts/sync_plugin.py --root .`, `scripts/validate_plugin.py --root . --strict`, `scripts/package_codex.py --root . --check`), and verify all 7 specs plus full unit/benchmark suites exit 0

## Workflow follow-up

- Execute each scaffolded phase in dependency order via `apply-wave` (Phase 1) and `apply-flow` (Phase 2).
- Once all phases are `[x]`, run `openspec validate epic-4-flow-restructure-wave-1-apply-flow --strict`, sync Wave 1 delta specs across all 7 capabilities cleanly, archive `epic-4-flow-restructure-wave-1-apply-flow`, and run `decisions.py sync --change epic-4-flow-restructure-wave-1-apply-flow`.
