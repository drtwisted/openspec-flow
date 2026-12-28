# Design

## Context

`skills/apply-flow/scripts/flow_config.py` currently manages a zero-dependency, strict 2-space YAML `flow-config.yaml` (`version: 1`) with `ALLOWED_TOP_KEYS = {"version", "docs"}`, supporting global (`~/.config/openspec-flow/flow-config.yaml`) and sparse project (`openspec/flow-config.yaml`) layering, strict validation, atomic writes, and greenfield/brownfield `detect-docs` starter template generation.

Parent epic `epic-5-subagent-instructions` settled that optional additional instructions for canonical spawned subagent roles (`all`, `implementer`, `doc_writer`, `verifier`) live in `flow-config.yaml` (project appending to global, supporting both inline text and file references) and that `detect-docs` starter templates must reinforce an end-user-experience-only User's Manual default. Wave 1 settles the exact schema, path-safety, CLI, JSON output, and template contracts before Wave 2 integrates them into `skills/apply-flow/SKILL.md`.

## Goals / Non-Goals

**Goals:**
- Extend `flow_config.py` with the optional `subagents:` top-level section without breaking backward compatibility for existing `flow-config.yaml` files or tests.
- Keep `flow_config.py` 100% Python 3 standard library only, reusing its existing strict 2-space YAML parser with exact `file:line` diagnostics.
- Provide deterministic additive resolution (`global all -> project all -> global <role> -> project <role>`), strict file path-safety and existence validation, and ergonomic `show`/`resolve`/`set`/`unset`/`reset`/`validate` CLI commands mirroring `model_policy.py`.
- Embed explicit end-user-experience-only guidance (forbidding internal implementation details by default) in `render_manual_template()` for both greenfield and brownfield templates.
- Decompose Wave 1 into two cohesive, independently testable Tier 3 phases.

**Non-Goals:**
- Modifying `skills/apply-flow/SKILL.md`, `README.md`, `tests/token_benchmark.py`, or plugin manifests (handled in Wave 2).
- Supporting arbitrary custom role names outside `("all", "implementer", "doc_writer", "verifier")` or YAML lists of nested objects.
- Adding a separate interactive `configure-flow` skill.

## Decisions

### Decision 1: Nested `subagents.<role>.{instructions,files}` YAML schema (D-001)
- **Choice:** Extend `ALLOWED_TOP_KEYS` to `frozenset({"version", "docs", "subagents"})`, with:
  - `SUBAGENT_ROLES = ("all", "implementer", "doc_writer", "verifier")`
  - `DISPATCH_ROLES = ("implementer", "doc_writer", "verifier")`
  - `SUBAGENT_FIELD_ORDER = ("instructions", "files")`
  - Each role mapping under `subagents:` accepts optional `instructions` (list of non-empty strings without null bytes; blank/whitespace-only entries rejected) and optional `files` (list of safe path strings).
  - `subagents:` is optional in both global and project layers and omitted from `DEFAULT_CONFIG` (with commented example block in `render_default_yaml()`), preserving full backward compatibility with existing `flow-config.yaml` files and `test_default_schema_and_yaml_round_trip`.
- **Example YAML:**
  ```yaml
  version: 1
  docs:
    capture: ask
  subagents:
    all:
      instructions:
        - "Keep error messages concise and actionable."
      files:
        - "openspec/instructions/common.md"
    verifier:
      instructions:
        - "Verify every CLI subcommand exit code."
      files:
        - "openspec/instructions/verifier.md"
  ```
- **Rationale:** Parses natively in `flow_config.py`'s existing strict 2-space YAML parser (which already parses nested mappings and string lists while rejecting nested blocks inside lists), eliminates prefix ambiguity (`@file:`), and aligns cleanly with dotted CLI keys (`subagents.<role>.instructions`, `subagents.<role>.files`).
- **Alternatives considered:**
  - *Flat `subagents.<role>` list with `@file:` prefix*: Rejected because it requires string-prefix escaping and is less self-documenting.
  - *Extending the parser for lists of maps (`- text:` / `- file:`)*: Rejected as unnecessary parser complexity.

### Decision 2: Layer-appropriate file path safety and strict existence validation (D-002)
- **Choice:**
  - **Project layer (`openspec/flow-config.yaml`):** Every `subagents.<role>.files` item MUST pass `validate_safe_relative_path(..., allow_subdirs=True)` (strictly repo-relative; no empty string, leading `/`, Windows drive prefix, backslashes, `.`, or `..` segments) and resolve within `repo_root = openspec_dir.parent.resolve()`.
  - **Global layer (`~/.config/openspec-flow/flow-config.yaml`):** Every `subagents.<role>.files` item MUST be either:
    1. A safe relative path passing `validate_safe_relative_path(..., allow_subdirs=True)`, resolved relative to `global_path.parent.resolve()` and staying within `global_path.parent.resolve()`; OR
    2. A safe home-relative path starting with `~/` where the remainder after `~/` passes `validate_safe_relative_path(..., allow_subdirs=True)`, resolved via `(Path.home() / remainder).resolve()` and staying within `Path.home().resolve()`.
  - **Existence checks:**
    - `set` validates path syntax/safety immediately before writing, without requiring the file to already exist on disk (so users can configure paths and author the markdown file in either order).
    - `validate --strict` (both `--all` and `--path`) checks that every configured file path resolves to an existing regular file (`is_file()`), failing non-zero with exact `source:line` diagnostics if missing.
    - `resolve` checks existence of every file referenced by the resolved role(s) (`all` + target `--role` when `--role` is passed, or all configured roles when `--role` is omitted) and exits non-zero with an actionable error if any referenced file is missing.
- **Rationale:** Prevents directory traversal in both scopes while allowing ergonomic global instruction libraries under `~/.config/openspec-flow/` or `~/...`, and guarantees missing playbooks fail loudly rather than silently disappearing at dispatch time.
- **Alternatives considered:**
  - *Warn-only on `resolve` for missing files*: Rejected because silent or warning-only degradation lets broken guardrails go unnoticed during autonomous `apply-flow` runs.
  - *Disallow `~/...` in global configs*: Rejected because users commonly store shared prompts elsewhere under `$HOME`.

### Decision 3: Additive composition and `model_policy.py`-aligned CLI surface (D-003)
- **Choice:**
  - **Additive merge order** for any dispatchable role `<role>` in `("implementer", "doc_writer", "verifier")`:
    1. `global` `subagents.all`
    2. `project` `subagents.all`
    3. `global` `subagents.<role>`
    4. `project` `subagents.<role>`
    Each resolved role payload includes:
    - `instructions`: ordered list of inline strings
    - `files`: ordered list of resolved absolute path strings (or raw/resolved pair in `file_entries`)
    - `instruction_entries`: list of `{"text": <str>, "layer": "global"|"project", "role": "all"|"<role>"}`
    - `file_entries`: list of `{"path": <raw>, "resolved_path": <abs>, "layer": "global"|"project", "role": "all"|"<role>"}`
    *(Exact duplicate `(text)` or `(resolved_path)` across entries is preserved or deduplicated? Deduplicate exact duplicates keeping first occurrence so accidental repetition across `all` and `<role>` doesn't double-inject identical text/file paths, while preserving deterministic order!)*
  - **`resolve [--override-capture ...] [--role implementer|doc_writer|verifier]`:**
    - Keeps all existing top-level `docs` keys (`capture`, `capture_source`, `manual_dir`, `template_path`, `index_file`, `exclude_internal`, `writer_band`, `configured`, `sources`, `provenance`) intact for backward compatibility.
    - Without `--role`: adds `"subagents": {"implementer": {...}, "doc_writer": {...}, "verifier": {...}}` (validating existence of all configured files).
    - With `--role <role>`: validates `<role>` is in `("implementer", "doc_writer", "verifier")`, checks existence of files for `all` + `<role>`, and adds top-level `"role": <role>`, `"instructions": [...]`, `"files": [...]`, `"instruction_entries": [...]`, `"file_entries": [...]` (plus concise human-readable text output).
  - **`set --global|--project <key> <value...> [--append | --remove] [--dry-run]`:**
    - `value` becomes `values` (`nargs="+"`).
    - For `docs.*`: requires exactly 1 value and rejects `--append`/`--remove` cleanly.
    - For `subagents.<role>.instructions` and `subagents.<role>.files`: default replaces that layer's list; `--append` appends values (skipping duplicates already present in that layer's list); `--remove` removes matching values from that layer's list (no-op if absent, or removes and prunes empty lists -> empty role -> empty `subagents`, deleting an empty sparse project file cleanly!). `--append` and `--remove` are mutually exclusive.
  - **`unset --global|--project <key> [--dry-run]`:**
    - Supports `docs`, `docs.<field>`, `subagents`, `subagents.<role>`, `subagents.<role>.instructions`, `subagents.<role>.files`. Prunes empty parent dicts and deletes the file if only `version` remains.
  - **`show [--layers]`:**
    - Keeps all existing `docs` payload fields and table, adds `"subagents"` (per-layer configured values and effective additive view) and renders a concise Subagent Instructions section when any role instructions are configured (or `Subagent instructions: none configured`).
- **Rationale:** Matches `model_policy.py`'s `--append`/`--remove`/`unset` ergonomics, preserves 100% backward compatibility with existing `flow_config.py` JSON consumers, and lets Wave 2 `apply-flow` either resolve all roles once or query a single role via `--role <role>`.
- **Alternatives considered:**
  - *Separate `resolve-role` subcommand*: Rejected to keep the CLI compact and avoid duplicating `resolve` flags and boilerplate.

### Decision 4: End-user-only starter template guidance and two-phase decomposition (D-004)
- **Choice:**
  - Update `render_manual_template()` in `flow_config.py` so both `greenfield` and `brownfield` starter templates emit an explicit end-user-only guidance comment directly beneath the template marker:
    ```markdown
    # <Topic Title>

    <!-- User's Manual topic template (<mode>) -->
    <!-- Audience: End-user experience only. Document user-facing workflows, commands, configuration, examples, and troubleshooting. Do NOT include internal implementation details (internal modules, class/function names, private helpers, code architecture, or internal file paths) unless explicitly overridden. -->
    ```
  - Refine `GREENFIELD_SECTION_HINTS` so every section hint stays strictly end-user-facing (e.g., `Overview`: what the feature lets users accomplish and when to use it, without describing internal implementation).
  - **Atomic Phase Decomposition** (carrying `<wave-prefix>` = `epic-5-subagent-instructions-wave-1` verbatim):
    1. **`epic-5-subagent-instructions-wave-1-phase-1-subagents-schema-and-cli`**: Implement the `subagents:` schema extension, layer-aware file path safety & strict existence checks, additive merge/provenance, YAML serialization, `show`/`resolve`/`set`/`unset`/`validate` CLI updates in `skills/apply-flow/scripts/flow_config.py`, and thorough unit + subprocess CLI tests in `skills/apply-flow/scripts/test_flow_config.py`.
    2. **`epic-5-subagent-instructions-wave-1-phase-2-template-guidance-and-specs`**: Update `render_manual_template()` and `GREENFIELD_SECTION_HINTS` in `skills/apply-flow/scripts/flow_config.py` with end-user-experience-only manual defaults (both greenfield and brownfield), add template assertions in `skills/apply-flow/scripts/test_flow_config.py`, and finalize `flow-config-and-user-manual` spec alignment.
- **Rationale:** Separating the larger schema/CLI/path-validation implementation from the template-guidance update keeps each phase focused, small, and easy to verify independently.
- **Alternatives considered:**
  - *Single combined phase*: Rejected to avoid conflating complex YAML/CLI list mutation testing with starter-template contract verification.

## Risks / Trade-offs

- **Backward compatibility of `render_default_yaml()`:** Existing `test_default_schema_and_yaml_round_trip` checks `parsed == flow_config.DEFAULT_CONFIG`. *Mitigation:* Keep `DEFAULT_CONFIG` untouched (`version` + `docs`), render commented `subagents:` usage hints in `render_default_yaml()` (ignored by parser), and keep `subagents:` optional in `validate_config_layer(..., require_complete=True)`.
- **Deduplication across `all` and `<role>`:** If a user adds the same instruction to both `all` and `verifier`, deduplicating by exact string / resolved path (keeping first occurrence in additive order) prevents duplicate prompt clutter while keeping provenance deterministic.
- **Global config `--path` validation scope:** When running `flow_config.py validate --path <file> --strict`, `flow_config.py` must know whether `<file>` is being validated under global or project path rules. *Mitigation:* Treat `<file>` matching `resolve_global_config_path()` (or outside `openspec_dir` when not `openspec/flow-config.yaml`) with global path rules (relative to `<file>.parent` or `~/...`), and `<openspec_dir>/flow-config.yaml` (or files inside an `openspec/` directory) with repo-relative project rules!

## Open Questions

None. All Wave 1 technical questions are settled above and recorded in `decisions/D-001` through `D-004`.
