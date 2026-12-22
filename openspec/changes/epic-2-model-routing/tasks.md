# Tasks

## 1. Wave Investigation Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 2 Wave handoffs (`epic-2-model-routing-wave-1-policy-config-and-resolver` and `epic-2-model-routing-wave-2-skill-integration-and-onboarding`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear cleanly in `openspec list`

## 2. Wave Investigations and Phase Decomposition

- [x] 2.1 Investigate and plan Wave 1 (`epic-2-model-routing-wave-1-policy-config-and-resolver`) via `plan-waves` Tier 2: resolve Wave 1 Open Questions, author Wave 1 `specs/`, `design.md`, and `tasks.md`, scaffold proposal-only phases (`epic-2-model-routing-wave-1-phase-<P>-<phase-slug>`), and verify with `openspec validate epic-2-model-routing-wave-1-policy-config-and-resolver --strict`
- [ ] 2.2 Investigate and plan Wave 2 (`epic-2-model-routing-wave-2-skill-integration-and-onboarding`) via `plan-waves` Tier 2 after Wave 1 contracts settle: resolve Wave 2 Open Questions, author Wave 2 `specs/`, `design.md`, and `tasks.md`, scaffold proposal-only phases (`epic-2-model-routing-wave-2-phase-<P>-<phase-slug>`), and verify with `openspec validate epic-2-model-routing-wave-2-skill-integration-and-onboarding --strict`

## Workflow follow-up

- Execute each Wave's scaffolded phases in dependency order via `apply-wave` (Tier 3).
- Once both Waves are planned, tracked `[x]` above, and ready, validate `epic-2-model-routing --strict`, sync `subagent-model-routing` specs cleanly, archive `epic-2-model-routing`, and run `decisions.py sync --change epic-2-model-routing`.
