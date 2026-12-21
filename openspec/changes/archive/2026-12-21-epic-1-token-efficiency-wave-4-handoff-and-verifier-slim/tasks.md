# Tasks

## 1. Wave 4 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 phase handoffs (`epic-1-token-efficiency-wave-4-phase-1-handoff-and-verifier-contracts` and `epic-1-token-efficiency-wave-4-phase-2-benchmark-hardening-and-epic-audit`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear in `openspec list --json` with `isPlanningComplete: false`

## 2. Phase Planning and Execution Tracking

- [x] 2.1 Plan and execute `epic-1-token-efficiency-wave-4-phase-1-handoff-and-verifier-contracts` via `apply-wave` (Depends on: Waves 2 and 3 applied; update `skills/apply-wave/SKILL.md` Steps 1 & 2 with the inline-vs-path context boundary, concise 5-field Step 1 return schema, asymmetric `VERDICT: PASS` vs. `[GAP-k]` `VERDICT: FAIL` verifier schemas, and lean retry-loop hygiene preserving fresh full-suite re-verification; sync `wave-execution-autonomy` spec delta; verify `python3 tests/token_benchmark.py --check`, `python3 -m unittest discover -s tests -v`, `python3 skills/apply-wave/scripts/test_decisions.py`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` pass)
- [x] 2.2 Plan and execute `epic-1-token-efficiency-wave-4-phase-2-benchmark-hardening-and-epic-audit` via `apply-wave` (Depends on: `epic-1-token-efficiency-wave-4-phase-1-handoff-and-verifier-contracts`; update `tests/token_benchmark.py` simulated PASS/FAIL payloads with additive `pass_to_fail_ratio` and Wave 4 structural anchors, add Surface 3 asymmetry and negative mutation tests in `tests/test_token_benchmark.py`, deliberately refresh `docs/benchmarks/token-baseline.json` via `--write-baseline`, append Wave 4 + final full-epic Wave 1 -> Wave 4 before/after audit to `docs/benchmarks/token-audit.md`, and verify all benchmark, `unittest`, and multi-harness plugin checks pass)

## Workflow follow-up

- Execute generated Wave 4 phases sequentially (`phase-1` then `phase-2`) via `apply-wave` once Waves 2 and 3 are applied.
- Once both phases (`2.1` and `2.2`) are checked off, run `openspec validate epic-1-token-efficiency-wave-4-handoff-and-verifier-slim --strict`, sync `wave-execution-autonomy` to `openspec/specs/`, archive `epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`, and run `python3 skills/apply-wave/scripts/decisions.py sync --change epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`.
