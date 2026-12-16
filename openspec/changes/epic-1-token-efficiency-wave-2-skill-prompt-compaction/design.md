# Design

## Context

See `proposal.md` for Wave 2 motivation, `docs/benchmarks/token-audit.md` and `docs/benchmarks/token-baseline.json` for Wave 1's 4-surface quantitative baseline, and `openspec/changes/epic-1-token-efficiency/design.md` for the Effectiveness-First Guardrail (`D-005`).

Key Wave 2 baseline findings verified during exploration:
- Surface 1 baseline: `skills/apply-wave/SKILL.md` (`304 L / 31,592 B / 9,917 est_tokens`, `4.93%` intra-file duplication) and `skills/plan-waves/SKILL.md` (`333 L / 31,237 B / 10,420 est_tokens`, `6.89%` intra-file duplication, `4.24%` / `333` cross-skill shared 6-word shingles), totaling **637 L / 62,829 B / 20,337 est_tokens**.
- Surface 4 baseline: 5 interactive stop/approval gates (`4,849 est_tokens`); 2 already have non-echo rules (`apply-wave` Step 4 and `plan-waves` Commit Plan), while 3 lack them (`apply-wave` Step 0, `apply-wave` Pre-Step 1, `plan-waves` Tier 1/2 Explore-First Gate).
- Tooling & harness check: `scripts/sync_plugin.py`, `scripts/package_codex.py`, and `scripts/validate_plugin.py` preserve/package `skills/<name>/references/*.md`, though `validate_plugin.py` checks links/scripts only in `SKILL.md` and none of the 4 harnesses auto-inject `references/*.md`.
- Critical anchor catch: `tests/token_benchmark.py` L190 (`commit_plan_approval_and_no_reprint`) currently matches only `plan-waves/SKILL.md` L319 inside `Rationalizations to Reject` rather than the authoritative Commit Plan step (L299). Also `tests/test_token_benchmark.py` L189 currently asserts `gates_without_no_reprint_rule == 3`.

## Goals / Non-Goals

**Goals:**
- Compact `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` in place (single-file) by ~23–29% (~4,700–5,800 est_tokens) with zero added file-read round-trips and zero weakened safety/clarity invariants.
- Close all 3 remaining interactive gate non-echo guardrails (`2/5 -> 5/5` coverage, `gates_without_no_reprint_rule: 0`).
- Harden `tests/token_benchmark.py` structural anchors (fix L190 approval regex, verify 5/5 gate non-echo coverage, add Pre-Step 1 & sibling Tier 3 sync checks) and update `tests/test_token_benchmark.py` with negative mutation tests.
- Refresh `docs/benchmarks/token-baseline.json` via `--write-baseline` and document Wave 2 before/after deltas in `docs/benchmarks/token-audit.md`.

**Non-Goals:**
- Splitting skill content into `skills/<name>/references/*.md` (explicitly declined in Wave 2 under `D-001` / `D-005`).
- Pruning lifecycle `decisions.py validate` / `openspec validate` call-sites or modifying `skills/apply-wave/scripts/decisions.py` (Wave 3 scope).
- Redesigning Step 1 subagent prompt payload contracts or Step 2 PASS/FAIL verifier response schemas (Wave 4 scope).

## Decisions

1. **Stay Single-File for Both Skills in Wave 2 (`D-001`, `D-002`)**
   - *Choice:* Keep `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` as self-contained single files with zero `references/*.md` extraction.
   - *Rationale:* Single-file deduplication already removes ~4,700–5,800 est_tokens (-23–29%) bringing both files to ~220–245 lines / ~7.2–7.8K est_tokens with zero added `read_file` turns. Extracting Commit Plan templates (~419–436 tok) or Step 0 harms hot-path latency; even splitting mutually exclusive Tier 1 vs. Tier 2 in `plan-waves` forces 1 mandatory file-read turn per run (replaying full session context, violating `D-005`) and introduces cross-harness `<skill-dir>` path-resolution fragility across Claude Code, OpenCode, Codex, and Antigravity.
   - *Alternatives Considered:* Splitting `plan-waves` Tier 1/2 or Commit Plan templates into `skills/<name>/references/*.md` (rejected: round-trip cost and runtime path-discovery risk outweigh ~1.2–1.4K prompt savings).

2. **Authoritative-Home Single-File Compaction Targets (`D-001`, `D-003`)**
   - *Choice:* Compact each skill around one authoritative home per rule:
     - `plan-waves`: compress the 27-line Tier 3 `apply-wave` box (L54–80, ~640 tok) to a crisp ~7-line synchronized summary (~170 tok) preserving autonomous gates and split Step 4 reporting; tighten Tier 1/2 diagram boxes; remove repeated `Naming Contract` and `Explore-First Gate` prose inside Tier 1/2 steps; centralize `$DECISIONS_CLI add` signature; reword L299 so `Never run \`git commit\` (or \`git add\`) until the user explicitly approves` satisfies the approval anchor directly.
     - `apply-wave`: tighten `Overview` diagram (L18–26, 487 tok -> ~150–200 tok) to structural landmarks without duplicating inline gate criteria; centralize `$DECISIONS_CLI add` flag template in `Decision Tracking Policy` and collapse 4 repeated 8-line flag blocks to crisp 1–2 line parameter overrides.
     - Rationalizations & Red Flags triage (`D-003`): trim `apply-wave` Rationalizations `15 -> 7–8` and Red Flags `7 -> 5–6`; trim `plan-waves` Rationalizations `12 -> 6` and Red Flags `9 -> 5–6`, keeping high-signal anti-urgency/anti-shortcut/anti-echo items while cutting verbatim restatements of earlier step prose.
   - *Rationale:* Eliminates intra-file and cross-skill duplication while preserving 100% of trigger conditions, denylists, and anti-drift enforcement.
   - *Alternatives Considered:* Deleting Rationalizations/Red Flags entirely (rejected: removes key anti-urgency and anti-shortcut behavioral guards).

3. **Close Remaining 3 Interactive Gate Non-Echo Guardrails (`D-004`)**
   - *Choice:* Add concise (~30–40 tok) post-alignment / post-confirmation no-reprint rules to:
     1. `apply-wave` Step 0 Explore-First Gate (do not reprint explore option tables or settled trade-offs after alignment).
     2. `apply-wave` Pre-Step 1 Execution Plan Gate (do not reprint already-approved Execution Plan before dispatch).
     3. `plan-waves` Tier 1/2 Explore-First Gate (do not reprint already-confirmed fast-path summary or explore option tables).
     Each preserves a brief delta note when the user requests adjustments.
   - *Rationale:* Brings interactive gate non-echo coverage from 2/5 to 5/5 (`gates_without_no_reprint_rule: 0`), preventing cross-turn echo waste across every interactive pause.
   - *Alternatives Considered:* Leaving Step 0 / Pre-Step 1 / `plan-waves` Explore gates uncovered (rejected: misses documented cross-turn duplication identified in Wave 1).

4. **Hardened Benchmark Invariants, Spec Traceability & Baseline Refresh (`D-005`)**
   - *Choice:*
     - Harden `tests/token_benchmark.py`: broaden `commit_plan_approval_and_no_reprint` regex (L190) so it matches the authoritative Commit Plan rule (`Never run \`git add\` or \`git commit\`...` / `Never run \`git commit\`...`), enforce 5/5 gate non-echo coverage (`gates_without_no_reprint_rule == 0`), and add targeted structural anchors for Pre-Step 1 overlap/tier-override stop and `plan-waves` Tier 3 split Step 4 sync.
     - Update `tests/test_token_benchmark.py` (L189 `== 0`, assert all 5 gates `True`, add negative mutation tests proving stripping any new non-echo or approval rule fails `--check`).
     - Verify `--check` passes against the Wave 1 baseline before deliberately refreshing `docs/benchmarks/token-baseline.json` (`--write-baseline`) and recording Wave 2 before/after metrics in `docs/benchmarks/token-audit.md`.
     - Audit compacted skills in Step 2 against every requirement in `openspec/specs/wave-execution-autonomy/spec.md` and `openspec/specs/wave-naming-convention/spec.md`.
   - *Rationale:* Guarantees measurable token reduction paired with stronger automated safety checks and full multi-harness verification (`sync_plugin.py`, `validate_plugin.py --strict`, `package_codex.py --check`, `unittest`).
   - *Alternatives Considered:* Refreshing baseline JSON without adding negative mutation tests for the new non-echo guardrails (weaker regression protection).

5. **Atomic Phase Decomposition (`D-006`)**
   - *Choice:* Derive `<wave-prefix>` verbatim as `epic-1-token-efficiency-wave-2` and split Wave 2 into two cohesive Tier 3 phases:
     1. `epic-1-token-efficiency-wave-2-phase-1-skill-prompt-compaction`: Single-file deduplication of both `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` (keeping Sibling Skill Synchronization atomic, fixing `plan-waves` L299 wording for the approval anchor, and keeping all Wave 1 `tests/test_token_benchmark.py` assertions including L189 `== 3` green).
     2. `epic-1-token-efficiency-wave-2-phase-2-gate-non-echo-and-baseline-refresh` *(Depends on Phase 1)*: Add post-alignment/post-confirmation no-reprint guardrails to the 3 uncovered gates (`2/5 -> 5/5`), harden `tests/token_benchmark.py` invariants & update `tests/test_token_benchmark.py` (including mutation tests), sync `wave-execution-autonomy` spec delta, refresh `docs/benchmarks/token-baseline.json`, and append Wave 2 before/after results to `docs/benchmarks/token-audit.md`.
   - *Rationale:* Separates pure single-file prompt compaction (verifiable directly against the unmodified Wave 1 harness and tests) from gate non-echo additions + test/harness hardening + deliberate baseline refresh.
   - *Alternatives Considered:* Splitting Phase 1 into separate `apply-wave` and `plan-waves` phases (risks temporary sibling synchronization drift between phases).

## Risks / Trade-offs

- **Over-trimming Rationalizations or Overview diagrams reducing first-pass compliance** -> Mitigated by keeping all high-signal anti-urgency/anti-shortcut rows, auditing every requirement in `wave-execution-autonomy` and `wave-naming-convention` during Step 2, and enforcing hardened structural anchors in `token_benchmark.py`.
- **Accidental surface drift into Wave 3 (`decisions.py` validation counts) or Wave 4 (Step 1/2 contracts)** -> Mitigated by keeping Surface 2 lifecycle validation call-sites and Step 1/2 verification contract semantics intact during Wave 2 and checking per-surface deltas via `token_benchmark.py --check`.
