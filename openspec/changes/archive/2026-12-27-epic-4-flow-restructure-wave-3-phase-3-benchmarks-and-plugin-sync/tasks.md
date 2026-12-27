# Tasks

## 1. Steps 0–5 Benchmark Anchors, Baseline Refresh & Manifest Sync

- [x] 1.1 Update `tests/token_benchmark.py` for `apply-flow` Steps 0–5: update Surface 3 (`Step 1`/`Step 2`/`Step 3`), Surface 4 Commit Plan gate extraction (`Step 5:`), and `plan-waves` Tier 3 split-step regex (`Step 5`), and add Effectiveness-First anchors in `_APPLY_FLOW_ANCHORS` enforcing `flow_config.py` / `flow-config.yaml` layering, Step 2 User's Manual Sync (`detect-docs` template adoption & `internal-only` skip), Step 3 combined independent verifier `Manual:` audit, and Step 5 `openspec/flow-config.yaml` denylist.
- [x] 1.2 Update `tests/test_token_benchmark.py` for Steps 0–5 gate/anchor totals and add strip-test cases asserting `--check` fails whenever any `flow_config.py` / Step 2 User's Manual / `internal-only` / Step 3 `Manual:` / Step 5 `openspec/flow-config.yaml` anchor is stripped.
- [x] 1.3 Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and verify `python3 tests/token_benchmark.py --check` exits 0 with zero warnings.
- [x] 1.4 Run `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` across all 4 target harnesses.
- [x] 1.5 Run full repository verification suites (`python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s skills/plan-roadmap/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s tests -p 'test_*.py' -v`, and `python3 tests/token_benchmark.py --check`) and confirm all exit 0 cleanly.
