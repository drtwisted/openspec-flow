# Design

## Context

See `proposal.md` for motivation and parent wave `openspec/changes/epic-1-token-efficiency-wave-4-handoff-and-verifier-slim/design.md` (`D-001`–`D-005`) for settled Wave 4 architectural contracts.

Current post-Wave-3 baseline (`docs/benchmarks/token-baseline.json`):
- `surface_1_skills`: `14,906 est_tokens` (`skills/apply-wave/SKILL.md`: `7,484`; `skills/plan-waves/SKILL.md`: `7,422`).
- `surface_3_subagents`: `1,448 est_tokens` (Step 1 `868` + Step 2 `580`; `+2.0%` warn limit = `1,476`, `+5.0%` fail limit = `1,520`).
- `surface_4_gates`: `3,834 est_tokens`, `5/5` gates with non-echo rules (`gates_without_no_reprint_rule == 0`).
- `effectiveness_invariants`: `14/14 PASS`.
- Benchmark coupling: `analyze_surface_4_gates` slices `Pre-Step 1` up to `^\s*2\.\s+\*\*Dispatch\b` so Step 1 item `2.` MUST keep starting with `2. **Dispatch`, and Pre-Step 1's non-echo rule MUST stay inside item `1.`.

## Goals / Non-Goals

**Goals:**
- Update `skills/apply-wave/SKILL.md` Steps 1 and 2 with:
  1. The inline vs. concrete-path context boundary (no copy-pasting on-disk spec/design prose into dispatch prompts).
  2. The concise 5-field Step 1 implementer return schema (`Tasks`, `Files`, `Checks`, `Decisions`, `Blockers`) including `- <title> | <choice> | <why>` parallel micro-decision tuples.
  3. The asymmetric Step 2 verifier reporting contract: compact plain-key `VERDICT: PASS` (explicit task IDs, requirement count, workspace cleanliness, strict decision validation + completeness, freshly executed checks, `Gaps: None`, `VERDICT: PASS`; no Markdown tables or raw stdout) vs. structured `[GAP-k]` `VERDICT: FAIL` (no PASS-row tables; `[GAP-k] <task/req> | <file:line> | <expected vs observed> | <minimal fix hint> | <verify cmd>`).
  4. Lean retry-loop context hygiene (pass only attempt count `attempt N of 2`, current `[GAP-k]` items, affected files, and artifact paths—zero accumulated prior logs) while mandating fresh independent **full-suite** (non-delta-only) Step 2 re-verification.
- Keep `surface_3_subagents.contract_total_est_tokens <= +2.0%` of the post-Wave-3 baseline (`<= 1,476 est_tokens`, `0` warnings) and keep all 14 anchors, 5/5 gate non-echo rules, and all plugin/test suites green.

**Non-Goals:**
- Modifying `skills/plan-waves/SKILL.md`, `skills/apply-wave/scripts/decisions.py`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, or `docs/benchmarks/*` (benchmark hardening and full-epic audit are Phase 2 scope).

## Decisions

1. **Compact Single-Line Schema Encoding Inside Steps 1 & 2**
   - *Choice:* Encode the path-referenced context boundary, 5-field Step 1 return schema, asymmetric `VERDICT: PASS` / `[GAP-k]` `VERDICT: FAIL` verifier formats, and lean retry-loop rules as crisp, information-dense bullets inside `## Step 1` and `## Step 2` of `skills/apply-wave/SKILL.md`, tightening surrounding repetitive phrasing so combined Step 1 + Step 2 stays `<= 1,476 est_tokens` (within `+2.0%` of post-Wave-3 `1,448`) without losing any Pre-Step 1 trigger, model-tier reference, or Step 2 hard-gate rule.
   - *Rationale:* Delivers all 4 Wave 4 contracts while keeping `tests/token_benchmark.py --check` at `PASS` with `0` warnings against the unmodified post-Wave-3 baseline.
   - *Alternatives Considered:* Multi-line fenced example blocks inside `SKILL.md` (rejected: would push `surface_3_subagents` past `+2%` / `+5%` limits).

2. **Preserve Gate Slicing & Existing Benchmark Anchors**
   - *Choice:* Keep Step 1 item `2.` starting with `2. **Dispatch`, retain Pre-Step 1's overlap/tier-override HARD STOP and post-confirmation non-echo rule inside item `1.`, retain `independent ... verifier`, `VERDICT: PASS`, `VERDICT: FAIL`, and `decisions.py validate --change <phase> --strict` in Step 2, and preserve all 4 lifecycle command buckets `> 0`.
   - *Rationale:* Guarantees zero regression in `tests/token_benchmark.py --check` and `tests/test_token_benchmark.py` ahead of Phase 2's fixture/anchor upgrades.

## Risks / Trade-offs

- **Adding four new contract specifications inside Step 1 + Step 2 risking a `+2%` warn on `surface_3_subagents`** -> Mitigated by tightening existing verbose wording in Step 1 and Step 2 and verifying `python3 tests/token_benchmark.py --check` emits `Overall Status: PASS` with zero warnings (`<= 1,476 est_tokens`).
