# Tasks

## 1. Subagents Schema, Layer-Aware Path Safety, and Additive Resolution

- [x] 1.1 Extend `skills/apply-flow/scripts/flow_config.py` schema constants, `validate_config_layer`, `render_config_yaml`, and `render_default_yaml` for optional `subagents.<role>.{instructions,files}` (`all`, `implementer`, `doc_writer`, `verifier`), enforcing canonical role/subkey checks, non-empty instruction strings, layer-aware file path safety (project repo-relative; global relative to global config dir or `~/...`), and backward-compatible default YAML round-trip; verify with `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_flow_config.py' -v`
- [x] 1.2 Implement `resolve_subagent_file_path`, strict file existence checks on `validate --strict` (`--all` and `--path`) and `resolve`, and additive role resolution (`global all -> project all -> global <role> -> project <role>` with exact deduplication and per-entry attribution) in `skills/apply-flow/scripts/flow_config.py`; verify with unit tests in `test_flow_config.py`

## 2. CLI Surface (`show`, `resolve`, `set`, `unset`, `validate`) and Comprehensive Tests

- [x] 2.1 Update `cmd_show`, `cmd_resolve` (adding `--role implementer|doc_writer|verifier`), `cmd_set` (multi-value `values` + `--append`/`--remove` with empty-container pruning), `cmd_unset` (`subagents.*` key/section pruning and empty sparse-file deletion), and `cmd_validate` in `skills/apply-flow/scripts/flow_config.py`; verify CLI behavior via `python3 skills/apply-flow/scripts/flow_config.py --help` and subprocess tests
- [x] 2.2 Add comprehensive unit and CLI subprocess tests in `skills/apply-flow/scripts/test_flow_config.py` covering canonical role/subkey validation, global vs. project path safety and traversal rejection, strict missing-file errors on `validate --strict` and `resolve`, additive merge order and deduplication, `resolve --role`, `set --append`/`--remove`, `unset` pruning/deletion, `show --layers`, and backward compatibility; verify `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v` passes cleanly
