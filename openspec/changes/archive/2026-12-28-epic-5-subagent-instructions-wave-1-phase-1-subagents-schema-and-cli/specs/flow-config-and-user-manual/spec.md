# flow-config-and-user-manual Specification Delta

## MODIFIED Requirements

### Requirement: Structured Zero-Dependency Flow-Config CLI and Validation
`skills/apply-flow/scripts/flow_config.py` SHALL expose global `--openspec-dir`, `--global-path`, and `--json` flags with subcommands `show [--layers]`, `resolve [--override-capture ...] [--role implementer|doc_writer|verifier]`, `init`, `set <key> <value...> [--append|--remove]`, `unset <key>`, `reset [--delete]`, `validate [--path <file>|--all] [--strict]`, and `detect-docs [--write-template <path>]`, supporting `--global`/`--project` and `--dry-run`.

#### Scenario: Invalid capture mode, writer band, or path traversal fails before writing
- **WHEN** `flow_config.py set --project docs.capture invalid` or `set --project docs.writer_band verifier` or `set --project docs.manual_dir ../outside` runs
- **THEN** `flow_config.py` exits non-zero with an actionable diagnostic and leaves all YAML files untouched

#### Scenario: Unsetting last project override deletes empty sparse flow-config cleanly
- **WHEN** `flow_config.py unset --project docs.manual_dir` (or unsetting the final `subagents.*` key) removes the last override key in `openspec/flow-config.yaml`
- **THEN** `flow_config.py` deletes `openspec/flow-config.yaml` cleanly so the repository reverts to global/default inheritance

#### Scenario: List mutations append and remove role instructions without corrupting sibling keys
- **WHEN** `flow_config.py set --project subagents.verifier.instructions "Check CLI exit codes" --append` runs followed by `--remove` of the same item
- **THEN** `--append` writes the sparse project entry without altering `docs:` or global layers, and `--remove` prunes empty parent containers cleanly

## ADDED Requirements

### Requirement: Canonical Subagent Role Instructions Schema and Additive Layering
`flow-config.yaml` (`version: 1`) SHALL support an optional top-level `subagents:` mapping keyed strictly by canonical roles (`all`, `implementer`, `doc_writer`, `verifier`), where each role accepts optional `instructions` (list of non-empty strings) and `files` (list of path strings). Resolving any dispatchable role (`implementer`, `doc_writer`, `verifier`) SHALL compose entries additively in deterministic order: global `all`, project `all`, global `<role>`, then project `<role>`.

#### Scenario: Sparse project role instructions append after global shared and role-specific entries
- **WHEN** global `flow-config.yaml` defines `subagents.all.instructions: ["Global rule"]` and `subagents.implementer.instructions: ["Global impl"]`, and project `openspec/flow-config.yaml` defines `subagents.all.instructions: ["Project rule"]` and `subagents.implementer.instructions: ["Project impl"]`
- **THEN** `flow_config.py resolve --role implementer --json` returns `["Global rule", "Project rule", "Global impl", "Project impl"]` in order with per-entry layer and role attribution

#### Scenario: Unknown role key or subkey fails strict validation with file and line diagnostics
- **WHEN** a `flow-config.yaml` file defines `subagents.reviewer.instructions` or `subagents.verifier.prompt`
- **THEN** `flow_config.py validate --strict` exits non-zero with a `file:line` diagnostic naming the allowed canonical roles (`all`, `implementer`, `doc_writer`, `verifier`) or subkeys (`instructions`, `files`)

### Requirement: Subagent Instruction File Path Safety and Strict Existence Validation
Project `subagents.<role>.files` entries SHALL be strictly repo-relative paths without traversal (`..`, `.`), leading `/`, backslashes, or drive prefixes; global entries SHALL be safe paths relative to the global config directory or home-relative (`~/...`) without traversal. Missing referenced files SHALL fail `validate --strict` and `resolve` with an actionable error.

#### Scenario: Valid global and project instruction file references resolve cleanly
- **WHEN** global `flow-config.yaml` references a file relative to `~/.config/openspec-flow/` or `~/...` that exists and project `openspec/flow-config.yaml` references an existing repo-relative file such as `openspec/instructions/verifier.md`
- **THEN** `flow_config.py validate --all --strict` and `flow_config.py resolve --role verifier --json` succeed and return both the configured raw paths and resolved absolute paths in additive order

#### Scenario: Path traversal or missing referenced file fails strict validation and resolution
- **WHEN** project `openspec/flow-config.yaml` references `../outside.md` or a non-existent `openspec/instructions/missing.md`
- **THEN** `flow_config.py validate --all --strict` and `flow_config.py resolve --json` exit non-zero reporting the invalid or missing file path without mutating disk
