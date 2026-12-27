# Tasks

## 1. Wave 3 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 Phase handoffs (`epic-4-flow-restructure-wave-3-phase-1-flow-config-cli-and-tests`, `epic-4-flow-restructure-wave-3-phase-2-apply-flow-user-manual-step`, and `epic-4-flow-restructure-wave-3-phase-3-benchmarks-and-plugin-sync`) containing only `.openspec.yaml` and `proposal.md`, and verify all three appear cleanly in `openspec list`

## 2. Phase Planning and Execution Tracking

- [x] 2.1 Plan, implement, verify, and archive Phase 1 (`epic-4-flow-restructure-wave-3-phase-1-flow-config-cli-and-tests`) via `apply-flow`: implement self-contained zero-dependency `skills/apply-flow/scripts/flow_config.py` (layered `flow-config.yaml`, 6-field `docs:` schema, `show`/`resolve`/`init`/`set`/`unset`/`reset`/`validate`/`detect-docs`) and `skills/apply-flow/scripts/test_flow_config.py`, and verify with `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`
- [ ] 2.2 Plan, implement, verify, and archive Phase 2 (`epic-4-flow-restructure-wave-3-phase-2-apply-flow-user-manual-step`) via `apply-flow` (Depends on: 2.1): renumber `skills/apply-flow/SKILL.md` cleanly to Steps 0–5 integrating Step 2 User's Manual Sync (greenfield/brownfield adoption, `internal-only` auto-skip, `writer_band` subagent), Step 3 combined independent verifier `Manual:` audit, Step 4 archive/sync, and Step 5 `openspec/flow-config.yaml`/template denylist vs. `manual_dir` allowance; update `skills/plan-waves/SKILL.md` Tier 3 summary and `README.md`; verify unit test suites pass cleanly
- [ ] 2.3 Plan, implement, verify, and archive Phase 3 (`epic-4-flow-restructure-wave-3-phase-3-benchmarks-and-plugin-sync`) via `apply-flow` (Depends on: 2.2): update `tests/token_benchmark.py` and `tests/test_token_benchmark.py` for Steps 0–5 and User's Manual/`flow_config.py` anchors + strip tests, refresh `docs/benchmarks/token-baseline.json`, sync & validate all 4 target manifests (`scripts/sync_plugin.py --root .`, `scripts/validate_plugin.py --root . --strict`, `scripts/package_codex.py --root . --check`), and verify full benchmark + unit test suites exit 0

## Workflow follow-up

- Execute each scaffolded phase in dependency order via `apply-flow`.
- Once all phases are `[x]`, run `openspec validate epic-4-flow-restructure-wave-3-user-manual-docs --strict`, sync Wave 3 delta specs cleanly, archive `epic-4-flow-restructure-wave-3-user-manual-docs`, and run `decisions.py sync --change epic-4-flow-restructure-wave-3-user-manual-docs`.
