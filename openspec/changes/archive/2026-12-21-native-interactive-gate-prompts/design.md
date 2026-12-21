# Design

## Context

See `proposal.md` for motivation and `specs/wave-execution-autonomy/spec.md` for normative requirements.

Both `skills/plan-waves/SKILL.md` and `skills/apply-wave/SKILL.md` are compacted single-file skills distributed across 4 agent harnesses (`claude-code`, `opencode`, `codex`, `antigravity`) and guarded by `tests/token_benchmark.py --check` (4-surface token regression gate + Effectiveness-First structural anchors) and multi-harness plugin validation (`scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, `scripts/package_codex.py --check`).

Today, mandatory human stops end in free-text replies (`approve`, `good`, `go`). All 4 target harnesses provide a native interactive question picker (`ask_question` in Antigravity, `AskUserQuestion` in Claude Code, `question` in OpenCode, `request_user_input` in Codex), though each has subtle schema conventions — most notably Antigravity's `ask_question`, which explicitly discourages bare yes/no questions, expects `(Recommended)` as a prefix on option 1, auto-injects option numbering and `"Other"`, and supports multi-question batching plus `is_multi_select`.

## Goals / Non-Goals

**Goals:**
- Replace repetitive free-text confirmations across all human gates in `plan-waves` and `apply-wave` with concise, portable native interactive question pickers while retaining plain-text fallback for headless or tool-less runs.
- Align option formatting with Antigravity's `ask_question` schema in a way that renders cleanly across Claude Code, OpenCode, and Codex.
- Eliminate extra round-trips via terminal-only options (relying on built-in `Other` for single-turn adjustments), dependency-aware explore Q&A batching, direct post-resolution auto-authoring, and conditional 1-click next-wave/phase chaining on Commit Plans.
- Add Effectiveness-First structural anchors in `tests/token_benchmark.py` and keep Surface 1 token growth compact (measuring before deciding whether to refresh `docs/benchmarks/token-baseline.json`).

**Non-Goals:**
- Modifying upstream `openspec-explore` outside this repository.
- Hardcoding a single harness tool name or adding external `references/*.md` runtime reads.
- Relaxing or bypassing any existing safety gate (Explore-First, Step 2 independent verification, strict `decisions.py` validation, non-simple Step 4 approval, or Non-Echo rules).
- Changing `decisions.py` CLI behavior or adding third-party dependencies.

## Decisions

### 1. Shared Harness-Agnostic Interactive Gate Prompting Policy (with Antigravity-First Ergonomics)
- **Choice:** Add a compact, synchronized **Interactive Gate Prompting** policy block to both `skills/plan-waves/SKILL.md` and `skills/apply-wave/SKILL.md` naming the generic capability with cross-harness tool examples (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) and specifying plain-text fallback when unavailable or headless. Enforce:
  1. Same-turn render-before-ask (render plans/briefs/trade-offs in assistant message text directly above the picker; never pack prose into option labels).
  2. Concrete multi-outcome terminal workflow actions (never bare `Yes`/`No`, preventing Antigravity's trivial-yes/no refusal).
  3. `(Recommended)` prefix on option 1; unnumbered options; no manual `"Other"` option or `"select all that apply"` wording; hint in the question text that built-in `Other` accepts single-turn adjustments.
  4. Record every selection or `Other` adjustment via `$DECISIONS_CLI add ... --mode attended --actor human` (or `joint`) and preserve Non-Echo post-selection reporting.
- **Rationale:** Listing concrete tool names alongside the generic contract dramatically improves agent compliance across all 4 harnesses while keeping the skills strictly portable and headless-safe. Prefixing `(Recommended)` and forbidding manual `"Other"` / numbering matches Antigravity's schema verbatim and renders cleanly everywhere else.
- **Alternatives considered:**
  - *Generic prose only ("use your question tool"):* Higher chance agents default to plain text, especially under Antigravity's trivial-yes/no nudge.
  - *Harness-specific generated copies via `sync_plugin.py`:* Breaks single-file skill simplicity and complicates multi-harness validation for negligible gain.

### 2. Terminal Actions Only (No Two-Turn `"Adjust..."` Option)
- **Choice:** Every gate picker exposes only terminal workflow outcomes and hints in the question prompt (`use Other to specify adjustments`) so custom edits happen in 1 turn via the harness's built-in `Other` input.
- **Rationale:** Adding an explicit `"Adjust commit plan"` option submits a bare label back to the agent and forces a wasted round-trip (*"What would you like to adjust?"*). Built-in `Other` lets the user type the adjustment immediately.
- **Alternatives considered:**
  - *Explicit `"Adjust..."` option:* Adds an extra turn and duplicates built-in `Other`.

### 3. Gate-by-Gate Option Contracts
- **Choice:** Standardize concrete terminal action sets per gate:
  - **Tier 1/2 Fast-Path Explore (`plan-waves`):** `(Recommended) Confirm fast-path and author plan` / `Run interactive openspec-explore instead` / `Hold without writing files`.
  - **Interactive Explore Q&A (`plan-waves` & `apply-wave` Step 0):** 2–4 concrete architectural/scope options per question with `(Recommended)` prefixed on the grounded default.
  - **Pre-Step 1 Execution Plan (`apply-wave`, on overlap/override):** `(Recommended) Dispatch as planned` / `Run sequentially with single lower-tier implementer` / `Hold before implementation`.
  - **Commit Plan Gate (`plan-waves` Tier 1/2 & `apply-wave` Step 4 non-simple):**
    - With concrete next unblocked wave/phase: `(Recommended) Approve, commit, and start <next-change>` / `Approve and commit locally` / `Leave changes uncommitted for now`.
    - Without concrete next target (final commit of wave/epic): `(Recommended) Approve and commit locally` / `Leave changes uncommitted for now`.
  - **Step 2 Escalation / Descope (`apply-wave`):** `(Recommended) Escalate to higher-tier model and retry` / `Descope failing item and update OpenSpec` / `Stop here for manual takeover`.
  - **Broken CLI Hard Stop (`openspec` / `decisions.py`):** `(Recommended) Retry after I fix the environment` / `Stop workflow here`.
- **Rationale:** Covers every human stop in both skills with unambiguous terminal actions and makes the fastest 1-keystroke path the `(Recommended)` default.

### 4. Conditional Next-Wave/Phase Chaining as Default `(Recommended)` Option
- **Choice:** When a concrete next unblocked wave or phase exists at Commit Plan approval, put `(Recommended) Approve, commit, and start <next-change>` first (naming the concrete next change verbatim). Choosing it executes the approved local commits, emits concise post-approval SHA/status output (no reprint), and immediately transitions into the next tier (`plan-waves` Tier 2) or next phase (`apply-wave` Step 0) with all downstream gates intact.
- **Rationale:** Directly eliminates the repetitive `"go"` / `"continue"` turn between consecutive waves and phases while staying transparent by naming `<next-change>` in the option label and leaving `Approve and commit locally` one key away when the user wants to pause or start a fresh session.
- **Alternatives considered:**
  - *Keep `Approve and commit locally` first:* Safer if Enter is hit reflexively, but requires an extra keystroke on every multi-phase cruise; user explicitly chose chaining-first for fastest wave/phase flow.
  - *Commit-only picker (no chaining option):* Leaves the repetitive post-commit `"go"` turn unsolved.

### 5. Dependency-Aware Explore Q&A Batching + Direct Post-Resolution Authoring
- **Choice:** Ask blocking dependency questions first (1 question); batch up to 3–4 mutually independent open questions into a single native picker call (using `is_multi_select` for scope checklists where supported). Once all open questions are resolved cleanly in the picker inside `plan-waves` or `apply-wave`, record the attended decisions and proceed directly to authoring OpenSpec artifacts without an extra "ready to author" confirmation turn (pausing again only if an answer opens new trade-offs or the user requests more exploration via `Other`).
- **Rationale:** Cuts multi-question wave explores from 3–4 turns down to 1 turn while preventing dead-branch questions and eliminating the redundant `"good, go"` turn before authoring. Because the user explicitly invoked `plan-waves` or `apply-wave`, skill invocation already establishes authoring intent once open questions are settled.
- **Alternatives considered:**
  - *Strict one-question-at-a-time:* Slow for orthogonal wave Open Questions already enumerated in `proposal.md`.
  - *Append a final `"Author now?"` question in the same batch:* Cleanly satisfies standalone `openspec-explore`, but adds unnecessary UI clutter when already inside `plan-waves`/`apply-wave`.

### 6. Benchmark Verification & Deferred Re-Baselining
- **Choice:** Add an Effectiveness-First structural anchor in `tests/token_benchmark.py` (for both `apply-wave` and `plan-waves`) verifying native interactive question tool preference and plain-text fallback, paired with unit tests in `tests/test_token_benchmark.py`. Run `python3 tests/token_benchmark.py --check` after editing the skills to inspect actual Surface 1/4 delta before deciding whether to refresh `docs/benchmarks/token-baseline.json`.
- **Rationale:** Prevents future compactions from silently stripping native-picker guidance or headless fallback while avoiding speculative baseline edits before real measurements exist.

## Risks / Trade-offs

- **[Risk] Long chained sessions accumulate context across multiple waves/phases** → Mitigation: Chaining is strictly opt-in per Commit Plan (`Approve and commit locally` remains option 2 so the user can stop and start a fresh session whenever desired), and all downstream gates and Step 1/2 subagent isolation remain enforced.
- **[Risk] Antigravity or another harness ignores native picker due to "trivial yes/no" heuristics** → Mitigation: Every gate is framed as 2–3 distinct concrete workflow outcomes (never bare `Yes`/`No`) and the shared policy explicitly notes that workflow gates are multi-outcome decisions.
- **[Risk] Surface 1 skill prompt token footprint exceeds the `+5%` benchmark check threshold** → Mitigation: Keep the shared **Interactive Gate Prompting** policy concise (~6–10 lines) and remove redundant free-text footer boilerplate; measure via `tests/token_benchmark.py --check` and refresh `docs/benchmarks/token-baseline.json` only if the net-positive UX addition legitimately crosses the threshold.
- **[Risk] Existing regex anchors in `tests/token_benchmark.py` break when updating Commit Plan / Explore gate text** → Mitigation: Preserve mandatory approval-before-commit, `HARD STOP`, `openspec-explore`, and `_NO_REPRINT_RE` phrasing verbatim while layering native-picker prompting around them, verified immediately via `tests/token_benchmark.py --check` and `unittest`.
