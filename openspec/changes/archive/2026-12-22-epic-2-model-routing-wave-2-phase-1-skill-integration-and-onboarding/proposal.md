# Proposal

## Why

Wave 1 shipped the tested, zero-dependency `skills/apply-wave/scripts/model_policy.py` CLI, but `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, and `README.md` still document the old static 4-row `Model Tier Policy` and rigid Pre-Step 1 tier-override hard stop. Phase 1 integrates the layered YAML policy, first-run onboarding gate, signal-grounded band routing, cost-ceiling confirmation stop, strict Step 2 verifier floor, 1-fail logic-gap retry step-up, and Step 4 denylist protection into the skills and documentation.

## What Changes

- Update `skills/apply-wave/SKILL.md`:
  - Replace the static 4-row `Model Tier Policy` with the compact 6-band signal-grounded routing policy powered by `model_policy.py` (`$POLICY_CLI`), explicit live-enum `invoke_subagent` authorization with automatic abstract-tier fallback (`flash_lite`/`flash`/`pro`/`inherit`), `/swarm` support, and `Orchestrator (*)` leaf exclusion.
  - Add the one-time first-run interactive onboarding gate (triggered when `model_policy.py show --json` reports `configured: false`) with 3 concrete terminal choices (save global, save project, use defaults without saving) plus built-in `Other` tweaks and post-confirmation non-echo.
  - Update Pre-Step 1 to auto-dispatch `mechanical`, `routine`, `complex`, and `complex_high` tracks when valid/disjoint and stop only on overlapping files, ambiguous ordering, `ceiling` (`requires_confirmation: true`) jumps, or explicit review requests.
  - Update Step 2 to resolve via the strict `verifier` floor band, step up immediately to `next_band` after 1 failure on logic/spec/design gaps (2 on mechanical misses), and run `model_policy.py validate --all --strict` only when a policy YAML changed in the phase.
  - Add project-scoped `openspec/model-policy.yaml` to Step 4's Simple Footprint denylist.
- Synchronize `skills/plan-waves/SKILL.md` Tier 3 workflow summary labels and update `README.md` to document `model_policy.py`.
- Verify script tests and multi-harness plugin sync/validation/Codex packaging checks.

## Capabilities

### New Capabilities

<!-- None -->

### Modified Capabilities

- `wave-execution-autonomy`: Adopt policy-driven subagent model routing, first-run onboarding, cost-ceiling confirmation gate, strict verifier floor, 1-fail logic-gap retry step-up, Step 4 project policy denylist, and synchronized `plan-waves` summary.

## Impact

- **Parent Wave:** `openspec/changes/epic-2-model-routing-wave-2-skill-integration-and-onboarding/`
- **Depends on:** None (Wave 1 is archived and `model_policy.py` is landed)
- **Consumed by:** `epic-2-model-routing-wave-2-phase-2-anchors-benchmarks-and-sync`
- **Target files:** `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, `README.md`
