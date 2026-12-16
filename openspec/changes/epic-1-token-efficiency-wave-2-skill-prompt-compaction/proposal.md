# Proposal

## Why

`skills/apply-wave/SKILL.md` (31.6 KB) and `skills/plan-waves/SKILL.md` (31.2 KB) total ~62.8 KB (~15–16K tokens) and are loaded verbatim into agent context on invocation, with significant intra-file repetition (Overview diagrams, detailed step prose, 15/12-row Rationalizations tables, 7/9 Red Flags) and cross-skill duplication (Tier 3 flow, OpenSpec fallback policy, Decision Tracking policy, Commit Plan templates). Wave 2 eliminates unnecessary prompt duplication and any remaining cross-turn interactive gate echoes while strictly upholding the Effectiveness-First Guardrail—never sacrificing agent comprehension, gate enforcement, or execution efficiency for mere token savings.

## What Changes

Investigate and decompose Wave 2 (`epic-1-token-efficiency-wave-2-skill-prompt-compaction`) to deliver:

- **Intra-file & cross-skill deduplication:** Compact `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` based on Wave 1's section-level baseline so every rule has a clear, authoritative home without redundant restatement across Overview, Steps, Rationalizations, and Red Flags.
- **Progressive disclosure evaluation (`skills/<name>/references/*.md` vs. single-file):** Using Wave 1 numbers, evaluate whether extracting genuinely cold-path reference material (e.g., Commit Plan templates, fallback procedures, or extended rationalization checklists) into on-demand `references/*.md` yields a net efficiency win across Claude Code, OpenCode, Codex, and Antigravity without introducing extra tool-call round-trips that hurt execution efficiency.
- **Remaining interactive gate echo audit:** Inspect Step 0 Explore Gate, Pre-Step 1 Execution Plan, and `plan-waves` Tier 1/2 Explore fast-path and Commit Plan flows for any remaining cross-turn duplication (mirroring the Step 4 post-approval fix), tightening wording where redundant.
- **Multi-harness & regression verification:** Confirm `scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, `scripts/package_codex.py --check`, and Wave 1's benchmark harness confirm measurable improvement with zero weakened hard-stop invariants.
- **Handoff Output:** Atomic proposal-only Tier 3 phase handoffs named `epic-1-token-efficiency-wave-2-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

<!-- None expected unless progressive disclosure introduces a dedicated skill packaging convention. -->

### Modified Capabilities

- `wave-execution-autonomy`: Refine cross-turn gate reporting and skill prompt compactness/synchronization rules while preserving every auto-proceed, hard-stop, verification, and decision-tracking invariant.

## Impact

- **Parent epic:** `openspec/changes/epic-1-token-efficiency/`
- **Depends on:** `epic-1-token-efficiency-wave-1-baseline-and-benchmarks`
- **Consumed by:** `epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`
- **Open Questions to Investigate:**
  1. After removing pure intra-file and cross-skill duplication, how large are `apply-wave/SKILL.md` and `plan-waves/SKILL.md`, and does extracting cold-path sections into `skills/<name>/references/*.md` produce a net win after accounting for extra file-read round-trips?
  2. If `references/*.md` files are introduced, do all 4 target harnesses (Claude Code, OpenCode, Codex, Antigravity) and `scripts/package_codex.py` / `scripts/validate_plugin.py` package and resolve them cleanly without harness-specific hacks?
  3. Which sections of Rationalizations and Red Flags carry genuine anti-drift enforcement value (must keep in hot path) versus pure verbatim repetition of earlier step text?
  4. Which remaining interactive gates (Step 0, Pre-Step 1, `plan-waves` Tier 1/2 fast-path and Commit Plan) still cause cross-turn payload echoing that can be eliminated cleanly?
  5. How will we verify that compacted skill instructions maintain equal or better compliance and comprehension (no efficiency or safety regression)?
