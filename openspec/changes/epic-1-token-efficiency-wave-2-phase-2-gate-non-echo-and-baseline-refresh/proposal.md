# Proposal

## Why

Wave 1's Surface 4 audit found that 3 of 5 interactive stop/approval gates (`apply-wave` Step 0 Explore-First Gate, `apply-wave` Pre-Step 1 Execution Plan Gate, and `plan-waves` Tier 1/2 Explore-First Gate) lack explicit post-alignment/post-confirmation non-echo guardrails, and Wave 2 exploration uncovered that `tests/token_benchmark.py` L190 (`commit_plan_approval_and_no_reprint`) relied on a fragile match in `plan-waves` Rationalizations. Phase 2 closes all 3 uncovered gates (`2/5 -> 5/5`), hardens the benchmark invariants and unit tests (with negative mutation tests), syncs the `wave-execution-autonomy` spec delta, and deliberately refreshes `docs/benchmarks/token-baseline.json` and `docs/benchmarks/token-audit.md` with verified Wave 2 before/after metrics.

## What Changes

- `skills/apply-wave/SKILL.md`:
  - Add concise post-alignment non-echo guardrail to Step 0 Explore-First Gate (do not reprint explore option tables/trade-offs after alignment; state only brief delta notes if adjusted).
  - Add concise post-confirmation non-echo guardrail to Pre-Step 1 Execution Plan Gate (do not reprint the already-approved Execution Plan before dispatching; state only brief delta notes if adjusted).
- `skills/plan-waves/SKILL.md`:
  - Add item 4 post-alignment non-echo guardrail to the `Explore-First Gate` section (do not reprint already-confirmed fast-path summaries or explore option tables; state only brief delta notes if adjusted).
- `tests/token_benchmark.py`:
  - Broaden `plan-waves` `commit_plan_approval_and_no_reprint` regex (L190) so it reliably matches the authoritative Commit Plan step (`Never run \`git add\` or \`git commit\`...` / `Never run \`git commit\`...`).
  - Enforce 5/5 interactive gate non-echo coverage (`gates_without_no_reprint_rule == 0`) inside `--check` / effectiveness invariants, and add targeted anchors for `apply-wave` Pre-Step 1 overlap/tier-override stop and `plan-waves` Tier 3 split Step 4 sync.
- `tests/test_token_benchmark.py`:
  - Update L189 from `gates_without_no_reprint_rule == 3` to `0` and assert all 5 gates have `has_no_reprint_rule == True`.
  - Add negative mutation tests verifying stripping any of the 3 new non-echo rules or the hardened Commit Plan approval rule fails `--check`.
- `docs/benchmarks/token-baseline.json` & `docs/benchmarks/token-audit.md`:
  - Verify `python3 tests/token_benchmark.py --check` passes against the Wave 1 baseline first, then deliberately refresh `docs/benchmarks/token-baseline.json` via `--write-baseline` and append a Wave 2 before/after delta table to `docs/benchmarks/token-audit.md`.
- Sync `wave-execution-autonomy` spec delta codifying non-echo guardrails across all 5 interactive gates.

## Capabilities

### New Capabilities

<!-- None. -->

### Modified Capabilities

- `wave-execution-autonomy`: Codifies post-alignment/post-confirmation non-echo guardrails across all 5 interactive gates (`apply-wave` Step 0, Pre-Step 1, Step 4; `plan-waves` Tier 1/2 Explore & Commit Plan) and hardened benchmark verification.

## Impact

- **Parent wave:** `openspec/changes/epic-1-token-efficiency-wave-2-skill-prompt-compaction/`
- **Depends on:** `epic-1-token-efficiency-wave-2-phase-1-skill-prompt-compaction`
- **Consumed by:** `epic-1-token-efficiency-wave-3-cli-and-validation-trim` (updated baseline), `epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`
- **Files touched at apply time:** `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, `docs/benchmarks/token-audit.md`
