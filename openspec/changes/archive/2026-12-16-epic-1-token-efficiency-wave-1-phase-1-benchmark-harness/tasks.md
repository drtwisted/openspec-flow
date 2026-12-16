# Tasks

## 1. Benchmark Engine & 4-Surface Analyzers

- [x] 1.1 Implement core estimator (`estimate_tokens`, `measure_text`) and Surfaces 1–4 analyzers (`surface_1_skills`, `surface_2_cli`, `surface_3_subagents`, `surface_4_gates`) in `tests/token_benchmark.py` using Python 3 stdlib only, and verify `python3 tests/token_benchmark.py --json` runs deterministically with all four surfaces populated
- [x] 1.2 Implement Effectiveness-First structural invariant checks (`apply-wave` and `plan-waves` anchors), baseline writing (`--write-baseline`), regression gating (`--check` with `+2%` warn / `+5%` fail), Markdown reporting (`--markdown`), and optional repeatable `--transcript` parsing (JSONL + Markdown/text) in `tests/token_benchmark.py`, and verify `python3 tests/token_benchmark.py --markdown` exits 0

## 2. Unit Tests & Repository Verification

- [x] 2.1 Implement comprehensive `unittest` coverage in `tests/test_token_benchmark.py` covering estimator accuracy/determinism, byte-for-byte identical repeated JSON runs, all four surfaces, `--write-baseline`, `--check` pass/warn/fail thresholds, Effectiveness-First anchor failure detection on stripped skills, and `--transcript` JSONL/Markdown/missing-file cases, and verify `python3 -m unittest discover -s tests -v` passes
- [x] 2.2 Run repository-wide quality checks (`python3 -m unittest discover -s tests -v`, `python3 skills/apply-wave/scripts/test_decisions.py`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, `openspec validate epic-1-token-efficiency-wave-1-phase-1-benchmark-harness --strict`, and `python3 skills/apply-wave/scripts/decisions.py validate --change epic-1-token-efficiency-wave-1-phase-1-benchmark-harness --strict`) and confirm all pass cleanly
