# Design

## Context

See `proposal.md` for Wave 3 motivation, `docs/benchmarks/token-audit.md` and `docs/benchmarks/token-baseline.json` for Wave 1's Surface 2 baseline (`9,241 est_tokens / 28,528 B` across synthetic `N = 5, 20, 50` `decisions.py` outputs + `45` static lifecycle validation/status/list references), and `openspec/changes/epic-1-token-efficiency/design.md` for the Effectiveness-First Guardrail (`D-005`).

Key Wave 3 investigation findings:
- Live measurements confirm `openspec status --change <x> --json` emits `1,185 tok` vs. plain `openspec status --change <x>` at `146–150 tok` (**-87.7%**), and `openspec list --json` emits `579 tok` vs. plain `openspec list` at `177 tok` (**-69.4%**). Per-child `openspec status --json` loops in `plan-waves` burn `~3,450–4,600 est_tokens` per tier unnecessarily.
- `decisions.py`'s `validate_scope_directory(scope, strict=True)` executes in `1.89 ms` in-process on `N=50` decisions, while `sync` (`decisions.py:L1318,L1328`) and `promote` (`decisions.py:L1116,L1166`) already run strict validation internally.
- `tests/test_token_benchmark.py:L148-151` asserts strict byte monotonicity (`bytes(N=5) < bytes(N=20) < bytes(N=50)`) on default `decisions.py summary --markdown` and `list`, and `tests/test_token_benchmark.py:L154-159` asserts all 4 lifecycle command buckets remain `> 0`.
- `skills/apply-wave/scripts/test_decisions.py` asserts on `--json` for every command except `test_summary_markdown_json_and_empty_state` (`N=0` and `N=1` Markdown).

## Goals / Non-Goals

**Goals:**
- Reduce Surface 2 synthetic `decisions.py` output by ~49% (`9,241 -> ~4,709 est_tokens`) while preserving full human readability at Step 4 (`N <= 10`), strict monotonicity across `N = 5, 20, 50`, and 100% backward-compatible `--json`.
- Shorten non-JSON mutation output (`promote` -72.9%, `sync` -44.2%, `add`/`update`/`delete` ~14%) using repo-relative paths while leaving `validate` diagnostics and `--json` paths intact.
- Add composable opt-in helpers (`add --validate`, `summary --validate`, `--active-only`, `--compact`, `--full`, `--limit <K>`).
- Prune 4–6 redundant CLI calls per `apply-wave` phase and 5–8 redundant CLI calls per `plan-waves` tier while keeping 100% of safety invariants intact.

**Non-Goals:**
- Adding third-party dependencies (strictly Python 3 stdlib only).
- Weakening Step 2 independent `decisions.py validate --change <phase> --strict`, Step 3 `decisions.py validate --all --strict`, `openspec validate --specs --strict`, or `openspec validate --archived`.
- Adding batch JSON-stdin multi-decision `add` (YAGNI and risks deferring gate recording).
- Redesigning Step 1/Step 2 subagent prompt or verifier payload schemas (Wave 4 scope).

## Decisions

1. **Prune Provably Redundant Validations & Verbose JSON Dumps (`D-001`)**
   - *Choice:* Keep every mandatory safety boundary (Step 2 independent strict `decisions.py validate`, Step 3 & Tier `decisions.py validate --all --strict`, post-mutation `openspec validate <change> --strict`, post-sync `openspec validate --specs --strict --report findings`, and `openspec validate --archived`). Trim provably redundant calls:
     - Replace post-`add` `decisions.py validate` calls (`apply-wave` Step 0/Step 4, `plan-waves` post-approval) with `decisions.py add ... --validate`.
     - Replace `openspec status --change <x> --json` and `openspec list --json` with plain `openspec status --change <x>` and `openspec list`, dropping per-child `openspec status --json` loops in `plan-waves`.
     - In `apply-wave` Step 1: run `openspec validate` only if `proposal.md`/`specs/`/`design.md` changed, and rely on `add --validate` + immediate Step 2 verification instead of an extra Step 1 `decisions.py validate`.
     - In `plan-waves`: remove `decisions.py validate --change <epic>` right before `sync` (which already validates internally), remove `decisions.py validate --change <completed>` right before `--all --strict`, make `openspec validate --specs --strict --report findings` conditional on epic archive, and drop unchanged-state `openspec validate <epic>` when only `<epic>/tasks.md` checkboxes changed.
   - *Rationale:* Eliminates 4–6 calls/phase (`apply-wave`), 5–8 calls/tier (`plan-waves`), and ~3–5.5K stdout tokens/tier with zero weakening of verification rigor.
   - *Alternatives Considered:* Dropping Step 2 or Step 3 `--all --strict` validation (rejected: violates `wave-execution-autonomy` and `D-005`).

2. **Hybrid Auto-Compact (`N > 10`) Summary & Deduplicated List (`D-002`)**
   - *Choice:*
     - `summary --markdown`: For `N <= 10` (default, covering >95% of real Step 4 digests), render a tight 1-line Markdown bullet preserving ID, stage, mode/actor (omitting mode when `--mode` already filters), title, full `choice`, and full `why`. When `N > 10` (unless `--full` is passed), automatically switch to compact 1-line bullets (`- D-001 (stage) Title: Choice`) with a header note (`compact; pass --full for rationale`). Support explicit `--compact`, `--full` (mutually exclusive), and `--limit <K>` (default unlimited, adding truncation footer only when truncated).
     - `list`: On single-scope queries, print `Scope: \`<scope>\` (<N>)` once above compact pipe rows (`ID | stage | mode/actor | title`, tagging `[superseded]`/`[reverted]` only when non-active); multi-scope `--all` retains scope per row. Support `--compact` (`D-001 (stage) Title`) and `--limit <K>`.
   - *Rationale:* Cuts Surface 2 synthetic tokens by ~49% (`9,241 -> ~4,709 est_tokens`), keeps full rationales visible on typical Step 4 digests, preserves strict byte monotonicity (`N=5 < N=20 < N=50`), and preserves 100% backward-compatible `--json`.
   - *Alternatives Considered:* Default `--limit 10` cap (rejected: breaks `bytes(N=20) < bytes(N=50)` monotonicity test and hides decisions silently); opt-in-only `--compact` (rejected: leaves default Surface 2 scaling unoptimized).

3. **Concise Repo-Relative Non-JSON Mutation Output (`D-003`)**
   - *Choice:* Render repo-relative `openspec/...` paths in default non-JSON stdout for `add`, `update`, `delete`, `promote` (1-line summary, -72.9%), and `sync` (1-line summary, -44.2%), while keeping `validate` output unchanged (never truncate failure diagnostics) and `--json` paths 100% backward-compatible.
   - *Rationale:* Cuts path/bullet verbosity cleanly with zero risk to existing `--json` callers or `test_decisions.py` assertions.
   - *Alternatives Considered:* Adding a separate `--quiet` flag (unnecessary CLI surface when concise repo-relative defaults are strictly clearer for humans and agents alike).

4. **Composable In-Process Helpers (`D-004`)**
   - *Choice:* Add `add --validate` (~12 LOC, runs `validate_scope_directory(scope, strict=True)` post-write, appends `[valid]` in text and `"validated": true` in JSON, exits non-zero on violations), `summary --validate` (~15 LOC), and `--active-only` (~6 LOC shorthand for `--status active`, mutually exclusive with `--status`) on `list` and `summary`. Reject batch JSON-stdin multi-decision `add`.
   - *Rationale:* Directly eliminates 3–4 subprocess round-trips per lifecycle with minimal, clean, opt-in code.
   - *Alternatives Considered:* Batch JSON-stdin `add` (rejected: YAGNI and risks batching past mandatory sequential gates).

5. **Atomic Phase Decomposition & Wave 2 Coordination (`D-005`)**
   - *Choice:* Derive `<wave-prefix>` verbatim as `epic-1-token-efficiency-wave-3` and split Wave 3 into two cohesive Tier 3 phases:
     1. `epic-1-token-efficiency-wave-3-phase-1-decisions-cli-compact-modes`: Implement all `skills/apply-wave/scripts/decisions.py` enhancements, expand `skills/apply-wave/scripts/test_decisions.py`, and sync `openspec-decision-tracking` spec delta. Touches zero `SKILL.md` or `docs/benchmarks/` files — 100% conflict-free with Wave 2!
     2. `epic-1-token-efficiency-wave-3-phase-2-validation-churn-trim-and-baseline-refresh` *(Depends on Phase 1; execute after Wave 2 completes or cleanly on top of Wave 2's compacted `SKILL.md`)*: Update `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` to prune redundant unchanged-state validations and `--json` status/list dumps, sync `wave-execution-autonomy` spec delta, verify `tests/token_benchmark.py --check`, deliberately refresh `docs/benchmarks/token-baseline.json`, and append Wave 3 before/after metrics to `docs/benchmarks/token-audit.md`.
   - *Rationale:* Allows Phase 1 CLI work to proceed independently with zero merge conflict against Wave 2 while ensuring Phase 2's `SKILL.md` and `token-baseline.json` edits layer cleanly on top of Wave 2.
   - *Alternatives Considered:* Combining `decisions.py` and `SKILL.md` edits into one phase (forces Wave 3 to wait completely behind Wave 2 and mixes Python CLI testing with skill prose edits).

## Risks / Trade-offs

- **Auto-compacting `summary --markdown` above `N=10` hiding rationale on unusually large phases** -> Mitigated by preserving full choice and title for every item, printing an explicit `compact; pass --full for rationale` hint in the header, and keeping `--full` and `--json` always available.
- **Wave 2 and Wave 3 both touching `SKILL.md` and `docs/benchmarks/token-baseline.json`** -> Mitigated by isolating all `decisions.py` work in Wave 3 Phase 1 and ordering Wave 3 Phase 2 after Wave 2 completes.
