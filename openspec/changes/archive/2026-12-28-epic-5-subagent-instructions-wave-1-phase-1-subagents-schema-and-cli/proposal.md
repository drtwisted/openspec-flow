# Proposal

## Why

`skills/apply-flow/scripts/flow_config.py` currently supports only `docs:` settings in `flow-config.yaml`. Phase 1 implements the canonical `subagents.<role>.{instructions,files}` schema extension, layer-aware file path safety and strict existence checks, additive global-to-project composition, and `model_policy.py`-aligned CLI commands (`show`, `resolve`, `set`, `unset`, `validate`) with full unit and CLI subprocess test coverage.

## What Changes

- Extend `skills/apply-flow/scripts/flow_config.py` (Python 3 stdlib only):
  - Add optional top-level `subagents:` schema (`ALLOWED_TOP_KEYS = {"version", "docs", "subagents"}`) restricted to canonical roles (`all`, `implementer`, `doc_writer`, `verifier`) and subkeys (`instructions`: non-empty string list, `files`: safe path string list), rejecting unknown roles/subkeys and invalid values with `file:line` diagnostics.
  - Implement layer-aware file path validation and resolution: project `openspec/flow-config.yaml` paths strictly repo-relative (no `..`, `.`, leading `/`, backslashes, or drive prefixes); global `~/.config/openspec-flow/flow-config.yaml` paths relative to the global config dir or `~/...` (no traversal); fail `validate --strict` and `resolve` when any referenced file is missing (`!is_file()`).
  - Implement deterministic additive composition per dispatchable role (`implementer`, `doc_writer`, `verifier`): `global all` -> `project all` -> `global <role>` -> `project <role>`, deduplicating exact repeats while preserving first-seen order and per-entry layer/role provenance.
  - Extend `render_config_yaml` / `render_default_yaml` (backward-compatible `DEFAULT_CONFIG` + commented `subagents:` examples), `show [--layers]`, `resolve [--override-capture ...] [--role implementer|doc_writer|verifier]`, `set --global|--project <key> <value...> [--append|--remove] [--dry-run]`, and `unset --global|--project <key> [--dry-run]` (pruning empty parents and deleting empty sparse project files).
- Extend `skills/apply-flow/scripts/test_flow_config.py` with comprehensive unit and subprocess CLI tests covering schema validation, global/project path safety, missing-file strict errors, additive composition order, `--role` resolution, `set --append`/`--remove`, `unset` pruning/deletion, and backward compatibility.

## Capabilities

### New Capabilities

<!-- None -->

### Modified Capabilities

- `flow-config-and-user-manual`: Add canonical `subagents.<role>.{instructions,files}` schema, layer-aware path safety & strict existence validation, additive composition, and `resolve --role` / `set --append|--remove` / `unset` / `show` CLI contracts.

## Impact

- **Parent Wave:** `openspec/changes/epic-5-subagent-instructions-wave-1-flow-config-and-template/`
- **Depends on:** None (first phase of Wave 1)
- **Downstream consumers:** `epic-5-subagent-instructions-wave-1-phase-2-template-guidance-and-specs` and `epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails`
- **Target files:** `skills/apply-flow/scripts/flow_config.py`, `skills/apply-flow/scripts/test_flow_config.py`, `openspec/specs/flow-config-and-user-manual/spec.md`
