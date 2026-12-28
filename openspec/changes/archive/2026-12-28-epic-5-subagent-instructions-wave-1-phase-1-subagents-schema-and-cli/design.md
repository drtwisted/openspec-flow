# Design

## Context

Phase 1 implements the `subagents:` schema, validation, additive layering, and CLI mutation/resolution contracts settled in parent wave `openspec/changes/epic-5-subagent-instructions-wave-1-flow-config-and-template/design.md` inside `skills/apply-flow/scripts/flow_config.py` and `skills/apply-flow/scripts/test_flow_config.py`.

## Goals / Non-Goals

**Goals:**
- Extend `flow_config.py` with optional `subagents.<role>.{instructions,files}` (`role` in `all`, `implementer`, `doc_writer`, `verifier`) using Python 3 stdlib only and preserving full backward compatibility for existing `docs:` configs and tests.
- Enforce layer-aware file path safety (project: strictly repo-relative; global: relative to global config dir or `~/...`, rejecting `..`, `.`, backslashes, drive prefixes, and control chars) and strict file existence checks on `validate --strict` and `resolve`.
- Compose resolved role instructions additively (`global all -> project all -> global <role> -> project <role>`), deduplicating exact repeats while preserving first-seen order and per-entry attribution.
- Extend `show [--layers]`, `resolve [--override-capture ...] [--role <role>]`, `set --global|--project <key> <value...> [--append|--remove] [--dry-run]`, `unset --global|--project <key> [--dry-run]`, and `validate [--path|--all] [--strict]`.
- Cover every new schema, path-safety, existence, additive-merge, and CLI mutation path in `test_flow_config.py`.

**Non-Goals:**
- Updating `render_manual_template()` or `GREENFIELD_SECTION_HINTS` (deferred to Phase 2).
- Updating `skills/apply-flow/SKILL.md`, `README.md`, or benchmarks (deferred to Wave 2).

## Decisions

### 1. Schema Constants & Backward-Compatible Serialization
- Add constants:
  - `SUBAGENT_ROLES = ("all", "implementer", "doc_writer", "verifier")`
  - `DISPATCH_ROLES = ("implementer", "doc_writer", "verifier")`
  - `SUBAGENT_FIELD_ORDER = ("instructions", "files")`
  - `ALLOWED_TOP_KEYS = frozenset({"version", "docs", "subagents"})`
  - `ALLOWED_SUBAGENT_ROLES = frozenset(SUBAGENT_ROLES)`
  - `ALLOWED_SUBAGENT_FIELDS = frozenset(SUBAGENT_FIELD_ORDER)`
- Keep `DEFAULT_CONFIG` unchanged (`version: 1`, `docs: {...}`), and emit commented `subagents:` examples in `render_default_yaml()` (or `render_config_yaml(..., sparse=False)` when `subagents` is not populated) so `parse_config_yaml(render_default_yaml()) == DEFAULT_CONFIG` holds cleanly.
- In `render_config_yaml`, render `subagents:` after `docs:` (when non-empty), ordered by `SUBAGENT_ROLES` and `SUBAGENT_FIELD_ORDER`, formatting every list item as a 2-space indented `- <yaml-scalar>` line.

### 2. Layer-Aware File Path Validation & Strict Existence Checks
- Helper `validate_subagent_file_path(value, *, scope, field_name, source, line_no) -> list[str]`:
  - Reject non-string, empty/leading-or-trailing whitespace, control characters (`\x00`, `\n`, `\r`), backslashes.
  - When `scope == "project"`: delegate to `validate_safe_relative_path(..., allow_subdirs=True)`.
  - When `scope == "global"`: if `value.startswith("~/")`, validate `value[2:]` via `validate_safe_relative_path(..., allow_subdirs=True)` (rejecting `~` alone or `~/`); otherwise validate `value` via `validate_safe_relative_path(..., allow_subdirs=True)`.
- Helper `resolve_subagent_file_path(raw_path, *, scope, global_path, openspec_dir) -> Path`:
  - `project`: base = `openspec_dir.parent.resolve()` if `openspec_dir` else `Path.cwd().resolve()`; verify resolved path stays within `base`.
  - `global`: if `raw_path.startswith("~/")`, base = `Path.home().resolve()`, candidate = `(base / raw_path[2:]).resolve()`, verify within `base`; else base = `global_path.parent.resolve()`, candidate = `(base / raw_path).resolve()`, verify within `base`.
- Track file line numbers in `EffectiveConfig` (e.g., `global_lines`, `project_lines`) or re-check existence with `source:line` diagnostics during `validate --strict` (both `--all` and `--path`) and `resolve`:
  - For `validate --path <file> --strict`: determine scope (`project` if file is inside an `openspec/` dir or equals `<openspec_dir>/flow-config.yaml`, else `global`), validate schema/paths and file existence relative to that scope.
  - For `resolve`: check file existence for `all` + target `--role` (if `--role` passed), or for all configured roles (if `--role` omitted); fail with `FlowConfigError` naming missing path(s).

### 3. Additive Resolution & Provenance
- Helper `resolve_role_instructions(effective, role, *, check_exists=True)` for `role in DISPATCH_ROLES`:
  - Iterate `((layer_name, layer_data, role_key) for (role_key) in ("all", role) for (layer_name, layer_data) in (("global", global_layer), ("project", project_layer)))` — producing exact order: `global all`, `project all`, `global <role>`, `project <role>`.
  - Deduplicate exact `text` (for `instructions`) and exact `str(resolved_path)` (for `files`), keeping first occurrence.
  - Return `{"instructions": [...], "files": [...], "instruction_entries": [{"text", "layer", "role"}], "file_entries": [{"path", "resolved_path", "layer", "role"}]}`.
  - Note: `files` holds resolved absolute path strings (or exact resolved paths ready for `apply-flow` subagent handoff) while `file_entries` carries both raw `path` and `resolved_path` plus `layer` and `role`.

### 4. CLI Subcommand Updates
- `resolve`: add `--role` (choices: `implementer`, `doc_writer`, `verifier`; validated cleanly with `FlowConfigError` if invalid). Keep all existing `docs` top-level JSON keys; add `subagents` dict (when `--role` omitted) or `role` + `instructions` + `files` + `instruction_entries` + `file_entries` (when `--role` passed).
- `set`: change `value` to `values` (`nargs="+"`), add mutually exclusive `--append` / `--remove`.
  - `docs.*`: requires `len(values) == 1` and neither `--append` nor `--remove`.
  - `subagents.<role>.{instructions,files}`: replace by default; `--append` appends non-duplicate entries; `--remove` removes matching entries and prunes empty lists/roles/`subagents` (deleting sparse project file if only `version` remains!).
- `unset`: accept `docs`, `docs.<field>`, `subagents`, `subagents.<role>`, `subagents.<role>.{instructions,files}`; prune empty parents and delete empty sparse files cleanly.
- `show [--layers]`: preserve all existing `docs` JSON keys and table; add `subagents` resolved map + configured layer map in JSON, and append a concise Subagent Instructions section in human output.

## Risks / Trade-offs

- **Empty `set --remove` on sparse project file:** Removing the last remaining list item via `set --project subagents.<role>.instructions "..." --remove` should mirror `unset` by pruning empty containers and deleting the empty sparse `openspec/flow-config.yaml` file (or leaving an empty `docs:` untouched if `docs:` exists).
- **Symlink escapes on file refs:** Resolving paths with `.resolve()` and verifying `.relative_to(base)` ensures symlinks cannot escape repo root or global/home roots.
