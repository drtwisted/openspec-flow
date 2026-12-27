# Tasks

## 1. Wave Investigation Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 2 Wave handoffs (`epic-4-flow-restructure-wave-1-apply-flow`, `epic-4-flow-restructure-wave-2-plan-roadmap`, and `epic-4-flow-restructure-wave-3-user-manual-docs`) containing only `.openspec.yaml` and `proposal.md`, and verify all three appear cleanly in `openspec list`

## 2. Wave Investigations and Phase Decomposition

- [x] 2.1 Investigate and plan Wave 1 (`epic-4-flow-restructure-wave-1-apply-flow`) via `plan-waves` Tier 2: resolve Wave 1 Open Questions, author Wave 1 `specs/`, `design.md`, and `tasks.md`, scaffold proposal-only phases (`epic-4-flow-restructure-wave-1-phase-<P>-<phase-slug>`), and verify with `openspec validate epic-4-flow-restructure-wave-1-apply-flow --strict`
- [x] 2.2 Investigate and plan Wave 2 (`epic-4-flow-restructure-wave-2-plan-roadmap`) via `plan-waves` Tier 2 after Wave 1 settles `skills/apply-flow/`: resolve Wave 2 Open Questions, author Wave 2 `specs/`, `design.md`, and `tasks.md`, scaffold proposal-only phases (`epic-4-flow-restructure-wave-2-phase-<P>-<phase-slug>`), and verify with `openspec validate epic-4-flow-restructure-wave-2-plan-roadmap --strict`
- [ ] 2.3 Investigate and plan Wave 3 (`epic-4-flow-restructure-wave-3-user-manual-docs`) via `plan-waves` Tier 2 after Wave 1 settles `skills/apply-flow/`: resolve Wave 3 Open Questions, author Wave 3 `specs/`, `design.md`, and `tasks.md`, scaffold proposal-only phases (`epic-4-flow-restructure-wave-3-phase-<P>-<phase-slug>`), and verify with `openspec validate epic-4-flow-restructure-wave-3-user-manual-docs --strict`

## Workflow follow-up

- Execute each Wave's scaffolded phases in dependency order via `apply-wave` (during Wave 1) and `apply-flow` (Tier 3 once Wave 1 lands).
- Once all three Waves are planned, tracked `[x]` above, and ready, validate `epic-4-flow-restructure --strict`, sync `flow-lifecycle-architecture` specs cleanly, archive `epic-4-flow-restructure`, and run `decisions.py sync --change epic-4-flow-restructure`.
