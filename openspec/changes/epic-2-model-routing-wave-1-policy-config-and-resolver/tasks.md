# Tasks

## 1. Wave 1 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 phase handoffs (`epic-2-model-routing-wave-1-phase-1-schema-parser-and-merge` and `epic-2-model-routing-wave-1-phase-2-resolver-and-cli`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear cleanly in `openspec list`

## 2. Phase Planning and Execution Tracking

- [x] 2.1 Execute `epic-2-model-routing-wave-1-phase-1-schema-parser-and-merge` via `apply-wave`: implement built-in 6-band schema, strict stdlib YAML parser, layered per-field merge, `init`/`validate` CLI commands, and unit tests; verify with `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_model_policy.py' -v`
- [ ] 2.2 Execute `epic-2-model-routing-wave-1-phase-2-resolver-and-cli` via `apply-wave` (Depends on: `epic-2-model-routing-wave-1-phase-1-schema-parser-and-merge`): implement deterministic live-enum + abstract-tier resolver, `show`/`resolve` CLI commands, end-to-end subprocess tests, and verify with `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check`

## Workflow follow-up

- Run Phase 1 and Phase 2 sequentially via `apply-wave`.
- Once all Phase tasks above are `[x]`, validate `epic-2-model-routing-wave-1-policy-config-and-resolver --strict`, sync `model-policy-cli` specs to `openspec/specs/`, archive Wave 1, and run `decisions.py sync --change epic-2-model-routing-wave-1-policy-config-and-resolver`.
