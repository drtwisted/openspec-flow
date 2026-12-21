# Proposal

## Why

After Phase 1 delivers Wave 4's streamlined Step 1/Step 2 handoff and asymmetric verifier contracts in `skills/apply-wave/SKILL.md`, the benchmark harness must reflect the updated compact `PASS` (~139 est_tokens) and structured `[GAP-k]` `FAIL` (~322 est_tokens) payloads, enforce automated regression guards for the new Wave 4 invariants and `PASS`/`FAIL` asymmetry, and record the final deliberate baseline snapshot plus full-epic (Wave 1 -> Wave 4) 4-surface before/after audit report.

## What Changes

- `tests/token_benchmark.py`:
  - Update `_build_simulated_verifier_payloads()` to Wave 4's compact plain-key `VERDICT: PASS` (~139 est_tokens, no Markdown table) and structured `[GAP-k]` `VERDICT: FAIL` (~322 est_tokens) payloads, adding additive `pass_to_fail_ratio` (`<= 0.55`, ~`0.43`) to `surface_3_subagents`.
  - Harden `_APPLY_WAVE_ANCHORS` to verify Wave 4's path-referenced dispatch boundary, asymmetric PASS/FAIL (`[GAP-`) schema, and mandatory full-suite (non-delta-only) re-verification.
- `tests/test_token_benchmark.py`:
  - Add Surface 3 PASS-vs-FAIL asymmetry assertions (`est_tokens(PASS) < est_tokens(FAIL)`, `pass_to_fail_ratio <= 0.55`, no `| --- |` table in PASS, `[GAP-1]`/`[GAP-2]` fields in FAIL).
  - Synchronize the anchor-count assertion and add negative mutation tests proving stripping Wave 4 anchors fails `--check`.
- `docs/benchmarks/token-baseline.json` & `docs/benchmarks/token-audit.md`:
  - Verify `python3 tests/token_benchmark.py --check` passes against the post-Wave-3 baseline first, deliberately refresh `docs/benchmarks/token-baseline.json` via `--write-baseline`, and append Wave 4 + the **final full-epic (Wave 1 -> Wave 4) 4-surface before/after audit summary** to `docs/benchmarks/token-audit.md`.
- Run full end-to-end verification across `token_benchmark.py --check`, `test_token_benchmark.py`, `test_decisions.py`, `sync_plugin.py`, `validate_plugin.py --strict`, and `package_codex.py --check`.

## Capabilities

### New Capabilities

<!-- None. -->

### Modified Capabilities

- `token-footprint-benchmarking`: Upgrades Surface 3 simulated verifier fixtures, adds PASS-vs-FAIL asymmetry and Wave 4 structural invariant verification, and commits the final full-epic baseline and audit summary.

## Impact

- **Parent wave:** `openspec/changes/epic-1-token-efficiency-wave-4-handoff-and-verifier-slim/`
- **Depends on:** `epic-1-token-efficiency-wave-4-phase-1-handoff-and-verifier-contracts`
- **Consumed by:** Ongoing `openspec-flow` CI/regression verification
- **Files touched at apply time:** `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, `docs/benchmarks/token-audit.md`
