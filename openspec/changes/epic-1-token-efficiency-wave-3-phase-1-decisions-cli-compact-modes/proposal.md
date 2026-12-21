# Proposal

## Why

Wave 1 measured `skills/apply-wave/scripts/decisions.py` `summary --markdown` and `list` outputs at `9,241 est_tokens` across synthetic `N = 5, 20, 50` fixtures (scaling at ~85.8 est_tokens per decision in `summary` and repeating full scope strings on every `list` row), while mutation subcommands print full absolute filesystem paths and separate post-`add` `decisions.py validate` subprocesses add redundant round-trips. Phase 1 delivers compact, high-signal default formatting and composable in-process validation flags in `decisions.py` with zero `SKILL.md` edits—remaining 100% backward-compatible on `--json` and conflict-free with Wave 2.

## What Changes

- `skills/apply-wave/scripts/decisions.py` (Python 3 stdlib only):
  - **`summary --markdown` hybrid auto-compact (`N > 10`):** Render tight 1-line Markdown bullets retaining ID, stage, mode/actor (omitting mode when `--mode` filters), title, full `choice`, and full `why` for `N <= 10`; auto-switch to compact 1-line bullets (`- D-001 (stage) Title: Choice` with header note `compact; pass --full for rationale`) when `N > 10` unless `--full` is passed. Add `--compact`, `--full` (mutually exclusive), `--limit <K>` (optional cap with truncation footer), `--active-only` (mutually exclusive with `--status`), and `--validate` (in-process strict pre-validation).
  - **`list` single-scope deduplication & compact mode:** Emit `Scope: \`<scope>\` (<N>)` once above compact pipe rows (`ID | stage | mode/actor | title`, tagging status only if non-active) on single-scope queries; retain scope prefix on multi-scope `--all`. Add `--compact`, `--limit <K>`, and `--active-only`.
  - **`add --validate`:** Run strict in-process scope validation immediately after atomic write (`[valid]` suffix in text, `"validated": true` in JSON; exit non-zero reporting all violations on failure).
  - **Concise repo-relative mutation text:** Emit repo-relative `openspec/...` paths in default non-JSON text for `add`, `update`, `delete`, 1-line `promote` (-72.9%), and 1-line `sync` (-44.2%); leave `validate` diagnostics and `--json` absolute file paths 100% unchanged.
- `skills/apply-wave/scripts/test_decisions.py`:
  - Add thorough unit tests covering `N <= 10` vs. `N > 10` auto-compact transition, `--compact`, `--full`, `--limit`, `--active-only`, `add --validate` (pass & violation failure), `summary --validate`, single-scope vs. `--all` `list`, concise repo-relative text outputs, and backward-compatible `--json`.
- Sync `openspec-decision-tracking` spec delta codifying the new compact formatting and composable validation flags.

## Capabilities

### New Capabilities

<!-- None. -->

### Modified Capabilities

- `openspec-decision-tracking`: Adds hybrid auto-compact `summary`, deduplicated `list`, concise repo-relative mutation text, and opt-in `--compact`, `--full`, `--limit`, `--active-only`, and `--validate` flags while preserving `--json` compatibility and strict validation semantics.

## Impact

- **Parent wave:** `openspec/changes/epic-1-token-efficiency-wave-3-cli-and-validation-trim/`
- **Depends on:** None (Wave 1 is archived; zero overlap with Wave 2 `SKILL.md` files)
- **Consumed by:** `epic-1-token-efficiency-wave-3-phase-2-validation-churn-trim-and-baseline-refresh`
- **Files touched at apply time:** `skills/apply-wave/scripts/decisions.py`, `skills/apply-wave/scripts/test_decisions.py`
