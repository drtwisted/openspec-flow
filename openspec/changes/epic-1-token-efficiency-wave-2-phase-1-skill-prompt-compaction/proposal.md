# Proposal

## Why

Wave 1's baseline established that `skills/apply-wave/SKILL.md` (`9,917 est_tokens`) and `skills/plan-waves/SKILL.md` (`10,420 est_tokens`) total `20,337 est_tokens` with substantial intra-file and cross-skill duplication (duplicated Tier 3 workflow diagram, repeated `$DECISIONS_CLI add` flag blocks, verbatim restatements inside Rationalizations/Red Flags, and repeated Naming/Explore prose). Performing single-file compaction across both sibling skills in Phase 1 removes ~23–29% (~4,700–5,800 `est_tokens`) with zero added file-read round-trips while keeping Sibling Skill Synchronization atomic and verifying directly against the unmodified Wave 1 benchmark harness and unit tests.

## What Changes

Compact both skills in place (single-file, no `references/*.md` split per Wave 2 `D-001`) while preserving every safety gate, CLI flag, denylist trigger, and spec invariant:

- `skills/apply-wave/SKILL.md`:
  - Tighten `Overview` flowchart to crisp structural landmarks without duplicating inline gate rules.
  - Centralize the canonical `$DECISIONS_CLI add` signature in `Decision Tracking Policy` and collapse repeated 8-line flag blocks in Steps 0, 1, and 4 into concise parameter invocations.
  - Triage `Rationalizations to Reject` (15 -> 7–8 high-signal anti-urgency/anti-shortcut/anti-echo rows) and `Red Flags — STOP Immediately` (7 -> 5–6 concise 1-line STOP bullets).
  - Keep Step 1/2 subagent contracts (Wave 4), validation call-sites (Wave 3), and Step 0 / Pre-Step 1 non-echo additions (Phase 2) cleanly scoped.
- `skills/plan-waves/SKILL.md`:
  - Compress the 27-line Tier 3 `apply-wave` box inside `Workflow Loop` into a crisp ~7-line synchronized summary preserving autonomous gates and split Step 4 post-commit reporting; tighten Tier 1 and Tier 2 workflow boxes.
  - Remove duplicated `Naming Contract` and `Explore-First Gate` prose inside Tier 1 and Tier 2 steps, referencing their authoritative sections cleanly, and centralize `$DECISIONS_CLI add` syntax.
  - Reword Commit Plan L299 (`Never run \`git commit\` (or \`git add\`) until the user explicitly approves...`) so `commit_plan_approval_and_no_reprint` anchors directly to the authoritative Commit Plan step rather than Rationalizations L319.
  - Triage `Rationalizations to Reject` (12 -> 6 high-signal anti-drift rows) and `Red Flags — STOP Immediately` (9 -> 5–6 tight 1-line STOP bullets).
- Verify all Wave 1 benchmark checks (`python3 tests/token_benchmark.py --check`), `tests/test_token_benchmark.py`, `skills/apply-wave/scripts/test_decisions.py`, `scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, and `scripts/package_codex.py --check` pass cleanly.

## Capabilities

### New Capabilities

<!-- None. -->

### Modified Capabilities

- `wave-execution-autonomy`: Applies single-file prompt compaction across sibling skills while keeping `plan-waves`'s concise Tier 3 workflow summary synchronized with `apply-wave` and preserving every autonomy, verification, and decision-tracking invariant.

## Impact

- **Parent wave:** `openspec/changes/epic-1-token-efficiency-wave-2-skill-prompt-compaction/`
- **Depends on:** None (Wave 1 is archived)
- **Consumed by:** `epic-1-token-efficiency-wave-2-phase-2-gate-non-echo-and-baseline-refresh`, `epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`
- **Files touched at apply time:** `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md` (plus any regenerated plugin manifest output only if `scripts/sync_plugin.py` changes anything—none expected)
