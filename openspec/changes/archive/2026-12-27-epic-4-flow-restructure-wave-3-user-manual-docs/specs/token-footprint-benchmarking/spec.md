# Spec Delta

## ADDED Requirements

### Requirement: User's Manual Flow-Config Structural Invariants and Steps 0-5 Baseline
`tests/token_benchmark.py` and `tests/test_token_benchmark.py` SHALL enforce Steps 0–5 Effectiveness-First anchors on `skills/apply-flow/SKILL.md` (`flow_config.py`, Step 2 User's Manual sync + `internal-only` skip + template adoption, Step 3 `Manual:` verifier audit, and Step 5 `openspec/flow-config.yaml` denylist), fail `--check` when stripped, and refresh `docs/benchmarks/token-baseline.json`.

#### Scenario: Stripping flow-config or User's Manual anchors fails benchmark check
- **WHEN** a strip test removes the `flow_config.py` anchor, Step 2 User's Manual sync / `internal-only` skip rule, Step 3 `Manual:` verifier audit line, or Step 5 `openspec/flow-config.yaml` denylist from `skills/apply-flow/SKILL.md`
- **THEN** `python3 tests/token_benchmark.py --check` exits non-zero and identifies the missing anchor even if Surface 1 token count decreases

#### Scenario: Refreshed Steps 0-5 baseline and full multi-harness validation pass cleanly
- **WHEN** Wave 3 Phase 3 refreshes `docs/benchmarks/token-baseline.json` and syncs all target manifests via `scripts/sync_plugin.py --root .`
- **THEN** `tests/token_benchmark.py --check`, `unittest` suites across `skills/apply-flow/scripts`, `skills/plan-roadmap/scripts`, and `tests/`, `scripts/validate_plugin.py --strict`, and `scripts/package_codex.py --check` all exit 0 with zero warnings
