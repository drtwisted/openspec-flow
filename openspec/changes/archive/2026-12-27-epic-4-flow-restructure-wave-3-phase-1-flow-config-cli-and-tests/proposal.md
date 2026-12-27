# Proposal

## Why

The `apply-flow` Step 2 User's Manual synchronization workflow requires a deterministic, self-contained zero-dependency Python 3 CLI (`skills/apply-flow/scripts/flow_config.py`) to resolve layered `flow-config.yaml` settings (`default: ask < global < sparse project < session override`), validate inputs strictly, and detect brownfield vs. greenfield documentation layouts cleanly before integrating Step 2 into `apply-flow`.

## What Changes

- Implement self-contained zero-dependency Python 3 CLI `skills/apply-flow/scripts/flow_config.py` per Wave 3 design decisions D1–D4:
  - Layered `flow-config.yaml` (`version: 1`) with 6-field `docs:` schema (`capture: ask|implicit|off`, `manual_dir: docs/manual`, `template_path: openspec/docs-template.md`, `index_file: INDEX.md`, `exclude_internal: true`, `writer_band: routine`).
  - Global `--openspec-dir` and `--json` flags with subcommands `show [--layers]`, `resolve [--override-capture implicit|ask|off]`, `init --global|--project [--force] [--dry-run]`, `set --global|--project <key> <value> [--dry-run]`, `unset --global|--project <key> [--dry-run]`, `reset --global|--project [--delete] [--dry-run]`, `validate [--path <file> | --all] [--strict]`, and `detect-docs [--write-template <path>]`.
  - Reject invalid capture modes, invalid writer bands (`verifier`/`ceiling` disallowed), absolute or `..` traversal paths, and unknown keys before writing; delete empty sparse `openspec/flow-config.yaml` cleanly on `unset`; detect brownfield docs while ignoring `docs/benchmarks/`.
- Implement comprehensive stdlib unit and CLI subprocess tests in `skills/apply-flow/scripts/test_flow_config.py`.
- Verify `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v` exits 0 cleanly.

## Capabilities

### New Capabilities

- `flow-config-and-user-manual`: Layered 6-field `flow-config.yaml` schema, zero-dependency `flow_config.py` CLI (`show`, `resolve`, `init`, `set`, `unset`, `reset`, `validate`, `detect-docs`), path/schema validation, and brownfield/greenfield starter template discovery.

### Modified Capabilities

<!-- None -->

## Impact

- **Parent Wave:** `openspec/changes/epic-4-flow-restructure-wave-3-user-manual-docs/`
- **Depends on:** None
- **Consumed by:** `epic-4-flow-restructure-wave-3-phase-2-apply-flow-user-manual-step`, `epic-4-flow-restructure-wave-3-phase-3-benchmarks-and-plugin-sync`
- **Concrete targets:** `skills/apply-flow/scripts/flow_config.py`, `skills/apply-flow/scripts/test_flow_config.py`.
