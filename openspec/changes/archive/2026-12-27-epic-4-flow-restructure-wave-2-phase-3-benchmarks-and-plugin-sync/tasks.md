# Tasks

## 1. 4-Skill Benchmark Anchors, Baseline Refresh & Manifest Sync

- [x] 1.1 Add `_PLAN_ROADMAP_ANCHORS` (5 Effectiveness-First anchors: Explore-First Gate + non-echo, `roadmap.py` CLI + broken-CLI hard stop, Parking Lot & `--force --reason` active-item guard, `decisions.py --general` tracking, and mandatory Commit Plan approval + non-echo) to `tests/token_benchmark.py` and register `"plan-roadmap"` in the anchor evaluation map.
- [x] 1.2 Update `tests/test_token_benchmark.py` for the 4-skill layout (confirming `skills/plan-roadmap/SKILL.md` appears in Surface 1) and add strip tests asserting `--check` fails whenever any of the 5 `plan-roadmap` anchors is stripped.
- [x] 1.3 Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and confirm `python3 tests/token_benchmark.py --check` exits 0 with zero warnings.
- [x] 1.4 Run `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` across all 4 target harnesses.
- [x] 1.5 Run full repository verification suites (`python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s skills/plan-roadmap/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s tests -p 'test_*.py' -v`, and `python3 tests/token_benchmark.py --check`) and confirm all exit 0 cleanly.
