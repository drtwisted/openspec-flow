# Proposal

## Why

After Phase 1 adds `flow_config.py` and Phase 2 renumbers `apply-flow` cleanly to Steps 0–5 with User's Manual Sync and combined verification, the Effectiveness-First token benchmark harness (`tests/token_benchmark.py` and `tests/test_token_benchmark.py`), committed baseline (`docs/benchmarks/token-baseline.json`), and all four multi-harness plugin manifests must be updated and strictly verified to complete Wave 3 and Epic 4 cleanly.

## What Changes

- Update `tests/token_benchmark.py` and `tests/test_token_benchmark.py` for `apply-flow` Steps 0–5:
  - Update Surface 3 (`Step 1` + `Step 2` + `Step 3`) and Surface 4 (`step_5_commit_plan_gate`) matchers cleanly while preserving 5/5 interactive gate non-echo coverage.
  - Add Effectiveness-First anchors and strip tests for `flow_config.py` / `flow-config.yaml` layering, Step 2 User's Manual Sync + brownfield/greenfield adoption + `internal-only` skip filtering, Step 3 combined independent verifier `Manual:` audit, and Step 5 `openspec/flow-config.yaml`/template denylist.
- Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and confirm `python3 tests/token_benchmark.py --check` exits 0 with zero warnings.
- Run `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, and all 3 repository unit test suites (`skills/apply-flow/scripts`, `skills/plan-roadmap/scripts`, `tests/`) cleanly.

## Capabilities

### New Capabilities

<!-- None -->

### Modified Capabilities

- `token-footprint-benchmarking`: Enforce `flow-config.yaml` / User's Manual Steps 0–5 structural anchors and refresh the committed baseline.

## Impact

- **Parent Wave:** `openspec/changes/epic-4-flow-restructure-wave-3-user-manual-docs/`
- **Depends on:** `epic-4-flow-restructure-wave-3-phase-2-apply-flow-user-manual-step`
- **Consumed by:** End users and CI/release verification
- **Concrete targets:** `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, `.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`, `package.json`, `plugin.json`, `opencode.json`.
