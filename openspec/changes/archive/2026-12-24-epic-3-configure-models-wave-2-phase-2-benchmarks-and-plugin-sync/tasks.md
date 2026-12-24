# Tasks

## 1. Benchmark Anchors and Strip Tests

- [x] 1.1 Add `_CONFIGURE_MODELS_ANCHORS` (5 Effectiveness-First invariants) to `tests/token_benchmark.py` and register `configure-models` in `evaluate_effectiveness_invariants`
- [x] 1.2 Add strip tests for all 5 `configure-models` anchors (and update any invariant-count assertions) in `tests/test_token_benchmark.py`, verifying `python3 -m unittest discover -s tests -p 'test_token_benchmark.py' -v` passes cleanly

## 2. Manifest Sync, Baseline Refresh, and Full Verification

- [x] 2.1 Run `python3 scripts/sync_plugin.py --root .` to synchronize all target manifests with `agent-plugin.json` and refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json`
- [x] 2.2 Verify `python3 tests/token_benchmark.py --check`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, and `python3 -m unittest discover -s tests -p 'test_*.py' -v` all exit 0 with zero warnings
