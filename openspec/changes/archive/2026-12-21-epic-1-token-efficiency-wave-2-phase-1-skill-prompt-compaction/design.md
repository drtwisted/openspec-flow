# Design

## Context

See `proposal.md` for motivation and parent wave `openspec/changes/epic-1-token-efficiency-wave-2-skill-prompt-compaction/design.md` (`D-001`–`D-006`) for settled Wave 2 architectural contracts.

Current Wave 1 baseline metrics (verified in `docs/benchmarks/token-baseline.json`):
- `skills/apply-wave/SKILL.md`: 304 lines / 31,592 bytes / 9,917 `est_tokens`, `4.93%` intra-file duplication.
- `skills/plan-waves/SKILL.md`: 333 lines / 31,237 bytes / 10,420 `est_tokens`, `6.89%` intra-file duplication, `4.24%` (`333`) cross-skill shared 6-word shingles.
- Combined Surface 1 baseline: **637 lines / 62,829 bytes / 20,337 `est_tokens`**.

Existing unmodified Wave 1 tests and harness constraints that Phase 1 MUST keep green:
- `tests/token_benchmark.py`: all 12 `_APPLY_WAVE_ANCHORS` + `_PLAN_WAVES_ANCHORS`, all 4 `_LIFECYCLE_COMMAND_PATTERNS` counts > 0, and exact H2/subsection landmarks for `analyze_surface_4_gates` (`^Step\s+0\b` + `Explore-First Gate`..`4. **If \`isPlanningComplete`, `^Step\s+1\b` + `Pre-Step 1`..`2. **Dispatch`, `^Step\s+4\b`, `^Explore-First Gate\b`, `^Validation, Commit Plan\b` + `Propose a Commit Plan`..`4. **Hand off`).
- `tests/test_token_benchmark.py`: L189 still asserts `gates_without_no_reprint_rule == 3` (the 3 uncovered gates receive non-echo rules in Phase 2, not Phase 1), and all 9 regex mutation patterns in `EffectivenessInvariantsTestCase` must still match (`count > 0`).
- `scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, `scripts/package_codex.py --check` must pass with zero drift.

## Goals / Non-Goals

**Goals:**
- Compact `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` in place (single-file) by ~23–29% (~4,700–5,800 `est_tokens`) while keeping Sibling Skill Synchronization atomic.
- Establish one authoritative home per rule in each skill (concise diagrams, centralized `$DECISIONS_CLI add` syntax, triaged Rationalizations/Red Flags, deduplicated Naming/Explore prose).
- Reword `plan-waves` Commit Plan step so `Never run \`git commit\` (or \`git add\`) until the user explicitly approves` satisfies `commit_plan_approval_and_no_reprint` directly.
- Preserve 100% of requirements in `openspec/specs/wave-execution-autonomy/spec.md` and `openspec/specs/wave-naming-convention/spec.md`, all Wave 1 benchmark anchors, and all plugin/unittest checks.

**Non-Goals:**
- Splitting skill content into `skills/<name>/references/*.md` (declined under `D-001` / `D-005`).
- Adding post-alignment/post-confirmation non-echo guardrails to the 3 uncovered interactive gates, modifying `tests/token_benchmark.py` / `tests/test_token_benchmark.py`, or refreshing `docs/benchmarks/token-baseline.json` / `token-audit.md` (Phase 2 scope).
- Trimming `decisions.py validate` / `openspec validate` lifecycle call-sites (Wave 3 scope) or altering Step 1/Step 2 subagent payload schemas (Wave 4 scope).

## Decisions

1. **Authoritative-Home Compaction of `skills/apply-wave/SKILL.md`**
   - *Choice:*
     - Compress `## Overview` ASCII flowchart from 7 verbose lines (~487 tok) to a concise ~6-line structural landmark summary (~150–200 tok) without duplicating inline gate criteria.
     - Define the canonical `$DECISIONS_CLI add` signature once in `## Decision Tracking Policy (Mandatory Across All Steps)`:
       `$DECISIONS_CLI add --change <phase> --title "<title>" --mode <attended|unattended> --actor <human|joint|agent> --stage <explore|planning|dispatch|implementation|verification|commit> --choice "<choice>" --why "<why>"`
       and collapse the 4 repeated 8-line multi-line flag blocks in Step 0, Pre-Step 1, and Step 4 (auto-commit + human approval) into concise 1–2 line parameter overrides referencing that canonical template.
     - Tighten redundant phrasing in `## Model Tier Policy`, `## OpenSpec Sub-Skill & Availability Policy`, and Steps 0–4 while preserving every gate trigger, denylist item, CLI command/flag, Step 1/2 verification contract, Step 3 sync/archive sequence, and Step 4 Commit Plan template + split post-commit reporting.
     - Triage `## Rationalizations to Reject` (`15 -> 7–8` high-signal anti-urgency, anti-shortcut, anti-echo, and hard-stop rows) and `## Red Flags — STOP Immediately` (`7 -> 5–6` tight 1-line STOP bullets).
   - *Rationale:* Removes repeated blocks and verbatim restatements while maintaining every normative guardrail and Wave 1 benchmark landmark.
   - *Alternatives Considered:* Extracting Step 4 Commit Plan template to a reference file (rejected by Wave 2 `D-001` due to extra file-read round-trip).

2. **Authoritative-Home Compaction of `skills/plan-waves/SKILL.md`**
   - *Choice:*
     - Compress the 27-line Tier 3 `apply-wave` box inside `## Workflow Loop` into a crisp ~7-line synchronized summary that preserves Step 0–4 autonomous gates, independent Step 2 verification, `decisions.py` tracking/sync, and distinct Step 4 auto-commit vs. post-approval handoff outputs; tighten Tier 1 and Tier 2 boxes similarly.
     - Remove repeated `Naming Contract` and `Explore-First Gate` prose inside `## Tier 1` and `## Tier 2` steps, pointing cleanly to their authoritative sections while keeping concrete step actions and handoff checklists intact.
     - Centralize the canonical `$DECISIONS_CLI add` flag template in `## Decision Tracking Policy (Shared Utility)` and replace repeated multi-line blocks with concise inline arguments.
     - Reword Commit Plan approval rule in `## Validation, Commit Plan & Handoff (Both Tiers)` to `Never run \`git commit\` (or \`git add\`) until the user explicitly approves—even if urged upfront ("commit the planning docs right away").` so `tests/token_benchmark.py` L190 matches the authoritative Commit Plan step directly.
     - Triage `## Rationalizations to Reject` (`12 -> 6` high-signal anti-drift rows) and `## Red Flags — STOP Immediately` (`9 -> 5–6` concise 1-line STOP bullets).
   - *Rationale:* Eliminates cross-skill duplication and intra-file repetition while fixing the fragile L190 anchor before Phase 2 hardens the regex.
   - *Alternatives Considered:* Splitting Tier 1 and Tier 2 into separate reference files (rejected by Wave 2 `D-001`).

3. **Strict Preservation of Unmodified Wave 1 Harness & Spec Contracts**
   - *Choice:* Keep `gates_without_no_reprint_rule == 3` intact during Phase 1 (no non-echo phrasing inside `apply-wave` Step 0, `apply-wave` Pre-Step 1, or `plan-waves` `Explore-First Gate`), keep all 5 `_slice_between` landmarks intact, keep all 9 mutation test regexes matching, and verify against the unmodified Wave 1 baseline and unit tests.
   - *Rationale:* Cleanly isolates pure prompt compaction impact in Phase 1 from gate guardrail additions and baseline refresh in Phase 2.
   - *Alternatives Considered:* Updating `test_token_benchmark.py` in Phase 1 (rejected: breaks Phase 1/Phase 2 separation in parent wave `D-006`).

## Risks / Trade-offs

- **Accidental removal of a benchmark landmark or mutation regex target** -> Mitigated by running `python3 tests/token_benchmark.py --check` and `python3 -m unittest discover -s tests -v` after every edit.
- **Accidental wording inside an uncovered gate matching `_NO_REPRINT_RE` prematurely** -> Mitigated by verifying `gates_without_no_reprint_rule == 3` in `test_token_benchmark.py` during Phase 1.
- **Over-trimming behavioral guardrails or normative spec rules** -> Mitigated by auditing both compacted files against every requirement in `openspec/specs/wave-execution-autonomy/spec.md` and `openspec/specs/wave-naming-convention/spec.md` during Step 2 independent verification.
