# Tasks

## 1. Wave 2 Phase Handoff Scaffolding

- [x] 1.1 Scaffold proposal-only Tier 3 phase handoffs (`epic-1-token-efficiency-wave-2-phase-1-skill-prompt-compaction` and `epic-1-token-efficiency-wave-2-phase-2-gate-non-echo-and-baseline-refresh`) containing only `.openspec.yaml` and `proposal.md`, and verify both appear in `openspec list --json` with `isPlanningComplete: false`

## 2. Phase Planning and Execution Tracking

- [x] 2.1 Plan and execute `epic-1-token-efficiency-wave-2-phase-1-skill-prompt-compaction` via `apply-wave` (single-file deduplication of `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` keeping Sibling Skill Synchronization atomic, triaging Rationalizations/Red Flags, centralizing `$DECISIONS_CLI add` syntax, and ensuring `plan-waves` Commit Plan step matches the approval anchor; verify `python3 tests/token_benchmark.py --check` passes against Wave 1 baseline with reduced Surface 1 tokens, `python3 -m unittest discover -s tests -v`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` all pass)
- [ ] 2.2 Plan and execute `epic-1-token-efficiency-wave-2-phase-2-gate-non-echo-and-baseline-refresh` via `apply-wave` (Depends on: `epic-1-token-efficiency-wave-2-phase-1-skill-prompt-compaction`; add post-alignment/post-confirmation no-reprint rules to the 3 uncovered interactive gates, harden `tests/token_benchmark.py` invariants & update `tests/test_token_benchmark.py` with mutation tests, sync `wave-execution-autonomy` spec delta, refresh `docs/benchmarks/token-baseline.json` via `--write-baseline`, document Wave 2 before/after metrics in `docs/benchmarks/token-audit.md`, and verify full plugin, benchmark, and `unittest` suites pass)

## Workflow follow-up

- Execute generated Wave 2 phases sequentially (`phase-1` then `phase-2`) via `apply-wave`.
- Once both phases (`2.1` and `2.2`) are checked off, run `openspec validate epic-1-token-efficiency-wave-2-skill-prompt-compaction --strict`, sync `wave-execution-autonomy` to `openspec/specs/`, archive `epic-1-token-efficiency-wave-2-skill-prompt-compaction`, and run `python3 skills/apply-wave/scripts/decisions.py sync --change epic-1-token-efficiency-wave-2-skill-prompt-compaction`.
