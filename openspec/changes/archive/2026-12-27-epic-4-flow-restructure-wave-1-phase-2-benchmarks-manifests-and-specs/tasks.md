# Tasks

## 1. Benchmark Migration, Stale-Reference Guard & Multi-Harness Sync

- [x] 1.1 Migrate `tests/token_benchmark.py` from `apply-wave` to `apply-flow` (rename `_APPLY_WAVE_ANCHORS` -> `_APPLY_FLOW_ANCHORS`, update `"apply-wave"` skill/section/gate keys and `skills/apply-flow/scripts/decisions.py` lookup, and update the `plan-waves` Tier 3 summary anchor to `apply-flow`).
- [x] 1.2 Migrate `tests/test_token_benchmark.py` from `apply-wave` to `apply-flow` (fixture paths, gate IDs, anchor IDs, strip tests) and add a regression test asserting zero stale `apply-wave` references across active `skills/`, `scripts/`, `.github/workflows/release.yml`, `README.md`, `agent-plugin.json`, and synced manifests (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`, `package.json`, `plugin.json`, `opencode.json`), ignoring `openspec/changes/archive/`, `openspec/decisions/`, and `__pycache__` (including a positive synthetic-failure unit check).
- [x] 1.3 Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and verify `python3 tests/token_benchmark.py --check` exits 0 with zero warnings.
- [x] 1.4 Run `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` to sync and strictly validate all 4 target plugin manifests.
- [x] 1.5 Run full repository test and benchmark suites (`python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s tests -p 'test_*.py' -v`, and `python3 tests/token_benchmark.py --check`) and confirm all exit 0 cleanly.
