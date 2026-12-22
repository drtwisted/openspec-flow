# Design: Wave 1 Phase 1 — Schema, Strict YAML Parser, Layered Merge & Init/Validate CLI

## Context

This phase implements the core data model, strict stdlib YAML subset parser, layered config discovery/merge engine, schema & verifier-floor validator, and `init` / `validate` CLI subcommands in `skills/apply-wave/scripts/model_policy.py` (with unit tests in `skills/apply-wave/scripts/test_model_policy.py`), directly realizing Decisions D1–D4 of parent wave `openspec/changes/epic-2-model-routing-wave-1-policy-config-and-resolver/design.md`.

## Architecture & Module Contracts

### 1. Constants & Built-In Default Schema
- `SCHEMA_VERSION = 1`
- `BAND_ORDER = ("mechanical", "routine", "complex", "complex_high", "verifier", "ceiling")`
- `BAND_NEXT = {"mechanical": "routine", "routine": "complex", "complex": "complex_high", "complex_high": "ceiling", "verifier": "ceiling", "ceiling": None}`
- `VALID_FALLBACKS = ("flash_lite", "flash", "pro", "inherit")`
- `VERIFIER_ALLOWED_FALLBACKS = ("inherit", "pro")`
- `VERIFIER_FORBIDDEN_MODEL_RE = re.compile(r"(?i)\b(?:helium|hydrogen|flash)\b")`
- `DEFAULT_POLICY` matches Wave 1 D1 (`mechanical`, `routine`, `complex`, `complex_high`, `verifier`, `ceiling`, `exclude_patterns: ["^Orchestrator\\b"]`, `retry_escalation: {"logic_gap_step_up_after": 1, "mechanical_miss_step_up_after": 2}`).
- `render_default_yaml() -> str`: renders a clean, human-readable, well-commented `model-policy.yaml` whose round-trip parse equals `DEFAULT_POLICY` and passes strict validation.

### 2. Strict Stdlib YAML Subset Parser (`parse_policy_yaml(text: str, source: str)`)
- Returns `(data: dict[str, Any], line_map: dict[str, int], errors: list[str])` (or raises/collects line-numbered `<source>:<line>: <message>` diagnostics).
- Supported syntax:
  - Blank lines and `#` full-line or inline comments (outside single/double quotes).
  - 2-space nested mappings (`version`, `exclude_patterns`, `retry_escalation`, `bands`, and per-band fields `prefer`, `fallback`, `requires_confirmation`).
  - Block lists (`- <scalar>`) indented under a list key, and inline bracket lists (`["a", "b"]` or `[a, b]`).
  - Quoted (`"..."` with standard escapes like `\\`, `\"`, `\'`) and plain scalar strings, booleans (`true`/`false`, lowercase), and integers.
- Rejected with exact `<source>:<line>: ...` errors:
  - Any `\t` tab character.
  - Misaligned indentation (not a multiple of 2 or unexpected jump).
  - YAML anchors/aliases (`&name`, `*name`) or merge keys (`<<:`).
  - Duplicate keys at the same mapping level.
  - Malformed lines (missing `:`, unclosed quotes or brackets).

### 3. Validation (`validate_policy_layer` & `validate_merged_policy`)
- Allowed top-level keys: `version`, `exclude_patterns`, `retry_escalation`, `bands`. Unknown keys fail with `<source>:<line>: Unknown key '<k>'`.
- `version`: integer equal to `1`.
- `exclude_patterns`: list of non-empty strings, each compiled with `re.compile` (invalid regex reports `<source>:<line>`).
- `retry_escalation`: mapping with allowed keys `logic_gap_step_up_after`, `mechanical_miss_step_up_after`, each a positive integer (`>= 1`, strictly rejecting `bool` since `isinstance(True, int)` in Python!).
- `bands`: mapping with allowed keys strictly from `BAND_ORDER`. Each band mapping allows only `prefer` (non-empty list of non-empty strings), `fallback` (in `VALID_FALLBACKS`), and `requires_confirmation` (`bool`).
- Verifier floor invariant: whenever `bands.verifier` specifies `fallback`, it MUST be in `VERIFIER_ALLOWED_FALLBACKS`; whenever `bands.verifier` specifies `prefer`, no entry may match `VERIFIER_FORBIDDEN_MODEL_RE`. Also enforced on the final merged policy.

### 4. Layered Config Discovery & Per-Field Merge
- `resolve_global_policy_path() -> Path`:
  1. `OPENSPEC_FLOW_POLICY_PATH` env var (if set and non-empty, expanded via `expanduser()`).
  2. `$XDG_CONFIG_HOME/openspec-flow/model-policy.yaml` (if `XDG_CONFIG_HOME` is set and non-empty).
  3. `~/.config/openspec-flow/model-policy.yaml`.
- `discover_openspec_dir(explicit: str | None = None, cwd: Path | None = None) -> Path | None`: mirrors `decisions.py` (accepts explicit `openspec/` or repo root containing `openspec/`; otherwise walks upward from `cwd` looking for `openspec/`).
- `resolve_project_policy_path(openspec_dir: Path | None) -> Path | None`: `<openspec_dir>/model-policy.yaml` when `openspec_dir` exists.
- `load_effective_policy(openspec_dir: Path | None = None)` merges `DEFAULT_POLICY` <- `global` (if file exists) <- `project` (if file exists), merging `retry_escalation` per key and each `bands.<name>` per field, returning the merged policy, active source paths, target paths, `configured: bool`, and validation errors if any.

### 5. CLI Subcommands (Phase 1 Scope)
- Global flags on parser (and usable before/after subcommand or standard parent parser like `decisions.py`): `--openspec-dir <path>`, `--json`.
- `init [--global | --project] [--force]`: default `--global`; fails with non-zero exit if target exists and `--force` not set (or if `--project` cannot locate `openspec/`); creates parent dirs, writes `render_default_yaml()`, validates in-process, outputs concise status or JSON `{path, scope, created, valid}`.
- `validate [--path <file> | --all] [--strict]`: when `--path` is passed, validates that file (and verifier-floor / schema rules); otherwise validates all existing active layers (global + project) individually and the merged effective policy. Outputs concise summary or JSON `{ok, errors, checked_paths, configured}`; exits `0` on success, `1` on validation errors.

## Verification Plan
- `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_model_policy.py' -v`
- `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`
