# Tasks

## 1. Zero-Dependency `flow_config.py` CLI & Unit Tests

- [x] 1.1 Implement self-contained stdlib YAML parser/serializer (with `file:line` diagnostics), schema defaults (`version: 1`, 6-field `docs:` section), layered merge & field provenance (`default`, `global`, `project`), strict schema/path-traversal/band validator, and atomic file helpers in `skills/apply-flow/scripts/flow_config.py`.
- [x] 1.2 Implement `show [--layers]`, `resolve [--override-capture implicit|ask|off]`, and `validate [--path <file> | --all] [--strict]` with global `--openspec-dir` and `--json` support.
- [x] 1.3 Implement mutating commands `init --global|--project [--force] [--dry-run]`, `set --global|--project <key> <value> [--dry-run]`, `unset --global|--project <key> [--dry-run]` (deleting empty sparse `openspec/flow-config.yaml` cleanly), and `reset --global|--project [--delete] [--dry-run]`.
- [x] 1.4 Implement `detect-docs [--write-template <path>]` classifying brownfield vs. greenfield repos (ignoring `docs/benchmarks/`), inferring brownfield `manual_dir`/`index_file`/headings, and rendering the deterministic 6-section greenfield starter template (`Overview`, `Usage`, `Configuration`, `Examples`, `Troubleshooting`, `See Also`).
- [x] 1.5 Write comprehensive unit and CLI subprocess tests in `skills/apply-flow/scripts/test_flow_config.py` covering layered precedence, `--layers` attribution, `--override-capture` non-mutation, `--dry-run`, `set`/`unset`/`reset` sparse cleanup, invalid capture/band/path-traversal rejection, brownfield vs. greenfield `detect-docs` (including ignoring `docs/benchmarks/`), and verify `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v` exits 0 cleanly.
