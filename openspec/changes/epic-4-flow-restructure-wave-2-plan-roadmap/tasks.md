# Tasks

## 1. Wave 2 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 Phase handoffs (`epic-4-flow-restructure-wave-2-phase-1-roadmap-cli-and-tests`, `epic-4-flow-restructure-wave-2-phase-2-skill-and-plan-waves-integration`, and `epic-4-flow-restructure-wave-2-phase-3-benchmarks-and-plugin-sync`) containing only `.openspec.yaml` and `proposal.md`, and verify all three appear cleanly in `openspec list`

## 2. Phase Planning and Execution Tracking

- [x] 2.1 Plan, implement, verify, and archive Phase 1 (`epic-4-flow-restructure-wave-2-phase-1-roadmap-cli-and-tests`) via `apply-flow`: implement zero-dependency `skills/plan-roadmap/scripts/roadmap.py` (`roadmap.yaml` + append-only `parking_log`, `ROADMAP.md` renderer, namespaced `milestone`/`epic` CRUD + Parking Lot + strict interlink/cycle validator) and `skills/plan-roadmap/scripts/test_roadmap.py`, and verify with `python3 -m unittest discover -s skills/plan-roadmap/scripts -p 'test_*.py' -v`
- [ ] 2.2 Plan, implement, verify, and archive Phase 2 (`epic-4-flow-restructure-wave-2-phase-2-skill-and-plan-waves-integration`) via `apply-flow` (Depends on: 2.1): author `skills/plan-roadmap/SKILL.md` & `agents/openai.yaml`, add silent-no-op `roadmap.py` link/complete hooks to `skills/plan-waves/SKILL.md`, update `README.md`, `agent-plugin.json`, `scripts/release.py`, `.github/workflows/release.yml`, and `tests/test_release.py`, and verify with `python3 -m unittest discover -s skills/plan-roadmap/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`, and `python3 -m unittest tests/test_release.py -v`
- [ ] 2.3 Plan, implement, verify, and archive Phase 3 (`epic-4-flow-restructure-wave-2-phase-3-benchmarks-and-plugin-sync`) via `apply-flow` (Depends on: 2.2): add `plan-roadmap` Effectiveness-First anchors & strip tests to `tests/token_benchmark.py` and `tests/test_token_benchmark.py`, refresh `docs/benchmarks/token-baseline.json`, sync & validate all 4 target manifests (`scripts/sync_plugin.py --root .`, `scripts/validate_plugin.py --root . --strict`, `scripts/package_codex.py --root . --check`), and verify full benchmark + unit test suites exit 0

## Workflow follow-up

- Execute each scaffolded phase in dependency order via `apply-flow`.
- Once all phases are `[x]`, run `openspec validate epic-4-flow-restructure-wave-2-plan-roadmap --strict`, sync Wave 2 delta specs cleanly, archive `epic-4-flow-restructure-wave-2-plan-roadmap`, and run `decisions.py sync --change epic-4-flow-restructure-wave-2-plan-roadmap`.
