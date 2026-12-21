# Spec Delta

## ADDED Requirements

### Requirement: Compact and Auto-Compact CLI Formatting
The `decisions.py` CLI SHALL render compact, high-signal default text outputs across `summary --markdown`, `list`, and mutation subcommands while preserving full machine-readable `--json` schemas and strict output monotonicity across decision counts.

#### Scenario: Summary auto-compacts above 10 decisions while retaining full rationale for 10 or fewer
- **WHEN** `summary --markdown` renders `N <= 10` decisions without `--compact`
- **THEN** it emits one concise Markdown bullet per decision containing ID, stage, title, choice, and rationale; when `N > 10` (and `--full` is not passed), it automatically switches to compact 1-line bullets (`ID`, `stage`, `title`, `choice`) with a header note directing users to `--full` for rationales

#### Scenario: Explicit compact, full, limit, and active-only controls govern summary and list output
- **WHEN** a user passes `--compact`, `--full` (mutually exclusive with `--compact` on `summary`), `--limit <K>`, or `--active-only` (mutually exclusive with `--status`) to `summary` or `list`
- **THEN** the CLI honors the requested verbosity, item cap (emitting a truncation footer when items are omitted), or active-only filter while keeping `--json` output backward-compatible

#### Scenario: Single-scope list deduplicates scope headers and mutation outputs use repo-relative paths
- **WHEN** `list` runs against a single scope or `add`, `update`, `delete`, `promote`, or `sync` runs without `--json`
- **THEN** `list` prints the scope header once above compact pipe-delimited rows (retaining per-row scope only on multi-scope `--all`), mutation commands print concise repo-relative `openspec/...` paths (1-line summaries for `promote` and `sync`), and `--json` continues returning full absolute paths

### Requirement: Composable In-Process Validation Flags
The `decisions.py` CLI SHALL support optional `--validate` flags on `add` and `summary` that execute strict in-process scope validation in a single tool call without changing default behavior when omitted.

#### Scenario: Adding a decision with inline strict validation
- **WHEN** `add ... --validate` succeeds
- **THEN** the utility writes the decision atomically, immediately validates the target scope strictly in-process, appends `[valid]` to text output (and `"validated": true` in `--json`), and exits non-zero reporting all violations if validation fails

#### Scenario: Rendering a summary with inline strict pre-validation
- **WHEN** `summary ... --validate` is invoked
- **THEN** the utility strictly validates the target scope(s) before printing the summary and exits non-zero with full violation details if any scope is invalid
