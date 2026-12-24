# Design: Wave 1 Phase 1 — Presets, Canonical YAML Renderer & Policy Mutations

## Context

See parent Wave 1 [design.md](file:///Users/shyguy/playground/openspec-flow/openspec/changes/epic-3-configure-models-wave-1-policy-cli-mutations/design.md) and Phase 1 [proposal.md](file:///Users/shyguy/playground/openspec-flow/openspec/changes/epic-3-configure-models-wave-1-phase-1-presets-and-mutations/proposal.md).

Phase 1 delivers the preset registry, canonical full/sparse YAML serializer, and strictly validated write commands (`presets`, `init --preset`/`--dry-run`, `set`, `unset`, `reset`) inside `skills/apply-wave/scripts/model_policy.py`, keeping 100% backward compatibility with all existing CLI flags, JSON contracts, and `test_model_policy.py` assertions.

## Goals / Non-Goals

**Goals:**
- Implement `PRESETS` (`economy`, `balanced`, `quality`) and `PRESET_ORDER = ("economy", "balanced", "quality")` with `balanced` equal to `DEFAULT_POLICY`.
- Implement `render_policy_yaml(data, *, sparse=False, preset_name=None)` producing clean 2-space YAML that always round-trips through `parse_policy_yaml` and passes `validate_policy_layer` (and `render_default_yaml()` delegating to it so existing behavior stays identical).
- Implement `presets`, `init --preset`/`--dry-run`, `set`, `unset`, and `reset` with pre-write layer + merged validation before any atomic file write or unlink.
- Support dotted leaf paths, `--append`/`--remove` list mutations (seeding from effective lower layers on sparse project layers), section-level `unset`, empty parent pruning, and clean auto-deletion of empty sparse files.
- Add thorough unit tests in `skills/apply-wave/scripts/test_model_policy.py`.

**Non-Goals:**
- Layer provenance (`show --layers`) and `diff` subcommand (implemented in Phase 2).
- Changes to `SKILL.md` files, `README.md`, or `tests/token_benchmark.py` (Wave 2).

## Implementation Approach

### 1. Preset Catalog (`PRESETS`)
- `PRESET_DESCRIPTIONS`: concise 1-line descriptions for `economy`, `balanced`, `quality`.
- `PRESETS["balanced"]`: deep copy / exact equivalent of `DEFAULT_POLICY`.
- `PRESETS["economy"]`:
  - `mechanical`: `["Gemini Helium (Medium)", "Gemini Hydrogen (Medium)"]`, fallback `flash_lite`, `requires_confirmation: False`
  - `routine`: `["Gemini Helium (Medium)", "Gemini Hydrogen (Medium)"]`, fallback `flash_lite`, `requires_confirmation: False`
  - `complex`: `["Gemini Helium (High)", "Gemini Hydrogen (High)", "Gemini Neon (Medium)"]`, fallback `flash`, `requires_confirmation: False`
  - `complex_high`: `["Gemini Neon (Medium)", "Gemini Neon (High)"]`, fallback `pro`, `requires_confirmation: False`
  - `verifier`: `["Gemini Neon (High)"]`, fallback `inherit`, `requires_confirmation: False`
  - `ceiling`: `["Gemini Neon (XHigh)", "Gemini Carbon (High)", "Gemini Carbon (Medium)"]`, fallback `pro`, `requires_confirmation: True`
  - `exclude_patterns`: `[r"^Orchestrator\b"]`, `retry_escalation`: `{logic_gap_step_up_after: 1, mechanical_miss_step_up_after: 2}`.
- `PRESETS["quality"]`:
  - `mechanical`: `["Gemini Helium (High)", "Gemini Hydrogen (High)"]`, fallback `flash`, `requires_confirmation: False`
  - `routine`: `["Gemini Neon (Medium)", "Gemini Helium (High)", "Gemini Hydrogen (High)"]`, fallback `pro`, `requires_confirmation: False`
  - `complex`: `["Gemini Neon (High)", "Gemini Neon (Medium)"]`, fallback `pro`, `requires_confirmation: False`
  - `complex_high`: `["Gemini Neon (High)"]`, fallback `pro`, `requires_confirmation: False`
  - `verifier`: `["Gemini Neon (High)"]`, fallback `inherit`, `requires_confirmation: False`
  - `ceiling`: `["Gemini Neon (XHigh)", "Gemini Carbon (High)", "Gemini Carbon (Medium)"]`, fallback `pro`, `requires_confirmation: True`
  - `exclude_patterns`: `[r"^Orchestrator\b"]`, `retry_escalation`: `{logic_gap_step_up_after: 1, mechanical_miss_step_up_after: 1}`.

### 2. Canonical Serializer (`render_policy_yaml`)
- Quote strings with double quotes and escape `\` and `"` consistently (`_escape_double_quoted`).
- Render `version: 1` first, then `exclude_patterns` (if present; render `exclude_patterns: []` if empty list), then `retry_escalation` (sorted keys if present), then `bands` in `BAND_ORDER` order (skipping omitted bands/fields when `sparse=True`).
- Keep full-policy header comments when `sparse=False`; use concise sparse-override header comments when `sparse=True`.

### 3. Pre-Write Validation Helper (`_validate_candidate_layer_and_merge`)
- Given `(scope, target_path, candidate_layer_or_none, openspec_dir)`:
  1. If `candidate_layer_or_none` is not `None`, render YAML, re-parse with `parse_policy_yaml`, and run `validate_policy_layer`.
  2. Simulate merged effective policy across `[DEFAULT_POLICY, candidate_or_disk_global, candidate_or_disk_project]` and run `validate_merged_policy`.
  3. Raise `PolicyError` with formatted diagnostics before touching disk if any error exists.
- Also reject mutating an existing malformed target file (fail fast with its `file:line` error unless `reset` or `init --force` is explicitly overwriting/deleting it).

### 4. Subcommand Contracts
- `presets [--available <csv>] [--allow-orchestrator] [--json]`: renders preset summary table (text) or structured JSON (`presets`: map of preset name -> `{description, retry_escalation, exclude_patterns, bands: {band: resolved_info}}`).
- `init [--global | --project] [--preset <name>] [--force] [--dry-run] [--json]`: default `--preset balanced`; if `--dry-run`, validate in-process and emit `{path, scope, preset, dry_run: true, created: false, valid: true, yaml}` without writing; otherwise atomic write and return `{path, scope, preset, created: true, valid: true}`.
- `set (--global | --project) <key> <value...> [--append | --remove] [--dry-run] [--json]`:
  - Require explicit `--global` or `--project` (mutually exclusive, `required=True`).
  - Parse `<key>`: `bands.<band>.(prefer|fallback|requires_confirmation)`, `retry_escalation.(logic_gap_step_up_after|mechanical_miss_step_up_after)`, or `exclude_patterns`.
  - Value parsing:
    - List keys (`prefer`, `exclude_patterns`): expand positional args; if a single arg contains `,` split on `,`; reject empty items (except allowing explicit `[]` replacement only for `exclude_patterns` or removing last item of `exclude_patterns`). For `--append`/`--remove`, seed current list from target layer if present, else from effective lower layers (`DEFAULT_POLICY` + global when targeting project). Reject `--append`/`--remove` on scalar keys.
    - `fallback`: single value in `VALID_FALLBACKS`.
    - `requires_confirmation`: single boolean (`true`/`false`, case-insensitive).
    - `retry_escalation.*`: single positive integer (`>= 1`).
  - Missing target file behavior: for `--project`, start sparse (`{"version": SCHEMA_VERSION}`); for `--global`, start from `copy.deepcopy(DEFAULT_POLICY)`.
  - Run `_validate_candidate_layer_and_merge`, emit JSON/text payload (with `dry_run`, `yaml`, `action`, `key`, `value`, `path`, `scope`, `valid: true`), and write atomically unless `--dry-run`.
- `unset (--global | --project) <key> [--dry-run] [--json]`:
  - Accept all leaf keys plus section keys (`bands.<band>`, `bands`, `retry_escalation`, `exclude_patterns`).
  - If target file doesn't exist or key isn't present in that layer: return idempotent no-op (`changed: false`, `action: "noop"`, exit 0) with clear message.
  - Otherwise delete key, prune empty parent dicts (`bands.<band>`, `bands`, `retry_escalation`). If only `version` remains (no override keys), delete target file (unless `--dry-run`, reporting `deleted: true`, `action: "deleted"`). Otherwise validate candidate + merged and write atomically.
- `reset (--global | --project) [--preset <name>] [--delete] [--dry-run] [--json]`:
  - `--project`: reject `--preset` (suggest `init --project --preset <name> --force`); delete `openspec/model-policy.yaml` if present (or no-op if absent; respect `--dry-run`).
  - `--global`: reject combining `--delete` with `--preset`. With `--delete`, remove global policy file if present (respect `--dry-run`). Otherwise render `--preset` (default `balanced`), validate candidate + merged, and atomically write (respect `--dry-run`).

## Risks / Trade-offs

- **Existing tests checking `init` JSON keys:** Existing tests check `payload["path"]`, `payload["scope"]`, `payload["created"]`, `payload["valid"]`. Adding `"preset": "balanced"` is strictly additive and non-breaking.
- **Unsetting from a full global file:** Unsetting a single band or field in `~/.config/openspec-flow/model-policy.yaml` causes that field to inherit from `DEFAULT_POLICY` seamlessly, and if every override is unset, deleting the empty file cleanly reverts to built-in defaults.
