# Tasks

## 1. Wave 2 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 phase handoffs (`epic-5-subagent-instructions-wave-2-phase-1-apply-flow-integration` and `epic-5-subagent-instructions-wave-2-phase-2-benchmarks-and-plugin-sync`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear cleanly in `openspec list`

## 2. Phase Planning and Execution Tracking

- [x] 2.1 Execute Phase 1 (`epic-5-subagent-instructions-wave-2-phase-1-apply-flow-integration`) via `apply-flow`: wire up-front `flow_config.py resolve --json` role-instruction injection with path-referenced files and gate precedence into `skills/apply-flow/SKILL.md` Steps 1–3 (including Step 3 fix-retry `implementer`), enforce Step 2 end-user-only User's Manual defaults and Step 3 verifier `Manual:` leakage `[GAP-k]` audit with `template_path`/`doc_writer` override recognition, add project `subagents.*.files` to Step 5's Commit Plan denylist, update `README.md`, sync `wave-execution-autonomy`, and verify existing unit tests (`python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v` and `python3 -m unittest discover -s tests -p 'test_*.py' -v`)
- [x] 2.2 Execute Phase 2 (`epic-5-subagent-instructions-wave-2-phase-2-benchmarks-and-plugin-sync`) via `apply-flow`: add dedicated `subagent_role_instructions_and_manual_guardrails` Effectiveness-First anchors in `tests/token_benchmark.py` (33 total checks), add strip-mutation and anchor tests in `tests/test_token_benchmark.py`, refresh `docs/benchmarks/token-baseline.json`, sync `token-footprint-benchmarking`, run multi-harness plugin sync/validation/packaging (`python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`), and verify `python3 tests/token_benchmark.py --check` and all `unittest` suites exit 0 with zero warnings

## Workflow follow-up

- Execute Phases 1 and 2 sequentially via `apply-flow` (Tier 3).
- When Phase 2 completes, validate `epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails --strict`, sync Wave 2 specs cleanly, archive Wave 2, and run `decisions.py sync --change epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails`.
