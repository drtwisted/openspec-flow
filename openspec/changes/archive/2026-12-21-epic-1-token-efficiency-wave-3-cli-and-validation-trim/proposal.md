# Proposal

## Why

A single `apply-wave` phase currently triggers up to five `decisions.py validate --strict` runs (Steps 0, 1, 2, 3 `--all`, and 4), repeated `openspec validate` / `openspec status` / `openspec list --json` calls across orchestrator and subagents, and verbose 3-line-per-decision Markdown summaries from `decisions.py summary` that scale poorly on phases with many decisions. Wave 3 prunes provably redundant unchanged-state CLI/validation passes and adds compact, high-signal output modes to `decisions.py` while keeping strict validation, post-mutation invariants, and zero-dependency stdlib Python 3 intact—never trading away verification safety or execution efficiency for raw token cuts.

## What Changes

Investigate and decompose Wave 3 (`epic-1-token-efficiency-wave-3-cli-and-validation-trim`) to deliver:

- **Validation & CLI churn rationalization:** Separate genuine safety-invariant validations (post-mutation checks, independent Step 2 verification, post-archive checks) from redundant re-validations when zero decision or spec files changed since the last strict pass, updating `apply-wave` and `plan-waves` rules accordingly.
- **Compact & budgeted `decisions.py` output modes:** Enhance `skills/apply-wave/scripts/decisions.py` (`summary`, `list`, and related subcommands) with compact formatting and/or budget-aware rendering when a phase accumulates many decisions, while preserving full machine-readable `--json` output and backward compatibility for existing flags and tests.
- **Regression tests & benchmark verification:** Expand `skills/apply-wave/scripts/test_decisions.py` to cover all new compact/budgeted CLI behaviors and verify measurable CLI output savings via Wave 1's benchmark harness.
- **Handoff Output:** Atomic proposal-only Tier 3 phase handoffs named `epic-1-token-efficiency-wave-3-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

<!-- None expected; enhancements extend existing capabilities. -->

### Modified Capabilities

- `openspec-decision-tracking`: Add compact/budgeted summary and listing output options (and any safe validation/output ergonomics) while preserving strict validation semantics and backward-compatible defaults.
- `wave-execution-autonomy`: Refine workflow validation call-sites so redundant unchanged-state checks are avoided while preserving mandatory post-mutation and Step 2 strict validation invariants.

## Impact

- **Parent epic:** `openspec/changes/epic-1-token-efficiency/`
- **Depends on:** `epic-1-token-efficiency-wave-1-baseline-and-benchmarks`
- **Consumed by:** `epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`
- **Open Questions to Investigate:**
  1. Across Steps 0, 1, 2, 3, and 4 of `apply-wave` (and Tier 1/2 of `plan-waves`), which `decisions.py validate --strict` and `openspec validate` invocations are mandatory safety boundaries versus provably redundant when no underlying files mutated?
  2. Should `decisions.py summary` introduce an explicit `--compact` flag, a configurable threshold (e.g., auto-compact above N decisions), or a tighter single-line/table Markdown layout by default—and how does that interact with human readability at Step 4?
  3. Can `decisions.py` subcommands (`add`, `promote`, `sync`, `list`, `validate`) return shorter, higher-signal default text without breaking existing callers or `test_decisions.py` expectations?
  4. Should any lightweight batch/combined inspection helper (e.g., validating + summarizing in one command or filtering active-only decisions) be added to reduce tool-call round-trips as well as tokens?
