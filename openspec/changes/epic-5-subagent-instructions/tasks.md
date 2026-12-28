# Tasks

## 1. Wave Investigation Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 2 Wave handoffs (`epic-5-subagent-instructions-wave-1-flow-config-and-template` and `epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear cleanly in `openspec list`

## 2. Wave Investigations and Phase Decomposition

- [ ] 2.1 Investigate and plan Wave 1 (`epic-5-subagent-instructions-wave-1-flow-config-and-template`) via `plan-waves` Tier 2: resolve Wave 1 Open Questions, author Wave 1 `specs/`, `design.md`, and `tasks.md`, scaffold proposal-only phases (`epic-5-subagent-instructions-wave-1-phase-<P>-<phase-slug>`), and verify with `openspec validate epic-5-subagent-instructions-wave-1-flow-config-and-template --strict`
- [ ] 2.2 Investigate and plan Wave 2 (`epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails`) via `plan-waves` Tier 2 after Wave 1 settles `flow_config.py`: resolve Wave 2 Open Questions, author Wave 2 `specs/`, `design.md`, and `tasks.md`, scaffold proposal-only phases (`epic-5-subagent-instructions-wave-2-phase-<P>-<phase-slug>`), and verify with `openspec validate epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails --strict`

## Workflow follow-up

- Execute each Wave's scaffolded phases in dependency order via `apply-flow` (Tier 3).
- Once both Waves are planned, tracked `[x]` above, and ready, validate `epic-5-subagent-instructions --strict`, sync `subagent-role-instructions` specs cleanly, archive `epic-5-subagent-instructions`, and run `decisions.py sync --change epic-5-subagent-instructions`.
