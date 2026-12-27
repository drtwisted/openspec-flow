# flow-config-and-user-manual Specification

## Purpose

Defines the layered `flow-config.yaml` schema and zero-dependency Python 3 `skills/apply-flow/scripts/flow_config.py` CLI, greenfield/brownfield first-run User's Manual template adoption, per-topic manual synchronization, and internal-only skip filtering for `apply-flow`.

## Requirements

### Requirement: Layered Six-Field Flow-Config Schema and Precedence
`skills/apply-flow/scripts/flow_config.py` SHALL manage layered `flow-config.yaml` (`version: 1`) with a 6-field `docs:` section (`capture: ask`, `manual_dir: docs/manual`, `template_path: openspec/docs-template.md`, `index_file: INDEX.md`, `exclude_internal: true`, `writer_band: routine`) using Python 3 standard library modules only, resolving `built-in defaults < ~/.config/openspec-flow/flow-config.yaml < sparse openspec/flow-config.yaml < explicit session override`.

#### Scenario: Sparse project override inherits unspecified fields from global and defaults
- **WHEN** `~/.config/openspec-flow/flow-config.yaml` sets `docs.capture: implicit` and `openspec/flow-config.yaml` overrides only `docs.manual_dir: docs/guide`
- **THEN** `flow_config.py show --layers --json` attributes `docs.manual_dir` to `project`, `docs.capture` to `global`, and remaining `docs:` fields to `default`

#### Scenario: Session override supersedes global and project capture mode without mutating disk
- **WHEN** `flow_config.py resolve --override-capture off --json` runs against a project configured with `docs.capture: implicit`
- **THEN** `resolve` returns `capture: off` with `capture_source: session` and leaves all YAML files on disk unchanged

### Requirement: Structured Zero-Dependency Flow-Config CLI and Validation
`skills/apply-flow/scripts/flow_config.py` SHALL expose global `--openspec-dir` and `--json` flags with subcommands `show [--layers]`, `resolve [--override-capture implicit|ask|off]`, `init --global|--project [--force] [--dry-run]`, `set --global|--project <key> <value> [--dry-run]`, `unset --global|--project <key> [--dry-run]`, `reset --global|--project [--delete] [--dry-run]`, `validate [--path <file> | --all] [--strict]`, and `detect-docs [--write-template <path>]`.

#### Scenario: Invalid capture mode, writer band, or path traversal fails before writing
- **WHEN** `flow_config.py set --project docs.capture invalid` or `set --project docs.writer_band verifier` or `set --project docs.manual_dir ../outside` runs
- **THEN** `flow_config.py` exits non-zero with an actionable diagnostic and leaves all YAML files untouched

#### Scenario: Unsetting last project override deletes empty sparse flow-config cleanly
- **WHEN** `flow_config.py unset --project docs.manual_dir` removes the final override key in `openspec/flow-config.yaml`
- **THEN** `flow_config.py` deletes `openspec/flow-config.yaml` cleanly so the repository reverts to global/default inheritance

### Requirement: Greenfield and Brownfield User's Manual Template Discovery
`flow_config.py detect-docs` SHALL inspect a repository for existing user-facing documentation (`docs/` excluding `docs/benchmarks/`, `documentation/`, `manual/`, `wiki/`, `mkdocs.yml`, `docusaurus.config.*`, `.vitepress`, `book.toml`, `README.md`) to propose an inferred brownfield layout or default to a greenfield `docs/manual/` + `INDEX.md` + 6-section topic starter template (`Overview`, `Usage`, `Configuration`, `Examples`, `Troubleshooting`, `See Also`) confirmed in one native picker turn.

#### Scenario: Brownfield repository proposes inferred docs layout while ignoring benchmarks
- **WHEN** `flow_config.py detect-docs --json` runs in a repository containing `docs/benchmarks/token-baseline.json` and `docs/guide/getting-started.md`
- **THEN** it classifies the repository as `brownfield`, ignores `docs/benchmarks/`, infers `manual_dir: docs/guide`, and renders a proposed template preview without writing files until confirmed

#### Scenario: Greenfield repository proposes default docs/manual starter template
- **WHEN** `flow_config.py detect-docs --json` runs in a repository with no existing manual directories (only `README.md` or empty `docs/benchmarks/`)
- **THEN** it classifies the repository as `greenfield`, recommends `manual_dir: docs/manual` + `index_file: INDEX.md` + `template_path: openspec/docs-template.md`, and provides the 6-section starter template
