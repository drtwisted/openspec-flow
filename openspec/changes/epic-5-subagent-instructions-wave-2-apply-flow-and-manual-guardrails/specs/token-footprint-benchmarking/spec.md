# Spec Delta

## ADDED Requirements

### Requirement: Subagent Role Instructions and End-User Manual Guardrail Structural Invariants
`tests/token_benchmark.py` and `tests/test_token_benchmark.py` SHALL enforce a dedicated `subagent_role_instructions_and_manual_guardrails` anchor group on `skills/apply-flow/SKILL.md` (33 total checks across all 4 skills) with strip-mutation regression tests, fail `--check` whenever any anchor pattern is stripped even when size decreases, refresh `docs/benchmarks/token-baseline.json`, and pass multi-harness plugin sync and validation.

#### Scenario: Stripping role-instruction or end-user manual guardrail anchors fails benchmark check
- **WHEN** a strip-mutation test removes any pattern in `apply-flow:subagent_role_instructions_and_manual_guardrails` (role-instruction resolution/injection across `implementer`/`doc_writer`/`verifier`, path-referenced `resolved_path` files, gate precedence, Step 2 end-user-only manual default, Step 3 leakage `[GAP-k]` audit with `template_path`/`doc_writer` override check, or Step 5 `subagents.*.files` denylist) from `skills/apply-flow/SKILL.md`
- **THEN** `python3 tests/token_benchmark.py --check` exits non-zero and names `apply-flow:subagent_role_instructions_and_manual_guardrails` even if Surface 1 token count decreases

#### Scenario: Refreshed baseline and multi-harness plugin checks pass cleanly after Wave 2
- **WHEN** Wave 2 Phase 2 updates `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and syncs manifests via `python3 scripts/sync_plugin.py --root .`
- **THEN** `python3 tests/token_benchmark.py --check`, all `unittest` suites (`skills/apply-flow/scripts`, `skills/plan-roadmap/scripts`, `tests/`), `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` all exit 0 with zero warnings
