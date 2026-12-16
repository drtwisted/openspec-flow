# Tasks

## 1. Baseline Snapshot & Quantitative Audit Report

- [x] 1.1 Generate `docs/benchmarks/token-baseline.json` by running `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and verify `python3 tests/token_benchmark.py --check` exits 0 with zero warnings and 12/12 Effectiveness-First invariants passing
- [x] 1.2 Author `docs/benchmarks/token-audit.md` grounded verbatim in `docs/benchmarks/token-baseline.json` (Executive Summary, full 4-surface quantitative tables and analysis including Wave 2 `references/*.md` trade-off data, Surface 2 `N=5/20/50` + validation counts, Surface 3 Step 1/2 + PASS/FAIL payloads, Surface 4 interactive gate echo audit, and a prioritized Waves 2–4 optimization roadmap with Effectiveness-First Guardrail risk/mitigation assessments) and verify every cited metric matches `docs/benchmarks/token-baseline.json`

## 2. End-to-End Repository Verification

- [x] 2.1 Run full verification suite (`python3 tests/token_benchmark.py --check`, `python3 -m unittest discover -s tests -v`, `python3 skills/apply-wave/scripts/test_decisions.py`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check` confirming zero `docs/` files packaged, `openspec validate epic-1-token-efficiency-wave-1-phase-2-baseline-and-audit-report --strict`, and `python3 skills/apply-wave/scripts/decisions.py validate --change epic-1-token-efficiency-wave-1-phase-2-baseline-and-audit-report --strict`) and confirm all pass cleanly
