# Spec Delta

## ADDED Requirements

### Requirement: Configure-Models Skill Structural Invariants and 3-Skill Baseline
`tests/token_benchmark.py` and `tests/test_token_benchmark.py` SHALL enforce 5 Effectiveness-First structural anchors on `skills/configure-models/SKILL.md` (sibling `model_policy.py` CLI + hard stop, `--dry-run` preview + interactive prompting, strict `verifier` floor / `ceiling` gate, sparse project override + reset, and multi-harness fallback + no-auto-commit git discipline), fail `--check` when any anchor is stripped, and refresh `docs/benchmarks/token-baseline.json` for the 3-skill layout.

#### Scenario: Stripping any configure-models invariant anchor fails benchmark check
- **WHEN** a strip test removes the `model_policy.py` CLI/hard-stop anchor, `--dry-run` preview rule, `verifier` floor/ceiling guardrail, sparse project override/reset guidance, or multi-harness fallback/no-auto-commit rule from `skills/configure-models/SKILL.md`
- **THEN** `python3 tests/token_benchmark.py --check` exits non-zero and identifies the missing `configure-models` anchor even if Surface 1 token count decreases

#### Scenario: Refreshed 3-skill baseline and full multi-harness validation pass cleanly
- **WHEN** Wave 2 refreshes `docs/benchmarks/token-baseline.json` and syncs all target manifests via `scripts/sync_plugin.py --root .`
- **THEN** `tests/token_benchmark.py --check`, `unittest` suites, `scripts/validate_plugin.py --strict`, and `scripts/package_codex.py --check` all exit 0 with zero warnings
