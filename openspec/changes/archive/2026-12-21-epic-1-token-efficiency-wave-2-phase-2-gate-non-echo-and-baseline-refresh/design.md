# Design

## Context

See `proposal.md` for motivation and parent wave `openspec/changes/epic-1-token-efficiency-wave-2-skill-prompt-compaction/design.md` (`D-004`, `D-005`, `D-006`) for settled contracts.

Following Phase 1 (`c3f70cf`), current metrics against the Wave 1 baseline (`docs/benchmarks/token-baseline.json`) are:
- Surface 1: `20,337 -> 14,743 est_tokens` (`-27.51%`, `0` `references/*.md` files).
- Surface 4: `4,849 -> 3,629 est_tokens` (`-25.16%`), with `2/5` gates covered and `3/5` lacking post-alignment/post-confirmation no-reprint rules (`apply-wave:step_0_explore_first_gate`, `apply-wave:pre_step_1_execution_plan_gate`, `plan-waves:tier_1_2_explore_first_gate`).
- `tests/token_benchmark.py`: 12 anchors (6 `apply-wave`, 6 `plan-waves`); `evaluate_check` checks surface thresholds and `effectiveness_invariants["missing_anchors"]` but does not yet fail when `gates_without_no_reprint_rule > 0`.

## Goals / Non-Goals

**Goals:**
- Close all 3 uncovered interactive gates with concise (~30–40 est_tokens each) post-alignment/post-confirmation non-echo rules (`2/5 -> 5/5`, `gates_without_no_reprint_rule: 0`), each preserving brief delta notes for user-requested adjustments.
- Harden `tests/token_benchmark.py`:
  1. Broaden `plan-waves` `commit_plan_approval_and_no_reprint` approval regex so it reliably matches both `Never run \`git commit\`` and `Never run \`git add\` or \`git commit\`` phrasings.
  2. Enforce `gates_without_no_reprint_rule == 0` inside `--check` (`evaluate_check`) so stripping any of the 5 gates' non-echo rules fails `--check`.
  3. Add 2 targeted structural anchors: `apply-wave:pre_step_1_overlap_and_tier_stop` and `plan-waves:tier_3_split_step_4_sync` (total `14` anchors).
- Update `tests/test_token_benchmark.py` for 14 anchors, `gates_without_no_reprint_rule == 0` (5/5 `True`), and negative mutation tests covering all 3 new non-echo rules, the hardened Commit Plan approval rule, and both new anchors.
- Verify `--check` passes against the Wave 1 baseline first, then deliberately refresh `docs/benchmarks/token-baseline.json` via `--write-baseline` and append Wave 2 before/after metrics to `docs/benchmarks/token-audit.md`.

**Non-Goals:**
- Splitting skills into `references/*.md` (declined in Wave 2 `D-001`).
- Modifying `skills/apply-wave/scripts/decisions.py` or trimming lifecycle validation call-sites (Wave 3 scope).
- Changing Step 1/Step 2 subagent payload contracts (Wave 4 scope).

## Decisions

1. **Concise Post-Alignment / Post-Confirmation Non-Echo Rules on All 3 Uncovered Gates**
   - *Choice:*
     - `skills/apply-wave/SKILL.md` Step 0 (`Explore-First Gate`): add explicit instruction that once the user aligns during interactive `openspec-explore`, record the attended decision(s) and proceed directly to authoring without reprinting already-presented explore option tables or settled trade-offs (emit only a brief delta note if adjusted).
     - `skills/apply-wave/SKILL.md` Step 1 (`Pre-Step 1 Hybrid Execution Plan`): add explicit instruction that once the user confirms the Execution Plan, record the attended dispatch decision and dispatch directly without reprinting the already-approved Execution Plan (emit only a brief delta note if adjusted).
     - `skills/plan-waves/SKILL.md` `Explore-First Gate`: add item `4.` stating that once the user aligns in `openspec-explore` or confirms the fast-path summary, record the attended decision and proceed directly without reprinting already-confirmed fast-path summaries or explore option tables (emit only a brief delta note if adjusted).
   - *Rationale:* Matches `_NO_REPRINT_RE` cleanly inside each `_slice_between` gate window, achieves 5/5 coverage at negligible token cost, and mirrors Step 4's proven delta-note contract.
   - *Alternatives Considered:* Adding a single global non-echo sentence outside gate sections (rejected: would not sit inside per-gate `_slice_between` scopes or trigger at the specific interactive pauses).

2. **Hardened Benchmark Invariants & Mutation Test Coverage**
   - *Choice:*
     - Update `plan-waves` `commit_plan_approval_and_no_reprint` regex to `r"Never\s+run\s+(?:`?git\s+add`?\s+or\s+)?`?git\s+commit`?[^\n]*approv|before[^\n]*approv[^\n]*git\s+commit"`.
     - Add `_APPLY_WAVE_ANCHORS` entry `pre_step_1_overlap_and_tier_stop` (matching overlapping files / ambiguous ordering, tier overrides, and Pre-Step 1 confirmation stop) and `_PLAN_WAVES_ANCHORS` entry `tier_3_split_step_4_sync` (matching Tier 3 auto-commit vs. approve + no reprint in `Workflow Loop`).
     - In `evaluate_check`, check every gate in `report["surface_4_gates"]["gates"]`; if `not gate["found"]` or `not gate["has_no_reprint_rule"]`, append a failure (`surface_4_gates: <gate_name> missing no-reprint rule`) so `--check` fails whenever `gates_without_no_reprint_rule > 0`.
     - Update `tests/test_token_benchmark.py` (`PASS: All 14 mandatory structural anchors verified.`, `gates_without_no_reprint_rule == 0`, 5/5 gate assertions, and negative mutation tests removing each of the 3 new non-echo rules individually, stripping the Commit Plan approval rule, and stripping each new anchor).
   - *Rationale:* Prevents regressions in non-echo coverage and structural anchors across Waves 3 and 4.
   - *Alternatives Considered:* Leaving `gates_without_no_reprint_rule` informational-only (rejected: parent wave spec requires stripping any gate's non-echo rule to fail `--check`).

3. **Ordered Baseline Verification & Refresh**
   - *Choice:* Run `python3 tests/token_benchmark.py --check` against the unmodified Wave 1 `docs/benchmarks/token-baseline.json` first and record the exact Wave 1 -> Wave 2 deltas; then run `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and append a dedicated `## 7. Wave 2 Results (Single-File Compaction & 5/5 Gate Non-Echo)` section to `docs/benchmarks/token-audit.md` (preserving Sections 1–6 Wave 1 baseline records intact).
   - *Rationale:* Preserves historical Wave 1 baseline tables while giving Wave 3 an accurate, strict Wave 2 baseline snapshot.
   - *Alternatives Considered:* Overwriting Sections 1–6 in `token-audit.md` (rejected: loses Wave 1 historical audit trail).

## Risks / Trade-offs

- **Adding 3 non-echo sentences slightly increases Surface 1 and Surface 4 tokens compared to Phase 1** -> Net increase is only ~100–130 `est_tokens` against a `-5,594` Phase 1 reduction (~`-27%` net Wave 2 reduction vs. Wave 1 baseline), well within Wave 1 `--check` thresholds.
- **Stricter `evaluate_check` failing on `gates_without_no_reprint_rule > 0` could break temp-repo unit tests if any test fixture lacks non-echo rules** -> Mitigated by running the entire `tests/test_token_benchmark.py` suite; existing temp-repo fixtures copy live `skills/` which now have 5/5 coverage.
