# Proposal

## Why

Even after `decisions.py` gains compact formatting and `add --validate` in Phase 1, `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` still instruct agents to run 4–6 redundant CLI calls per `apply-wave` phase and 5–8 redundant calls per `plan-waves` tier—including verbose `openspec status --json` (1,185 tok vs. 146 tok plain), `openspec list --json` (579 tok vs. 177 tok plain), per-child `openspec status --json` loops (~3.5–4.6K tok/tier), and duplicate pre-`sync` / pre-`--all` `decisions.py validate` calls. Phase 2 trims those provably redundant calls while preserving 100% of mandatory safety boundaries and refreshes the benchmark baseline and audit report.

## What Changes

- `skills/apply-wave/SKILL.md`:
  - Replace post-`add` `decisions.py validate` subprocesses (Step 0 and Step 4) with `decisions.py add ... --validate`.
  - Switch `openspec status --change <phase> --json` and `openspec list --json` to plain `openspec status --change <phase>` and `openspec list`, and use `openspec validate --specs --strict --report findings` in Step 3.
  - Make Step 1 `openspec validate` conditional on edits to `proposal.md`/`specs/`/`design.md`, and rely on `add --validate` + immediate independent Step 2 strict validation instead of a duplicate end-of-Step-1 `decisions.py validate`.
  - Preserve 100% of mandatory safety boundaries (Step 2 independent `decisions.py validate --change <phase> --strict`, Step 3 `decisions.py validate --all --strict`, `openspec validate --specs --strict`, `openspec validate --archived`, and post-mutation checks).
- `skills/plan-waves/SKILL.md`:
  - Switch `openspec status --change <wave> --json` and `openspec list --json` (including Tier 1/2 `tasks.md` templates) to plain `openspec status` / `openspec list`, and drop redundant per-child `openspec status --json` loops and post-planning `openspec status --json`.
  - Drop provably redundant `decisions.py validate --change <epic>` before `sync`, drop `decisions.py validate --change <completed>` right before `--all --strict`, make `openspec validate --specs --strict --report findings` conditional on epic archive, skip unchanged-state `openspec validate <epic>` when only checkboxes changed, and use `decisions.py add ... --validate` after Commit Plan approval.
- `docs/benchmarks/token-baseline.json` & `docs/benchmarks/token-audit.md` (and any needed Surface 2 benchmark/test updates):
  - Verify `python3 tests/token_benchmark.py --check` passes cleanly (all Effectiveness-First anchors green, ~49% Surface 2 output reduction and reduced static lifecycle refs), deliberately refresh `docs/benchmarks/token-baseline.json` via `--write-baseline`, and append Wave 3 before/after metrics to `docs/benchmarks/token-audit.md`.
- Sync `wave-execution-autonomy` spec delta codifying unchanged-state validation and CLI output pruning.

## Capabilities

### New Capabilities

<!-- None. -->

### Modified Capabilities

- `wave-execution-autonomy`: Refines workflow validation and OpenSpec status/list call-sites across `apply-wave` and `plan-waves` to eliminate unchanged-state churn while preserving every mandatory safety boundary.

## Impact

- **Parent wave:** `openspec/changes/epic-1-token-efficiency-wave-3-cli-and-validation-trim/`
- **Depends on:** `epic-1-token-efficiency-wave-3-phase-1-decisions-cli-compact-modes` *(and coordinate cleanly after Wave 2 on `SKILL.md` and `docs/benchmarks/token-baseline.json`)*
- **Consumed by:** `epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`
- **Files touched at apply time:** `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, `docs/benchmarks/token-baseline.json`, `docs/benchmarks/token-audit.md` (plus `tests/token_benchmark.py` / `tests/test_token_benchmark.py` only if Surface 2 reporting/assertions need adjustment)
