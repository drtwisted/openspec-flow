# Tasks

## 1. Wave 1 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 phase handoffs (`epic-1-token-efficiency-wave-1-phase-1-benchmark-harness` and `epic-1-token-efficiency-wave-1-phase-2-baseline-and-audit-report`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear in `openspec list --json` with `isPlanningComplete: false`

## 2. Phase Planning and Execution Tracking

- [ ] 2.1 Plan and execute `epic-1-token-efficiency-wave-1-phase-1-benchmark-harness` via `apply-wave` (deliver stdlib-only `tests/token_benchmark.py` and `tests/test_token_benchmark.py` covering all 4 token-burn surfaces, calibrated regex token estimation, Effectiveness-First structural invariant checks, `+2%`/`+5%` regression gating, and optional `--transcript` parsing; verify `python3 -m unittest discover -s tests -v`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` pass)
- [ ] 2.2 Plan and execute `epic-1-token-efficiency-wave-1-phase-2-baseline-and-audit-report` via `apply-wave` (Depends on: `epic-1-token-efficiency-wave-1-phase-1-benchmark-harness`; generate and commit `docs/benchmarks/token-baseline.json`, author the 4-surface quantitative audit and prioritized Waves 2–4 optimization roadmap in `docs/benchmarks/token-audit.md`, and verify `python3 tests/token_benchmark.py --check`, `python3 -m unittest discover -s tests -v`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` pass)

## Workflow follow-up

- Execute generated Wave 1 phases sequentially (`phase-1` then `phase-2`) via `apply-wave`.
- Once both phases (`2.1` and `2.2`) are checked off, run `openspec validate epic-1-token-efficiency-wave-1-baseline-and-benchmarks --strict`, sync `token-footprint-benchmarking` to `openspec/specs/`, archive `epic-1-token-efficiency-wave-1-baseline-and-benchmarks`, and run `python3 skills/apply-wave/scripts/decisions.py sync --change epic-1-token-efficiency-wave-1-baseline-and-benchmarks`.
