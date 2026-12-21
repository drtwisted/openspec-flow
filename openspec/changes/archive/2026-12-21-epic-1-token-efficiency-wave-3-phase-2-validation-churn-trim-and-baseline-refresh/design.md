# Design

## Context

See `proposal.md` for motivation and parent wave `openspec/changes/epic-1-token-efficiency-wave-3-cli-and-validation-trim/design.md` (`D-001`, `D-005`) for settled Wave 3 architectural contracts.

Current state after Wave 2 (`b41dfe8`) and Wave 3 Phase 1 (`78cbbb4`):
- Wave 2 baseline (`docs/benchmarks/token-baseline.json`): Surface 1 = `14,971 est_tokens`, Surface 2 = `9,241 est_tokens` (`40` static lifecycle refs: `decisions.py validate`=15, `openspec validate`=15, `openspec status`=4, `openspec list`=6), Surface 3 = `1,443 est_tokens`, Surface 4 = `3,857 est_tokens` (`5/5` gates with no-reprint rules, `14/14` Effectiveness-First invariants).
- Wave 3 Phase 1 reduced live Surface 2 synthetic CLI output to `4,705 est_tokens` (`-49.09%`) and added `add --validate` and `summary --validate`.
- Live OpenSpec CLI check confirmed `openspec status --change <x>`, `openspec list`, and `openspec validate --specs --strict --report findings` all work cleanly and exit `0`.

## Goals / Non-Goals

**Goals:**
- Prune provably redundant unchanged-state validation calls and verbose `openspec status/list --json` loops in `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` while keeping 100% of mandatory safety boundaries intact.
- Keep all 14 Effectiveness-First invariants green, all 5 interactive gates covered (`gates_without_no_reprint_rule == 0`), and all 4 static lifecycle command buckets (`decisions_validate`, `openspec_validate`, `openspec_status`, `openspec_list`) `> 0`.
- Verify `python3 tests/token_benchmark.py --check` passes against the Wave 2 baseline first, then deliberately refresh `docs/benchmarks/token-baseline.json` via `--write-baseline` and append `## 8. Wave 3 Results (Compact CLI & Validation Churn Trim)` to `docs/benchmarks/token-audit.md` (preserving Sections 1–7 intact).

**Non-Goals:**
- Modifying `skills/apply-wave/scripts/decisions.py` (completed in Phase 1).
- Altering Step 1/Step 2 subagent payload schemas (Wave 4 scope).
- Weakening Step 2 independent `decisions.py validate --change <phase> --strict`, Step 3 `decisions.py validate --all --strict`, `openspec validate --specs --strict`, or `openspec validate --archived`.

## Decisions

1. **Targeted Call-Site Pruning in `skills/apply-wave/SKILL.md`**
   - *Choice:*
     - `Decision Tracking Policy`: note `--validate` on canonical `$DECISIONS_CLI add` syntax (optional inline strict scope validation).
     - Step 0: use plain `openspec status --change <phase>` (dropping `--json`); replace post-authoring `$DECISIONS_CLI validate --change <phase> --strict` with `$DECISIONS_CLI add ... --validate` when recording Step 0 decisions (keeping `$DECISIONS_CLI validate --change <phase> --strict` when `isPlanningComplete` is `true` and existing decisions haven't been validated, or when prior session decisions were promoted without `add --validate`).
     - Step 1: make `openspec validate <phase> --strict` conditional on edits to `proposal.md`/`specs/`/`design.md`, and rely on `$DECISIONS_CLI add ... --validate` + immediate independent Step 2 strict validation instead of a duplicate end-of-Step-1 `$DECISIONS_CLI validate`.
     - Step 2: keep independent `$DECISIONS_CLI validate --change <phase> --strict` untouched (hard gate).
     - Step 3: switch `openspec list --json` to plain `openspec list`, switch `openspec validate --specs --strict` to `openspec validate --specs --strict --report findings`, and retain `openspec validate --archived` and `$DECISIONS_CLI validate --all --strict`.
     - Step 4: replace separate `$DECISIONS_CLI add` + `$DECISIONS_CLI validate --change <phase> --strict` in both auto-commit and post-approval branches with single-call `$DECISIONS_CLI add ... --validate`.
   - *Rationale:* Eliminates 4–6 redundant CLI calls per phase while keeping every safety boundary and all 14 benchmark anchors intact.

2. **Targeted Call-Site Pruning in `skills/plan-waves/SKILL.md`**
   - *Choice:*
     - `Decision Tracking Policy`: note optional `--validate` on canonical `$DECISIONS_CLI add`.
     - Tier 1 & Tier 2: switch `openspec list --json` and `openspec status --change <wave> --json` (including Tier 1/2 `tasks.md` scaffolding bullet templates) to plain `openspec list` and `openspec status --change <wave>`.
     - Tier 2 step 5 (epic archive): remove redundant `$DECISIONS_CLI validate --change <epic> --strict` right before `$DECISIONS_CLI sync --change <epic>` (since `sync` runs strict validation internally), keeping `openspec validate <epic> --strict`.
     - `Validation, Commit Plan & Handoff (Both Tiers)`:
       - Replace the 6-command validation block with: `openspec validate <completed-epic-or-wave> --strict`, `openspec list` (confirms all child handoffs visible; drop post-planning `openspec status --json` and per-child `openspec status --json` loops), and `$DECISIONS_CLI validate --all --strict` (dropping duplicate `$DECISIONS_CLI validate --change <completed> --strict` right before `--all --strict`).
       - Make `openspec validate --specs --strict --report findings` and `openspec validate --archived` conditional on epic archive/spec sync; skip unchanged-state `openspec validate <epic>` when only `<epic>/tasks.md` checkboxes changed.
       - Post-approval Commit Plan: replace `$DECISIONS_CLI add` + separate `$DECISIONS_CLI validate` with `$DECISIONS_CLI add ... --validate`.
   - *Rationale:* Eliminates 5–8 redundant CLI calls and ~3–5.5K stdout tokens per planning tier with zero weakening of strict validation.

3. **Ordered Wave 3 Baseline Refresh & Audit Append**
   - *Choice:* Verify `python3 tests/token_benchmark.py --check` passes against the Wave 2 baseline first, capture exact Wave 2 -> Wave 3 deltas across all 4 surfaces and static lifecycle refs, run `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json`, and append `## 8. Wave 3 Results (Compact CLI & Validation Churn Trim)` to `docs/benchmarks/token-audit.md` while keeping Sections 1–7 untouched.
   - *Rationale:* Preserves Wave 1 and Wave 2 historical records while updating the baseline cleanly for Wave 4.

## Risks / Trade-offs

- **Trimming lifecycle command references accidentally dropping one of the 4 buckets to `0` or breaking a benchmark anchor** -> Mitigated by preserving `decisions.py validate` (Step 2, Step 3 `--all`, `plan-waves` `--all`), `openspec validate`, `openspec status` (`apply-wave` Step 0, `plan-waves` Tier 2), and `openspec list` (`apply-wave` Step 3, `plan-waves` Tier 1 + Validation), verified via `tests/token_benchmark.py --check` and `tests/test_token_benchmark.py`.
- **Adding `--validate` / `--report findings` text slightly changing Surface 1/3/4 tokens** -> Net edits remove verbose duplicate command lines, keeping Surface 1, 3, and 4 at or below Wave 2 baseline.
