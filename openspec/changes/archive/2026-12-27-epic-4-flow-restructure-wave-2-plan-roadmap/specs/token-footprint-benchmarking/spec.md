# Spec Delta

## ADDED Requirements

### Requirement: Plan-Roadmap Skill Structural Invariants and 4-Skill Baseline
`tests/token_benchmark.py` and `tests/test_token_benchmark.py` SHALL enforce Effectiveness-First structural anchors on `skills/plan-roadmap/SKILL.md` (Explore-First Gate + non-echo, `roadmap.py` CLI + broken-CLI hard stop, Parking Lot & active-item `--force --reason` guard, `decisions.py --general` tracking, and mandatory Commit Plan approval + non-echo), fail `--check` when any anchor is stripped, and refresh `docs/benchmarks/token-baseline.json` for the 4-skill layout.

#### Scenario: Stripping any plan-roadmap invariant anchor fails benchmark check
- **WHEN** a strip test removes a mandatory `plan-roadmap` anchor (Explore-First Gate, `roadmap.py` CLI/hard stop, Parking Lot `--force` guard, `decisions.py --general`, or Commit Plan approval/non-echo) from `skills/plan-roadmap/SKILL.md`
- **THEN** `python3 tests/token_benchmark.py --check` exits non-zero and identifies the missing `plan-roadmap` anchor even if Surface 1 token count decreases

#### Scenario: Refreshed 4-skill baseline and full multi-harness validation pass cleanly
- **WHEN** Wave 2 Phase 3 refreshes `docs/benchmarks/token-baseline.json` and syncs all target manifests via `scripts/sync_plugin.py --root .`
- **THEN** `tests/token_benchmark.py --check`, `unittest` suites across `skills/apply-flow/scripts`, `skills/plan-roadmap/scripts`, and `tests/`, `scripts/validate_plugin.py --strict`, and `scripts/package_codex.py --check` all exit 0 with zero warnings
