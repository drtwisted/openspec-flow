# Tasks

## 1. Effectiveness-First Anchors and Regression Tests

- [x] 1.1 Add the dedicated `subagent_role_instructions_and_manual_guardrails` anchor group to `_APPLY_FLOW_ANCHORS` in `tests/token_benchmark.py` (raising total anchor checks across all 4 skills from `32` to `33`), verifying up-front `flow_config.py resolve` role-instruction dispatch across `implementer`, `doc_writer`, and `verifier` (including Step 3 fix-retry `implementer`), path-referenced `resolved_path` file passing with explicit gate precedence, Step 2 end-user-only User's Manual defaults, Step 3 verifier `Manual:` leakage `[GAP-k]` audit with `template_path`/`doc_writer` override awareness, and Step 5 `subagents.*.files` Commit Plan denylist protection; verify `python3 tests/token_benchmark.py --json` reports `all_passed: true` and `total_checks: 33`
- [x] 1.2 Update `tests/test_token_benchmark.py` total anchor assertions from `32` to `33`, add strip-mutation regression cases in `test_stripping_mandatory_anchors_fails_check_even_when_smaller` covering every pattern in `apply-flow:subagent_role_instructions_and_manual_guardrails`, and add a dedicated `test_subagent_role_instructions_and_manual_guardrails_anchors_pass` test method; verify `python3 -m unittest discover -s tests -p 'test_*.py' -v` passes

## 2. Baseline Refresh and Multi-Harness Plugin Sync

- [x] 2.1 Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and verify `python3 tests/token_benchmark.py --check` exits 0 with zero warnings
- [x] 2.2 Run multi-harness plugin sync, strict validation, Codex packaging check, and all `unittest` suites (`python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s skills/plan-roadmap/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s tests -p 'test_*.py' -v`) and verify all exit 0 with zero warnings

## Workflow follow-up

- After Step 3 independent verification returns `VERDICT: PASS`, sync specs, archive Phase 2, run `decisions.py sync`, tick task 2.2 in parent wave `epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails`, then validate, sync specs, archive, and sync decisions for the completed parent wave.
