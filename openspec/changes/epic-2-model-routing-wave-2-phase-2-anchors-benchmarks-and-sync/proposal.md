# Proposal

## Why

After Phase 1 updates `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` for policy-driven model routing, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, and `docs/benchmarks/token-baseline.json` must be updated to enforce the new structural safety invariants (policy CLI, first-run onboarding, live-enum + abstract-tier fallback, cost-ceiling confirmation stop, strict verifier floor, and 1-fail logic-gap retry step-up) and record the clean post-Wave-2 token baseline.

## What Changes

- Update `tests/token_benchmark.py` Effectiveness-First structural anchors (`_APPLY_WAVE_ANCHORS`) to validate `model_policy.py` integration, live-enum + abstract-tier fallback, cost-ceiling confirmation stop, first-run onboarding preview/confirm, strict verifier floor, and 1-fail logic-gap retry step-up while retaining all existing safety anchors.
- Update `tests/test_token_benchmark.py` anchor strip-test mutations to verify stripping any new or existing model-routing invariant causes `token_benchmark.py --check` to fail even when file size shrinks.
- Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json`.
- Run the full repository verification suite (`tests/`, `skills/apply-wave/scripts/`, `token_benchmark.py --check`, `sync_plugin.py`, `validate_plugin.py --strict`, `package_codex.py --check`).

## Capabilities

### New Capabilities

<!-- None -->

### Modified Capabilities

- `token-footprint-benchmarking`: Add configurable model-routing structural anchors, strip tests, and refreshed post-Wave-2 baseline verification.

## Impact

- **Parent Wave:** `openspec/changes/epic-2-model-routing-wave-2-skill-integration-and-onboarding/`
- **Depends on:** `epic-2-model-routing-wave-2-phase-1-skill-integration-and-onboarding`
- **Consumed by:** All downstream `openspec-flow` contributors and CI/local regression checks
- **Target files:** `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`
