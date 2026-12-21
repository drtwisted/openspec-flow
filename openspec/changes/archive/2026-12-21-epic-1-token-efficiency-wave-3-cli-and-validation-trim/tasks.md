# Tasks

## 1. Wave 3 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 phase handoffs (`epic-1-token-efficiency-wave-3-phase-1-decisions-cli-compact-modes` and `epic-1-token-efficiency-wave-3-phase-2-validation-churn-trim-and-baseline-refresh`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear in `openspec list --json` with `isPlanningComplete: false`

## 2. Phase Planning and Execution Tracking

- [x] 2.1 Plan and execute `epic-1-token-efficiency-wave-3-phase-1-decisions-cli-compact-modes` via `apply-wave` (enhance `skills/apply-wave/scripts/decisions.py` with hybrid auto-compact `N>10` `summary --markdown`, single-scope deduplicated `list`, `--compact`/`--full`/`--limit`/`--active-only`, `add --validate`, `summary --validate`, and concise repo-relative non-JSON mutation outputs; expand `skills/apply-wave/scripts/test_decisions.py`; sync `openspec-decision-tracking` spec delta; verify `python3 skills/apply-wave/scripts/test_decisions.py`, `python3 -m unittest discover -s tests -v`, `python3 tests/token_benchmark.py --check`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` pass)
- [x] 2.2 Plan and execute `epic-1-token-efficiency-wave-3-phase-2-validation-churn-trim-and-baseline-refresh` via `apply-wave` (Depends on: `epic-1-token-efficiency-wave-3-phase-1-decisions-cli-compact-modes`, and coordinate cleanly after Wave 2 on `SKILL.md`/`token-baseline.json`; prune provably redundant unchanged-state validation calls and verbose `openspec status/list --json` loops in `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md`, sync `wave-execution-autonomy` spec delta, deliberately refresh `docs/benchmarks/token-baseline.json` via `--write-baseline`, append Wave 3 before/after metrics to `docs/benchmarks/token-audit.md`, and verify full plugin, benchmark, and `unittest` suites pass)

## Workflow follow-up

- Execute generated Wave 3 phases sequentially (`phase-1` then `phase-2`, coordinating `phase-2` cleanly after Wave 2) via `apply-wave`.
- Once both phases (`2.1` and `2.2`) are checked off, run `openspec validate epic-1-token-efficiency-wave-3-cli-and-validation-trim --strict`, sync `openspec-decision-tracking` and `wave-execution-autonomy` to `openspec/specs/`, archive `epic-1-token-efficiency-wave-3-cli-and-validation-trim`, and run `python3 skills/apply-wave/scripts/decisions.py sync --change epic-1-token-efficiency-wave-3-cli-and-validation-trim`.
