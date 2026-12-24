# Tasks

## 1. Wave Investigation Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 2 Wave handoffs (`epic-3-configure-models-wave-1-policy-cli-mutations` and `epic-3-configure-models-wave-2-configure-models-skill`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear cleanly in `openspec list`

## 2. Wave Investigations and Phase Decomposition

- [x] 2.1 Investigate and plan Wave 1 (`epic-3-configure-models-wave-1-policy-cli-mutations`) via `plan-waves` Tier 2: resolve Wave 1 Open Questions, author Wave 1 `specs/`, `design.md`, and `tasks.md`, scaffold proposal-only phases (`epic-3-configure-models-wave-1-phase-<P>-<phase-slug>`), and verify with `openspec validate epic-3-configure-models-wave-1-policy-cli-mutations --strict`
- [x] 2.2 Investigate and plan Wave 2 (`epic-3-configure-models-wave-2-configure-models-skill`) via `plan-waves` Tier 2 after Wave 1 contracts settle: resolve Wave 2 Open Questions, author Wave 2 `specs/`, `design.md`, and `tasks.md`, scaffold proposal-only phases (`epic-3-configure-models-wave-2-phase-<P>-<phase-slug>`), and verify with `openspec validate epic-3-configure-models-wave-2-configure-models-skill --strict`

## Workflow follow-up

- Execute each Wave's scaffolded phases in dependency order via `apply-wave` (Tier 3).
- Once both Waves are planned, tracked `[x]` above, and ready, validate `epic-3-configure-models --strict`, sync `model-routing-configuration` specs cleanly, archive `epic-3-configure-models`, and run `decisions.py sync --change epic-3-configure-models`.
