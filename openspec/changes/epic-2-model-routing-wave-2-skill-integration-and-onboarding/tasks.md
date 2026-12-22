# Tasks

## 1. Wave 2 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 phase handoffs (`epic-2-model-routing-wave-2-phase-1-skill-integration-and-onboarding` and `epic-2-model-routing-wave-2-phase-2-anchors-benchmarks-and-sync`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear cleanly in `openspec list`

## 2. Phase Planning and Execution Tracking

- [ ] 2.1 Execute `epic-2-model-routing-wave-2-phase-1-skill-integration-and-onboarding` via `apply-wave`: integrate `model_policy.py`, first-run onboarding gate, signal-grounded band routing, cost-ceiling stop, verifier floor, 1-fail logic-gap retry step-up, and Step 4 denylist update into `skills/apply-wave/SKILL.md`, synchronize `skills/plan-waves/SKILL.md` and `README.md`, and verify with `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check`
- [ ] 2.2 Execute `epic-2-model-routing-wave-2-phase-2-anchors-benchmarks-and-sync` via `apply-wave` (Depends on: `epic-2-model-routing-wave-2-phase-1-skill-integration-and-onboarding`): update `tests/token_benchmark.py` structural anchors and `tests/test_token_benchmark.py` strip tests, refresh `docs/benchmarks/token-baseline.json`, and verify with `python3 tests/token_benchmark.py --check`, `python3 -m unittest discover -s tests -v`, `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check`

## Workflow follow-up

- Run Phase 1 and Phase 2 sequentially via `apply-wave`.
- Once all Phase tasks above are `[x]`, validate `epic-2-model-routing-wave-2-skill-integration-and-onboarding --strict`, sync deltas to main specs, archive Wave 2, and run `decisions.py sync --change epic-2-model-routing-wave-2-skill-integration-and-onboarding`.
