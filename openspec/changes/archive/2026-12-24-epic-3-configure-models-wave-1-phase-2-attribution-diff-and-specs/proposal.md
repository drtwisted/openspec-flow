# Proposal

## Why

Once Phase 1 delivers presets and strictly validated `set`/`unset`/`reset` mutations in `skills/apply-wave/scripts/model_policy.py`, users and the upcoming Wave 2 `configure-models` skill need deterministic layer provenance (`default` vs. `global` vs. `project`) and a non-mutating `diff` / resolution-simulation view to see exactly what each layer overrides and how routing degrades between live exact enums and abstract fallback tiers.

## What Changes

- Update `skills/apply-wave/scripts/model_policy.py`:
  - Extend `EffectivePolicy` and `load_effective_policy` to capture per-field `provenance` (`default`, `global`, `project`) alongside parsed per-layer dicts (`global_layer`, `project_layer`) without altering merge precedence or existing return fields.
  - Extend `show` with `--layers` to render per-field layer attribution in text and JSON outputs while keeping default `show` (without `--layers`) 100% backward-compatible.
  - Add `diff [--available <csv>] [--allow-orchestrator] [--json]` reporting every key differing from built-in defaults across `global`, `project`, and `effective` layers plus non-mutating live-enum and pure abstract-fallback resolution simulations across all six bands.
- Extend `skills/apply-wave/scripts/test_model_policy.py` with thorough unit tests covering provenance across default/global/sparse-project stacks, `show --layers` (text & JSON), `diff` (unconfigured, global-only, sparse-project, live-enum vs. fallback simulation, non-mutation guarantee), and full backward compatibility of legacy CLI contracts.
- Run full repository verification (`skills/apply-wave/scripts` unit tests, `tests/` unit tests, `scripts/validate_plugin.py --strict`, `scripts/package_codex.py --check`, and `tests/token_benchmark.py --check`).

## Capabilities

### New Capabilities

<!-- None; completes Wave 1 slice of `model-policy-cli`. -->

### Modified Capabilities

- `model-policy-cli`: Add per-field layer provenance (`show --layers`) and non-mutating `diff` with live-enum vs. abstract-tier fallback simulation.

## Impact

- **Parent Wave:** `openspec/changes/epic-3-configure-models-wave-1-policy-cli-mutations/`
- **Depends on:** `epic-3-configure-models-wave-1-phase-1-presets-and-mutations`
- **Consumed by:** `epic-3-configure-models-wave-2-configure-models-skill`
- **Target files:** `skills/apply-wave/scripts/model_policy.py`, `skills/apply-wave/scripts/test_model_policy.py`, and `openspec/specs/model-policy-cli/spec.md` (via Phase 2 & Wave 1 archive sync).
