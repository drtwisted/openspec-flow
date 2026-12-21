# Tasks

## 1. Benchmark Harness Hardening & Unit Tests

- [x] 1.1 Update `tests/token_benchmark.py`: replace `_build_simulated_verifier_payloads()` with Wave 4's compact plain-key `VERDICT: PASS` (~130–145 `est_tokens`, no Markdown table) and structured `[GAP-k]` `VERDICT: FAIL` (~290–335 `est_tokens`, no PASS-row table, `[GAP-1]` and `[GAP-2]` 5-field pipe lines), add additive `pass_to_fail_ratio` (`<= 0.55`) to `surface_3_subagents` (and Markdown output), and add 2 Wave 4 anchors to `_APPLY_WAVE_ANCHORS` (`step_1_2_path_referenced_handoff` and `step_2_asymmetric_verifier_and_full_reverify`, 16 total anchors); verify `python3 tests/token_benchmark.py --check` passes against the post-Wave-3 baseline with `0` warnings and `16/16` PASS
- [x] 1.2 Update `tests/test_token_benchmark.py`: synchronize anchor-count assertion to `16`, add Surface 3 asymmetry assertions (`est_tokens(PASS) < est_tokens(FAIL)`, `pass_to_fail_ratio <= 0.55`, no `| --- |` in simulated PASS, `[GAP-1]`/`[GAP-2]` in simulated FAIL), and add negative mutation tests proving stripping `apply-wave:step_1_2_path_referenced_handoff` or `apply-wave:step_2_asymmetric_verifier_and_full_reverify` fails `--check`; verify `python3 -m unittest discover -s tests -v` passes

## 2. Final Baseline Refresh, Full-Epic Audit & Integrated Verification

- [x] 2.1 After verifying `python3 tests/token_benchmark.py --check` passes against the post-Wave-3 baseline, refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and append `## 9. Wave 4 Results & Final Full-Epic Audit (Wave 1 -> Wave 4)` to `docs/benchmarks/token-audit.md` (preserving Sections 1–8 verbatim) with exact Wave 3 -> Wave 4 and cumulative Wave 1 -> Wave 4 4-surface tables, simulated PASS/FAIL asymmetry deltas, 5/5 interactive gate coverage, static lifecycle ref reductions, and `16/16` Effectiveness-First invariants; verify `python3 tests/token_benchmark.py --check` passes against the refreshed final baseline
- [x] 2.2 Run full integrated verification suite confirming zero edits to `skills/*` and exit 0 on all checks: `python3 tests/token_benchmark.py --check`, `python3 -m unittest discover -s tests -v`, `python3 skills/apply-wave/scripts/test_decisions.py`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, `openspec validate epic-1-token-efficiency-wave-4-phase-2-benchmark-hardening-and-epic-audit --strict`, and `python3 skills/apply-wave/scripts/decisions.py validate --change epic-1-token-efficiency-wave-4-phase-2-benchmark-hardening-and-epic-audit --strict`

## Workflow follow-up

- Run Step 2 independent verification on `epic-1-token-efficiency-wave-4-phase-2-benchmark-hardening-and-epic-audit`.
- After `VERDICT: PASS`, sync `token-footprint-benchmarking`, archive Phase 2, sync Phase 2 decisions, tick task 2.2 in `epic-1-token-efficiency-wave-4-handoff-and-verifier-slim/tasks.md`, validate/sync/archive parent Wave 4 (`epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`), and complete Step 4 Commit Plan gate.
