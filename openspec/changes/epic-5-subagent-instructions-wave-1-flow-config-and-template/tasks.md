# Tasks

## 1. Wave 1 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 Phase handoffs (`epic-5-subagent-instructions-wave-1-phase-1-subagents-schema-and-cli` and `epic-5-subagent-instructions-wave-1-phase-2-template-guidance-and-specs`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear cleanly in `openspec list`

## 2. Phase Planning and Execution Tracking

- [x] 2.1 Plan, implement, and independently verify `epic-5-subagent-instructions-wave-1-phase-1-subagents-schema-and-cli` via `apply-flow`: extend `skills/apply-flow/scripts/flow_config.py` with `subagents.<role>.{instructions,files}` schema, layer-aware path safety & strict existence validation, additive composition, and `show`/`resolve`/`set`/`unset`/`validate` CLI support, covered by `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_flow_config.py' -v`
- [ ] 2.2 Plan, implement, and independently verify `epic-5-subagent-instructions-wave-1-phase-2-template-guidance-and-specs` via `apply-flow`: update `render_manual_template()` and `GREENFIELD_SECTION_HINTS` in `skills/apply-flow/scripts/flow_config.py` for end-user-experience-only manual defaults (greenfield & brownfield), add template tests, and verify with `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`

## Workflow follow-up

- Execute Phases 1 and 2 sequentially via `apply-flow` (Tier 3).
- When Phase 2 completes (all tasks `[x]` above), `apply-flow` Step 4 validates `epic-5-subagent-instructions-wave-1-flow-config-and-template --strict`, syncs `flow-config-and-user-manual` specs, archives Wave 1, and runs `decisions.py sync --change epic-5-subagent-instructions-wave-1-flow-config-and-template`.
