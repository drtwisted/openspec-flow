# Proposal

## Why

Mandatory human interaction gates in `plan-waves` and `apply-wave` (Explore-First fast-path confirmations, interactive explore open questions, Pre-Step 1 execution plan stops, Commit Plan approvals, escalations, and wave/phase transitions) currently rely on free-text replies like `approve`, `good`, and `go`. Utilizing each agent harness's native interactive question picker turns repetitive confirmations and open-question answers into 1-keypress terminal selections while preserving full portability across Claude Code, OpenCode, Codex, and Antigravity.

## What Changes

- Add a synchronized **Interactive Gate Prompting** policy to both `skills/plan-waves/SKILL.md` and `skills/apply-wave/SKILL.md` specifying:
  - Harness-agnostic preference for native interactive question tools (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) with graceful plain-text fallback when headless or unavailable.
  - Same-turn render-before-ask discipline (render Commit Plans, Fast-Path briefs, Execution Plans, and trade-offs in message text directly above the picker; never stuff prose into option strings).
  - Terminal action options only (concrete multi-outcome workflow actions, never bare Yes/No; `(Recommended)` prefix on option 1; unnumbered; no manual `"Other"` option or `"select all that apply"`; question prompt hints at built-in `Other` for single-turn adjustments).
  - Full preservation of `decisions.py` `attended` decision recording and post-selection Non-Echo guardrails.
- Update Explore-First and interactive explore gates across `plan-waves` (Tier 1/2) and `apply-wave` (Step 0):
  - Fast-path confirmation uses concrete terminal choices (`Confirm fast-path and author plan`, `Run interactive openspec-explore instead`, `Hold without writing files`).
  - Open Questions use dependency-aware batching: ask blocking questions first, batch up to 3–4 independent open questions into a single native picker call, and use multi-select where supported for scope checklists.
  - Direct auto-authoring once all open questions are resolved cleanly via picker (pause again only if answers open new trade-offs).
- Update Commit Plan gates in `plan-waves` (Tier 1/2) and `apply-wave` (Step 4 non-simple):
  - When a concrete next unblocked wave or phase exists, present a 3-option picker with `(Recommended) Approve, commit, and start <next-change>` first, followed by `Approve and commit locally` and `Leave changes uncommitted for now`. Chaining executes the approved commits and immediately enters the next tier/phase with all normal gates intact.
  - When no concrete next wave/phase exists (final commit of a wave/epic), omit the chaining option and keep `(Recommended) Approve and commit locally` first.
- Update remaining interactive stops in `apply-wave` (Pre-Step 1 Execution Plan gate, Step 2 2-fail escalation/descope, and broken CLI hard stops) to use concrete terminal picker options with plain-text fallback.
- Add Effectiveness-First structural anchors in `tests/token_benchmark.py` (and unit tests in `tests/test_token_benchmark.py`) verifying native-picker-first + plain-text fallback across both skills; measure token footprint after edits and refresh `docs/benchmarks/token-baseline.json` only if needed.

## Capabilities

### New Capabilities
<!-- None — this extends the existing wave-execution-autonomy capability. -->

### Modified Capabilities
- `wave-execution-autonomy`: Add native interactive question picker prompting across all human gates in `apply-wave` and `plan-waves`, dependency-aware explore Q&A batching with direct post-resolution auto-authoring, and conditional 1-click next-wave/phase chaining on Commit Plan approval while retaining plain-text fallback, decision tracking, and Non-Echo guardrails.

## Impact

- `skills/plan-waves/SKILL.md` and `skills/apply-wave/SKILL.md` (single-file skill updates; no external `references/*.md` files added).
- `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, and potentially `docs/benchmarks/token-baseline.json` (measured after skill edits).
- Generated multi-harness plugin artifacts refreshed via `scripts/sync_plugin.py` and verified with `scripts/validate_plugin.py --strict` and `scripts/package_codex.py --check`.
- Zero new runtime dependencies; strictly portable across Claude Code, OpenCode, Codex, and Antigravity.
