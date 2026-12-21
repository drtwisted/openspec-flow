# Spec Delta

## ADDED Requirements

### Requirement: Surface 3 Verifier Asymmetry and Wave 4 Structural Invariants
The `tests/token_benchmark.py` harness SHALL model Wave 4's compact plain-key `VERDICT: PASS` and structured `[GAP-k]` `VERDICT: FAIL` verifier payloads, report an additive `pass_to_fail_ratio` (`<= 0.55`) in `surface_3_subagents`, and enforce Effectiveness-First structural anchors verifying path-referenced handoffs, asymmetric PASS/FAIL verifier contracts, and mandatory full-suite re-verification in `skills/apply-wave/SKILL.md`.

#### Scenario: Surface 3 simulated verifier fixtures demonstrate compact PASS vs. structured FAIL asymmetry
- **WHEN** `python3 tests/token_benchmark.py --json` evaluates `surface_3_subagents`
- **THEN** the simulated `VERDICT: PASS` payload contains plain `Key:` lines with no Markdown table (`| --- |`), the simulated `VERDICT: FAIL` payload omits PASS-row tables and includes structured `[GAP-1]` and `[GAP-2]` pipe items, `simulated_pass_payload.est_tokens < simulated_fail_payload.est_tokens`, and `pass_to_fail_ratio <= 0.55`

#### Scenario: Stripping Wave 4 handoff or verifier invariants fails check mode
- **WHEN** `python3 tests/token_benchmark.py --check` runs against a skill file missing the path-referenced context boundary, 5-field return contract, `[GAP-k]` asymmetric verifier contract, or mandatory full-suite (non-delta-only) re-verification rule
- **THEN** `--check` exits non-zero and identifies the missing Wave 4 effectiveness invariant anchor

#### Scenario: Final full-epic baseline and audit summarize Wave 1 through Wave 4 outcomes
- **WHEN** Wave 4 Phase 2 refreshes `docs/benchmarks/token-baseline.json` and updates `docs/benchmarks/token-audit.md`
- **THEN** `python3 tests/token_benchmark.py --check` passes cleanly with zero warnings against the committed baseline, `docs/benchmarks/token-audit.md` documents exact Wave 3 -> Wave 4 and cumulative Wave 1 -> Wave 4 4-surface metrics while preserving historical sections intact, and multi-harness plugin validation and Codex packaging pass without bundling `docs/`
