# Proposal

## Why

`skills/apply-wave/` is already used in practice as the autonomous apply workflow for both wave phases and standalone OpenSpec changes, yet its directory name, frontmatter triggers, Step 0 parent-wave resolution, and Step 3/4 wave-ticking steps assume a wave-scoped hierarchy. Cleanly renaming `apply-wave` to `apply-flow` and generalizing its steps to handle both standalone changes and wave phases establishes a distinct, universal execution skill that supersedes `openspec-apply-change` across all four harnesses and gives Waves 2 and 3 a stable `skills/apply-flow/scripts/` foundation.

## What Changes

- **BREAKING** cleanly rename `skills/apply-wave/` to `skills/apply-flow/` without keeping a deprecated `apply-wave` alias:
  - Move `SKILL.md`, `agents/openai.yaml`, and bundled stdlib CLIs/tests (`scripts/decisions.py`, `scripts/model_policy.py`, `scripts/test_decisions.py`, `scripts/test_model_policy.py`) into `skills/apply-flow/`.
  - Generalize `skills/apply-flow/SKILL.md` so it handles **both** wave phases (`<wave-prefix>-phase-<P>-<phase-slug>`) and standalone OpenSpec changes, making parent-wave lookup, prerequisite checkbox verification, parent-wave ticking/archiving, and next-phase Commit Plan chaining conditional on wave-phase changes.
  - Update frontmatter `description` triggers so `apply-flow` clearly supersedes `openspec-apply-change` for any OpenSpec change without false-positive triggers on pure exploration.
- Update sibling skills (`skills/plan-waves/SKILL.md`, `skills/configure-models/SKILL.md`), `README.md`, `agent-plugin.json`, and synced multi-harness manifests (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`) to reference `skills/apply-flow/` exclusively.
- Update existing OpenSpec specs (`wave-execution-autonomy`, `wave-naming-convention`, `model-routing-configuration`, `model-policy-cli`, `token-footprint-benchmarking`) and migrate `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, and `docs/benchmarks/token-baseline.json` to `apply-flow`.
- **Handoff Output:** Tier 2 investigation will decompose this wave into atomic proposal-only phase handoffs named `epic-4-flow-restructure-wave-1-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

<!-- None; builds on `flow-lifecycle-architecture` and generalizes existing execution specs. -->

### Modified Capabilities

- `wave-execution-autonomy`: Rename `apply-wave` to `apply-flow` and generalize Step 0, Step 3, and Step 4 to support standalone OpenSpec changes alongside wave phases.
- `wave-naming-convention`: Update Tier 3 skill references and discovery trigger requirements from `apply-wave` to `apply-flow` (matching standalone changes as well as epic-scoped and legacy phase names).
- `model-routing-configuration`: Update `model_policy.py` and `apply-flow` cross-link paths from `skills/apply-wave/` to `skills/apply-flow/`.
- `token-footprint-benchmarking`: Migrate structural anchors, interactive gate checks, and baseline targets from `apply-wave` to `apply-flow`.

## Impact

- **Parent Epic:** `openspec/changes/epic-4-flow-restructure/`
- **Depends on:** None (Wave 1 is unblocked once Tier 1 commits)
- **Consumed by:** `epic-4-flow-restructure-wave-2-plan-roadmap` and `epic-4-flow-restructure-wave-3-user-manual-docs`
- **Downstream code targets (executed in Tier 3 phases):** `skills/apply-flow/` (moved from `skills/apply-wave/`), `skills/plan-waves/SKILL.md`, `skills/configure-models/SKILL.md`, `README.md`, `agent-plugin.json`, `.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`, `openspec/specs/`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`.
- **Open Questions to Investigate (in Tier 2 `openspec-explore`):**
  1. What exact Step 0 Explore-First Gate auto-proceed criteria should apply to a standalone OpenSpec change when `isPlanningComplete: false` vs. `isPlanningComplete: true` (since there is no parent wave `design.md` to settle contracts)?
  2. What exact `apply-flow` frontmatter `description` phrasing cleanly triggers for any OpenSpec change while respecting Surface 1 token budgets and avoiding false-positive triggers on pure exploration?
  3. Should any references inside `model-policy-cli` or `subagent-model-routing` specs also be updated in Wave 1, or only specs that explicitly name `apply-wave`?
  4. Should `scripts/validate_plugin.py` or `tests/test_token_benchmark.py` add a regression check confirming zero stale `apply-wave` path references remain across active `skills/` and manifests?
