# Design

## Context

See `proposal.md` for motivation and parent wave `openspec/changes/epic-1-token-efficiency-wave-3-cli-and-validation-trim/design.md` (`D-002`, `D-003`, `D-004`, `D-005`) for settled Wave 3 architectural contracts.

Current Wave 2 baseline Surface 2 metrics (`docs/benchmarks/token-baseline.json`):
- Synthetic `decisions.py` `summary --markdown` + `list` (`N = 5, 20, 50`): **28,528 bytes / 9,241 `est_tokens`**.
- `tests/test_token_benchmark.py` asserts strict byte monotonicity (`bytes(N=5) < bytes(N=20) < bytes(N=50)`) on both default `summary --markdown` and `list`.
- `skills/apply-wave/scripts/test_decisions.py` asserts on `--json` for CRUD, promote, sync, and validate, and on Markdown text for `summary` empty state and `N=1` unattended digest.

## Goals / Non-Goals

**Goals:**
- Reduce Surface 2 synthetic `decisions.py` output by ~45–55% (`9,241 -> ~4,300–4,900 est_tokens`) while maintaining strict byte monotonicity across `N = 5, 20, 50` and full rationale readability for `N <= 10`.
- Implement hybrid auto-compact (`N > 10`) `summary --markdown`, single-scope deduplicated `list`, `--compact`, `--full`, `--limit <K>`, `--active-only`, `add --validate`, `summary --validate`, and concise repo-relative non-JSON mutation outputs (`add`, `update`, `delete`, 1-line `promote`, 1-line `sync`).
- Keep `--json` schemas and absolute paths 100% backward-compatible and `validate` failure diagnostics completely untruncated.
- Expand `skills/apply-wave/scripts/test_decisions.py` with comprehensive tests for every new mode, flag, mutual-exclusion constraint, validation failure path, and repo-relative output.

**Non-Goals:**
- Editing `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, `docs/benchmarks/token-baseline.json`, or `docs/benchmarks/token-audit.md` (Phase 2 scope).
- Adding external dependencies (Python 3 stdlib only).
- Adding batch JSON-stdin multi-decision `add`.

## Decisions

1. **Hybrid Auto-Compact `summary --markdown` (`N > 10`) & Explicit Controls**
   - *Choice:*
     - Define `AUTO_COMPACT_THRESHOLD = 10`.
     - Add mutually exclusive `--compact` / `--full` flags, `--limit <K>` (validating `K >= 1`), `--active-only` (mutually exclusive with `--status`), and `--validate` to `summary`.
     - When `N <= 10` (and `--compact` is not passed) or when `--full` is passed: emit a tight 1-line bullet per decision containing ID, stage, mode/actor (omitting mode when `--mode` already filters; showing status tag only if non-active), title, full `choice`, and full `why`.
     - When `N > 10` (and `--full` is not passed) or when `--compact` is passed: include `compact; pass --full for rationale` in the scope header and emit 1-line bullets (`- D-001 (stage) Title: Choice`, with scope prefix only on multi-scope queries and status tag only if non-active).
     - When `--limit <K>` truncates `len(filtered) > K`: render the first `K` records and append a 1-line truncation footer showing how many decisions were omitted.
   - *Rationale:* Preserves full Step 4 digest rationales for normal phases (`N <= 10`), eliminates context saturation for large scopes (`N=20, 50`), and preserves strict `N=5 < N=20 < N=50` monotonicity.

2. **Single-Scope Deduplicated `list` & Controls**
   - *Choice:*
     - Add `--compact`, `--limit <K>` (`K >= 1`), and `--active-only` (mutually exclusive with `--status`) to `list`.
     - For single-scope queries (`--change`, `--session`, or `--general`): print `Scope: \`<scope>\` (<N>)` once followed by compact pipe rows (`ID | stage | mode/actor | title`, tagging `[superseded]`/`[reverted]` only when non-active).
     - For multi-scope queries (`--all` or implicit all): retain per-row scope prefix (`scope | ID | stage | mode/actor | title`).
     - In `--compact` mode: emit `ID (stage) Title` (with scope prefix on multi-scope queries and non-active status tag when applicable).
   - *Rationale:* Eliminates repeated Markdown table borders and repeated scope identifiers on every row while keeping multi-scope queries unambiguous.

3. **Concise Repo-Relative Non-JSON Mutation Output**
   - *Choice:* Add `format_display_path(path: Path, openspec_dir: Path) -> str` returning repo-relative POSIX paths (relative to `openspec_dir.parent`) when possible, falling back to `str(path)`. Use it in default non-JSON stdout for `add`, `update`, `delete`, 1-line `promote` (`Promoted N decision(s) <from> -> <to> (D-001->D-002, ...)`), and 1-line `sync` (`Synced '<change>' -> <rel_dest> (copied=..., updated=..., unchanged=..., total=...).`). Keep all `--json` paths absolute and `validate` diagnostics untouched.
   - *Rationale:* Cuts mutation stdout verbosity cleanly with zero risk to `--json` consumers or error diagnostics.

4. **Composable In-Process `--validate` on `add` and `summary`**
   - *Choice:*
     - `add --validate`: immediately run `validate_scope_directory(scope, strict=True)` after writing decision + `INDEX.md`. On pass, append `[valid]` to text output and add `"validated": True` to JSON payload. On failure, emit full violations and return exit code `1`.
     - `summary --validate`: run `validate_scope_directory(scope, strict=True)` across every resolved scope before printing. On any violation, emit full violations and return exit code `1`.
   - *Rationale:* Eliminates separate post-`add` and pre-`summary` subprocess calls in Phase 2 while enforcing identical strict validation rules.

## Risks / Trade-offs

- **Default `summary` format change breaking existing Markdown assertions** -> Mitigated by preserving empty-state strings, heading titles (`## Unattended Decisions Digest` / `## Decisions Summary`), and every field (`ID`, title, choice, rationale) for `N <= 10`, verified via `test_decisions.py` and `test_token_benchmark.py`.
- **`--limit` validation edge cases (`<= 0`)** -> Mitigated by validating `limit >= 1` and raising a clean `DecisionError` with non-zero exit code.
