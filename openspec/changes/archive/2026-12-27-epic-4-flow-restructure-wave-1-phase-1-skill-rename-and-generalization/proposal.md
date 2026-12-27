# Proposal

## Why

Renaming `skills/apply-wave/` to `skills/apply-flow/` and generalizing the workflow to execute both standalone OpenSpec changes and wave phases must land before benchmark migration, manifest synchronization, and downstream Waves 2–3 can target the new skill directory and script paths.

## What Changes

- **BREAKING** cleanly move `skills/apply-wave/` to `skills/apply-flow/` (`SKILL.md`, `agents/openai.yaml`, `scripts/decisions.py`, `scripts/model_policy.py`, `scripts/test_decisions.py`, `scripts/test_model_policy.py`), updating module docstrings and removing `skills/apply-wave/`.
- Generalize `skills/apply-flow/SKILL.md` (and `skills/apply-flow/agents/openai.yaml`) per parent Wave 1 design decisions:
  - Narrow frontmatter `description` triggering explicitly on `apply-flow` or `openspec apply` (for both standalone OpenSpec changes and wave phases `epic-<E>-...-wave-<W>-phase-<P>-*` / legacy `wave-<W>-phase-<P>-*`).
  - Conditional Step 0 parent-wave resolution (wave phases resolve parent wave and allow settled-parent auto-proceed when `isPlanningComplete: false`; standalone changes auto-proceed ONLY when `isPlanningComplete: true` and HARD STOP into interactive `openspec-explore` when `isPlanningComplete: false`).
  - Conditional Step 3 parent-wave ticking/archiving and conditional Step 4 next-change chaining (omitted on standalone changes).
- Update sibling skills (`skills/plan-waves/SKILL.md`, `skills/configure-models/SKILL.md`), `README.md`, `agent-plugin.json`, `scripts/release.py`, and `tests/test_release.py` to reference `apply-flow` and `skills/apply-flow/scripts/` exclusively.
- Verify `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v` and `python3 -m unittest tests/test_release.py -v` pass cleanly.

## Capabilities

### New Capabilities

<!-- None; implements parent Wave 1 contracts. -->

### Modified Capabilities

- `wave-execution-autonomy`: Rename `apply-wave` to `apply-flow` and generalize standalone + wave-phase Step 0, Step 3, and Step 4 execution semantics.
- `wave-naming-convention`: Update Tier 3 skill naming and narrow `apply-flow` discovery triggers.
- `model-routing-configuration`: Update `configure-models` and `apply-flow` cross-link and script paths.
- `model-policy-cli`: Update script path references to `skills/apply-flow/scripts/model_policy.py`.
- `subagent-model-routing`: Update skill and script references to `apply-flow` / `skills/apply-flow/scripts/model_policy.py`.
- `workflow-token-efficiency`: Update skill and script references to `skills/apply-flow/` and `skills/apply-flow/scripts/decisions.py`.

## Impact

- **Parent Wave:** `openspec/changes/epic-4-flow-restructure-wave-1-apply-flow/`
- **Depends on:** None
- **Consumed by:** `epic-4-flow-restructure-wave-1-phase-2-benchmarks-manifests-and-specs`
- **Concrete targets:** `skills/apply-flow/` (moved from `skills/apply-wave/`), `skills/plan-waves/SKILL.md`, `skills/configure-models/SKILL.md`, `README.md`, `agent-plugin.json`, `scripts/release.py`, `tests/test_release.py`.
