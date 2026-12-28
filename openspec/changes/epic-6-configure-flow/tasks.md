# Tasks

## 1. Wave Investigation Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 2 Wave handoff (`epic-6-configure-flow-wave-1-configure-flow-skill`) containing only `.openspec.yaml` and `proposal.md`, and verify it appears cleanly in `openspec list`

## 2. Wave Investigations and Phase Decomposition

- [ ] 2.1 Investigate and plan Wave 1 (`epic-6-configure-flow-wave-1-configure-flow-skill`) via `plan-waves` Tier 2: resolve Wave 1 Open Questions, author Wave 1 `specs/`, `design.md`, and `tasks.md`, scaffold proposal-only phases (`epic-6-configure-flow-wave-1-phase-<P>-<phase-slug>`), and verify with `openspec validate epic-6-configure-flow-wave-1-configure-flow-skill --strict`

## Workflow follow-up

- Execute Wave 1's scaffolded phases in dependency order via `apply-flow` (Tier 3).
- When Wave 1 Tier 2 planning completes (marking Task 2.1 `[x]`), validate `epic-6-configure-flow --strict`, sync `interactive-flow-configuration` specs cleanly, archive `epic-6-configure-flow`, and run `decisions.py sync --change epic-6-configure-flow`.
