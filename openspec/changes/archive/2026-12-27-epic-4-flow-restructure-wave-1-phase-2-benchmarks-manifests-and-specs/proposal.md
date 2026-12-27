# Proposal

## Why

After Phase 1 relocates `skills/apply-wave/` to `skills/apply-flow/` and updates sibling skills, `release.py`, and `README.md`, the token-footprint benchmark harness, multi-harness plugin manifests, committed baseline snapshot, and automated stale-reference guard must be migrated and validated so the entire repository passes strict CI/release verification with zero stale `apply-wave` references.

## What Changes

- Migrate `tests/token_benchmark.py` and `tests/test_token_benchmark.py` from `apply-wave` to `apply-flow` (updating Effectiveness-First structural anchors, interactive gate checks, strip tests, and `skills/apply-flow/scripts/decisions.py` lookup).
- Add a regression test in `tests/test_token_benchmark.py` asserting zero stale `apply-wave` references remain across active `skills/`, `scripts/`, `README.md`, `agent-plugin.json`, and synced manifests (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`), ignoring historical `openspec/changes/archive/` and `openspec/decisions/`.
- Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and confirm `python3 tests/token_benchmark.py --check` exits 0 with zero warnings.
- Run `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` to sync and strictly verify all 4 target plugin manifests.
- Run full unit test suites (`skills/apply-flow/scripts` and `tests/`) and ensure all 7 active specs are ready for clean Wave 1 archival.

## Capabilities

### New Capabilities

<!-- None; implements parent Wave 1 verification contracts. -->

### Modified Capabilities

- `token-footprint-benchmarking`: Migrate structural anchors and baseline verification from `apply-wave` to `apply-flow` and add the zero-stale-`apply-wave`-reference regression guard.

## Impact

- **Parent Wave:** `openspec/changes/epic-4-flow-restructure-wave-1-apply-flow/`
- **Depends on:** `epic-4-flow-restructure-wave-1-phase-1-skill-rename-and-generalization`
- **Consumed by:** `epic-4-flow-restructure-wave-2-plan-roadmap` and `epic-4-flow-restructure-wave-3-user-manual-docs`
- **Concrete targets:** `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, `.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`, `package.json`, `plugin.json`, `opencode.json`.
