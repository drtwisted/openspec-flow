# Proposal

## Why

Executing routine OpenSpec wave phases currently interrupts the user up to three separate times (Explore Gate, Execution Plan confirmation, and Commit Plan approval) even when the parent wave has already settled every contract, scope boundary, and file target. At the same time, choices made during planning, implementation, verification, and ad-hoc session discussions—both human decisions and autonomous agent decisions—are not captured in a uniform, validated, schema-independent OpenSpec decision record, and the wave workflow skills need a dedicated standalone home (`openspec-flow`) reusable across projects.

## What Changes

- Establish the standalone `openspec-flow` skill-pack layout containing `skills/executing-wave-phases/` and `skills/planning-epic-waves/`, seeded from the baseline wave workflow skills and generalized to be ecosystem-agnostic across projects.
- Enhance `skills/executing-wave-phases/SKILL.md` with objective, ecosystem-agnostic **auto-proceed rules** for simple scenarios across Step 0 (Explore Gate), Pre-Step 1 (Hybrid Execution Plan), unreadable `openspec-*` skill CLI fallback, and Step 4 (simple local-only Commit Plan), while preserving strict hard-stop escalation triggers for ambiguity, risk, or non-simple changes.
- Add a portable, zero-dependency Python 3 decision-tracking utility (`skills/executing-wave-phases/scripts/decisions.py`) with a stdlib unit test suite (`skills/executing-wave-phases/scripts/test_decisions.py`) providing CRUD, strict validation, session promotion, archive syncing, and summary digests across any OpenSpec repository.
- Define a schema-independent, concise-but-descriptive decision store under `openspec/decisions/<change-name>/` (synced from in-flight `openspec/changes/<change-name>/decisions/` on archive), plus `openspec/decisions/_sessions/<session-id>/` and `openspec/decisions/_general/` for tracking decisions made outside of active changes.
- Require recording **all** decisions—both `attended` (`human` / `joint`) and `unattended` (`agent`)—across wave planning and phase execution, surfacing an `unattended` decision digest alongside Commit Plans and final handoffs.
- Synchronize `skills/planning-epic-waves/SKILL.md` so its Tier 3 workflow diagram reflects the updated `executing-wave-phases` autonomy and decision gates, and Tier 1/2 planning records human and explore decisions via the shared `decisions.py` utility.

## Capabilities

### New Capabilities

- `wave-execution-autonomy`: Objective auto-proceed criteria, hard-stop escalation triggers, unattended decision digests, and sibling skill synchronization for autonomous wave phase execution across projects.
- `openspec-decision-tracking`: Schema-independent OpenSpec decision storage, concise-but-descriptive record format, session-to-change promotion, archive syncing, and zero-dependency CRUD/validation CLI utility.

### Modified Capabilities

## Impact

- **Standalone skill pack (`openspec-flow`):** `skills/executing-wave-phases/SKILL.md`, `skills/planning-epic-waves/SKILL.md`.
- **Bundled portable utility & tests:** `skills/executing-wave-phases/scripts/decisions.py`, `skills/executing-wave-phases/scripts/test_decisions.py`.
- **Consumer OpenSpec repository layout (on use):** `openspec/changes/<change>/decisions/`, `openspec/decisions/<change>/`, `openspec/decisions/_sessions/<session-id>/`, and `openspec/decisions/_general/` (zero dependency on OpenSpec's internal schema).
