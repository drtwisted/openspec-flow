# Design

## Context

See `proposal.md` for motivation and parent wave `openspec/changes/epic-1-token-efficiency-wave-4-handoff-and-verifier-slim/design.md` (`D-001`–`D-005`) for settled Wave 4 contracts.

Current state after Wave 4 Phase 1 (`26f30b7`):
- `skills/apply-wave/SKILL.md` Steps 1 and 2 now encode the path-referenced context boundary, 5-field Step 1 return schema, asymmetric plain-key `VERDICT: PASS` vs. `[GAP-k]` `VERDICT: FAIL` verifier contract, and lean retry-loop hygiene with mandatory full-suite (non-delta-only) re-verification.
- Against the Wave 3 baseline (`docs/benchmarks/token-baseline.json`): `surface_1_skills` = `14,875` (`-0.21%`), `surface_2_cli` = `4,705` (`+0.00%`), `surface_3_subagents` = `1,417` (`-2.14%`), `surface_4_gates` = `3,693` (`-3.68%`), `14/14` anchors PASS, `5/5` gate non-echo rules.
- `_build_simulated_verifier_payloads()` in `tests/token_benchmark.py` still uses Wave 1's symmetric Markdown-table PASS (`255 est_tokens`) and FAIL (`333 est_tokens`, ratio `0.7658`) fixtures, and `_APPLY_WAVE_ANCHORS` does not yet guard Wave 4's handoff/verifier/full-suite invariants.

## Goals / Non-Goals

**Goals:**
- Update `_build_simulated_verifier_payloads()` in `tests/token_benchmark.py` to Wave 4's compact plain-key `VERDICT: PASS` (~139 `est_tokens`, no Markdown table) and structured `[GAP-k]` `VERDICT: FAIL` (~322 `est_tokens`, no PASS-row table, `[GAP-1]` and `[GAP-2]` pipe items), and emit additive `pass_to_fail_ratio` (`<= 0.55`, ~`0.43`) in `surface_3_subagents` (plus Markdown summary line).
- Add 2 targeted Wave 4 anchors to `_APPLY_WAVE_ANCHORS` (`step_1_2_path_referenced_handoff` and `step_2_asymmetric_verifier_and_full_reverify`), bringing total Effectiveness-First anchors from `14` to `16`.
- Expand `tests/test_token_benchmark.py` with updated anchor count (`16`), Surface 3 PASS-vs-FAIL asymmetry assertions (`est_tokens(PASS) < est_tokens(FAIL)`, `pass_to_fail_ratio <= 0.55`, no `| --- |` in PASS, `[GAP-1]`/`[GAP-2]` in FAIL), and negative mutation tests for both new Wave 4 anchors.
- Verify `python3 tests/token_benchmark.py --check` passes against the post-Wave-3 baseline first, deliberately refresh `docs/benchmarks/token-baseline.json` via `--write-baseline`, and append `## 9. Wave 4 Results & Final Full-Epic Audit (Wave 1 -> Wave 4)` to `docs/benchmarks/token-audit.md` preserving Sections 1–8 verbatim.

**Non-Goals:**
- Modifying `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, or `skills/apply-wave/scripts/decisions.py`.
- Adding third-party dependencies (Python 3 stdlib only).

## Decisions

1. **Wave 4 Simulated Verifier Fixtures & `pass_to_fail_ratio`**
   - *Choice:*
     - `sim_pass`: Plain `Key:` lines (`Tasks: 5/5 PASS (1.1, 1.2, 1.3, 2.1, 2.2)`, `Specs: 4/4 requirements PASS`, `Workspace: git status/diff clean (planned scope only)`, `Decisions: decisions.py validate --change bench-phase --strict -> exit 0 (5/5 valid; INDEX.md fresh)`, `Checks:` 3 concise `<cmd> -> exit 0` bullets, `Gaps: None`, `VERDICT: PASS`) — ~130–145 `est_tokens`, zero `| --- |` Markdown tables.
     - `sim_fail`: Omit PASS-row tables; report `Tasks: 3/5 PASS (1.1, 1.3, 2.2); 2/5 FAIL (1.2, 2.1)`, `Specs: 2/4 requirements PASS; 2/4 FAIL`, `Decisions: decisions.py validate --change bench-phase --strict -> exit 0 (4/4 valid)`, `Checks:` 3 command exit results, `[GAP-1]` and `[GAP-2]` structured 5-field pipe lines (`<task/req> | <file:line> | <expected vs observed> | <minimal fix hint> | <verify cmd>`), and `VERDICT: FAIL` — ~290–335 `est_tokens`.
     - Add `"pass_to_fail_ratio": round(sim_pass_metrics["est_tokens"] / sim_fail_metrics["est_tokens"], 4)` (when `fail > 0` else `0.0`) to `surface_3_subagents`, achieving `<= 0.55` (~`0.43`).
   - *Rationale:* Mirrors Wave 4's actual Step 2 contract faithfully and makes PASS/FAIL asymmetry directly measurable and testable.

2. **Two New Wave 4 Structural Anchors (14 -> 16 Total)**
   - *Choice:* Add to `_APPLY_WAVE_ANCHORS`:
     - `step_1_2_path_referenced_handoff`: checks concrete-path / never-paste context boundary (`never paste[^\n]*prose` / `concrete path`) and 5-field Step 1 return schema (`5-field return` + `Blockers`).
     - `step_2_asymmetric_verifier_and_full_reverify`: checks compact plain-key PASS (`no Markdown[^\n]*tables` or `Plain \`Key:\``), structured `[GAP-k]` FAIL (`\[GAP-k\]`), and mandatory full-suite non-delta-only re-verification (`full-suite[^\n]*non-delta-only`).
   - *Rationale:* Prevents future skill edits from regressing Wave 4's handoff, verifier asymmetry, or full-suite verification guardrails.

3. **Final Epic Baseline & Full Wave 1 -> Wave 4 Audit Section**
   - *Choice:* Confirm `--check` passes against the post-Wave-3 baseline first, regenerate `docs/benchmarks/token-baseline.json` via `--write-baseline`, and append `## 9. Wave 4 Results & Final Full-Epic Audit (Wave 1 -> Wave 4)` to `docs/benchmarks/token-audit.md` (preserving Sections 1–8 verbatim) with exact Wave 3 -> Wave 4 and cumulative Wave 1 -> Wave 4 4-surface tables, simulated PASS/FAIL asymmetry deltas, 5/5 interactive gate coverage, static lifecycle ref reductions (`45 -> 33`), and `16/16` Effectiveness-First invariants.
   - *Rationale:* Closes out `epic-1-token-efficiency` with full quantitative traceability across all 4 waves.

## Risks / Trade-offs

- **Updating `pass_to_fail_ratio` or anchor counts breaking existing tests** -> Mitigated by keeping `pass_to_fail_ratio` strictly additive in JSON, updating the exact anchor-count assertion (`16`) in `tests/test_token_benchmark.py`, and verifying all 17+ benchmark tests and 13 decision tests pass.
