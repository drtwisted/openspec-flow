# Tasks

## 1. Compact CLI Output & Composable Validation Flags

- [x] 1.1 Update `skills/apply-wave/scripts/decisions.py` with hybrid auto-compact (`N > 10`) `summary --markdown` (tight 1-line full-rationale bullets for `N <= 10`, compact 1-line bullets with `compact; pass --full for rationale` header for `N > 10`), single-scope deduplicated `list` (retaining per-row scope on `--all`), `--compact`, `--full` (mutually exclusive with `--compact` on `summary`), `--limit <K>` (with `K >= 1` validation and truncation footer), `--active-only` (mutually exclusive with `--status`), `add --validate` (`[valid]` text / `"validated": true` JSON / non-zero with full violations on failure), `summary --validate` (in-process strict pre-validation), and concise repo-relative non-JSON mutation outputs (`add`, `update`, `delete`, 1-line `promote`, 1-line `sync`) while preserving backward-compatible `--json` schemas and untouched `validate` diagnostics; verify `python3 tests/token_benchmark.py --check` passes with ~45–55% Surface 2 synthetic token reduction
- [x] 1.2 Expand `skills/apply-wave/scripts/test_decisions.py` with comprehensive unit tests covering `N <= 10` vs. `N > 10` auto-compact transition, `--compact`, `--full`, `--limit` (including invalid `<= 0` and truncation footer), `--active-only` (including mutual exclusion with `--status`), `add --validate` (pass + violation failure), `summary --validate` (pass + violation failure), single-scope vs. `--all` `list` formatting, concise repo-relative non-JSON mutation outputs (`add`, `update`, `delete`, `promote`, `sync`), and backward-compatible `--json` outputs; verify `python3 skills/apply-wave/scripts/test_decisions.py` passes cleanly

## 2. Integrated Verification

- [x] 2.1 Run full verification suite confirming zero `SKILL.md` or `docs/benchmarks/` edits in Phase 1 and exit 0 on all checks: `python3 skills/apply-wave/scripts/test_decisions.py`, `python3 -m unittest discover -s tests -v`, `python3 tests/token_benchmark.py --check`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, `openspec validate epic-1-token-efficiency-wave-3-phase-1-decisions-cli-compact-modes --strict`, and `python3 skills/apply-wave/scripts/decisions.py validate --change epic-1-token-efficiency-wave-3-phase-1-decisions-cli-compact-modes --strict`

## Workflow follow-up

- Run Step 2 independent verification on `epic-1-token-efficiency-wave-3-phase-1-decisions-cli-compact-modes`.
- After `VERDICT: PASS`, sync `openspec-decision-tracking`, archive Phase 1, sync decisions, tick task 2.1 in `epic-1-token-efficiency-wave-3-cli-and-validation-trim/tasks.md`, and complete Step 4 Commit Plan gate.
