# Proposal

## Why

Adding the fourth skill (`skills/plan-roadmap/`) and optional `plan-waves` roadmap hooks requires extending the Effectiveness-First token benchmark harness (`tests/token_benchmark.py` and `tests/test_token_benchmark.py`), refreshing `docs/benchmarks/token-baseline.json`, and syncing and strictly validating all four multi-harness plugin manifests so the entire repository passes CI and release checks cleanly.

## What Changes

- Add Effectiveness-First structural anchors and strip tests for `skills/plan-roadmap/SKILL.md` (Explore-First Gate + non-echo, `roadmap.py` CLI + broken-CLI hard stop, Parking Lot & `--force --reason` active-item guard, `decisions.py --general` tracking, mandatory Commit Plan approval + non-echo) to `tests/token_benchmark.py` and `tests/test_token_benchmark.py` (supporting the 4-skill layout cleanly).
- Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and verify `python3 tests/token_benchmark.py --check` exits 0 with zero warnings.
- Run `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` across all 4 target harnesses (`claude-code`, `opencode`, `codex`, `antigravity`).
- Run full unit test suites across `skills/apply-flow/scripts`, `skills/plan-roadmap/scripts`, and `tests/` and confirm zero warnings or failures.

## Capabilities

### New Capabilities

<!-- None -->

### Modified Capabilities

- `token-footprint-benchmarking`: Enforce `plan-roadmap` Effectiveness-First structural invariants and refresh the 4-skill baseline.

## Impact

- **Parent Wave:** `openspec/changes/epic-4-flow-restructure-wave-2-plan-roadmap/`
- **Depends on:** `epic-4-flow-restructure-wave-2-phase-2-skill-and-plan-waves-integration`
- **Consumed by:** End users and `epic-4-flow-restructure-wave-3-user-manual-docs`
- **Concrete targets:** `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, `.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`, `package.json`, `plugin.json`, `opencode.json`.
