# Design: Wave 1 — Policy Config Schema & Stdlib Resolver CLI

## Context

Wave 1 implements the foundational schema, strict stdlib YAML parser, layered config loader, live-enum + abstract-tier resolution engine, and CLI utility (`skills/apply-wave/scripts/model_policy.py`) plus unit tests (`skills/apply-wave/scripts/test_model_policy.py`) specified by parent epic `openspec/changes/epic-2-model-routing/`.

All bundled scripts in `openspec-flow` MUST use Python 3 standard library modules only (mirroring `skills/apply-wave/scripts/decisions.py`) and pass multi-harness plugin validation (`scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, `scripts/package_codex.py --check`).

## Goals / Non-Goals

**Goals:**
- Deliver a clean, well-commented, human-editable `model-policy.yaml` schema (`version: 1`) with 6 uniform bands (`mechanical`, `routine`, `complex`, `complex_high`, `verifier`, `ceiling`).
- Parse and strictly validate the YAML subset with zero third-party packages and clear `file:line` error diagnostics.
- Implement deterministic layered config discovery and per-field merge (`built-in defaults` < `global` < `project`), with clean environment-variable overrides for isolated testing.
- Provide deterministic live-enum resolution (`--available`), `exclude_patterns` filtering (excluding `Orchestrator (*)` unless `--allow-orchestrator`), verifier floor enforcement, retry `next_band` progression, and automatic abstract-tier fallback (`flash_lite`/`flash`/`pro`/`inherit`).
- Ship a 4-subcommand CLI (`init`, `show`, `resolve`, `validate`) with compact human output and `--json` output, backed by comprehensive `unittest` coverage.

**Non-Goals:**
- Editing `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, `tests/token_benchmark.py`, or `openspec/specs/wave-execution-autonomy/spec.md` (deferred to Wave 2).
- Supporting arbitrary full YAML 1.2 constructs such as anchors, aliases, merge keys (`<<`), custom tags, or multi-document streams.
- Querying live network endpoints or Antigravity internals directly from Python (the orchestrator passes live enum entries via `--available`).

## Decisions

### D1. Uniform Six-Band Schema (`complex` + `complex_high`)
- **Choice:** Define six flat sibling bands in `bands:` with identical structure (`prefer: list[str]`, `fallback: str`, `requires_confirmation: bool`):
  - `mechanical`: `["Gemini Helium (Medium)", "Gemini Hydrogen (Medium)"]`, fallback `flash_lite`, `requires_confirmation: false`, `next_band: routine`
  - `routine`: `["Gemini Helium (High)", "Gemini Hydrogen (High)"]`, fallback `flash`, `requires_confirmation: false`, `next_band: complex`
  - `complex`: `["Gemini Neon (Medium)"]`, fallback `pro`, `requires_confirmation: false`, `next_band: complex_high`
  - `complex_high`: `["Gemini Neon (High)"]`, fallback `pro`, `requires_confirmation: false`, `next_band: ceiling`
  - `verifier`: `["Gemini Neon (High)"]`, fallback `inherit`, `requires_confirmation: false`, `next_band: ceiling`
  - `ceiling`: `["Gemini Neon (XHigh)", "Gemini Carbon (High)", "Gemini Carbon (Medium)"]`, fallback `pro`, `requires_confirmation: true`, `next_band: null`
- **Rationale:** Uniform band shape eliminates special-case schema branches, enables direct `Neon (High)` selection for coupled/high-risk tracks, and produces a clean linear retry progression (`mechanical -> routine -> complex -> complex_high -> ceiling`).
- **Alternatives Considered:** Single `complex` band with `standard`/`high_risk` sub-keys (complicates schema and merge logic).

### D2. Per-Field Layered Merge & Path Discovery
- **Choice:** Resolve layers in ascending precedence:
  1. Built-in default policy (always complete and valid).
  2. Global user policy: `OPENSPEC_FLOW_POLICY_PATH` (if set and non-empty), else `$XDG_CONFIG_HOME/openspec-flow/model-policy.yaml` (if `XDG_CONFIG_HOME` is set), else `~/.config/openspec-flow/model-policy.yaml`.
  3. Optional project policy: `<openspec_dir>/model-policy.yaml`, where `<openspec_dir>` is discovered via `--openspec-dir` or walking upward from `cwd` for an `openspec/` directory (matching `decisions.py`'s discovery convention).
  Merge rules:
  - Top-level `version` must equal `1` when present in a file.
  - `exclude_patterns`: if present in a layer, replaces the lower layer's list.
  - `retry_escalation`: merged per key (`logic_gap_step_up_after`, `mechanical_miss_step_up_after`).
  - `bands.<band_name>`: merged per field (`prefer`, `fallback`, `requires_confirmation`), inheriting omitted fields and omitted bands from lower layers.
- **Rationale:** Lets a project override just `bands.complex_high.requires_confirmation: true` or one `prefer` list in 4 lines of YAML without duplicating the entire policy.
- **Alternatives Considered:** Per-band or full-file replacement (forces verbose copy-paste and drifts when defaults improve).

### D3. Strict Stdlib YAML Subset & Verifier Floor Validation
- **Choice:** Implement a dedicated line-oriented parser in `model_policy.py` supporting:
  - 2-space indentation nested mappings (rejecting tab characters and misaligned indents).
  - Block lists (`- value`) and single-line bracket lists (`["a", "b"]` or `[a, b]`).
  - Double-quoted, single-quoted, and plain scalar strings (with `#` comment stripping outside quotes), booleans (`true`/`false`), and non-negative integers.
  - Explicit rejection with `<path>:<line>: <reason>` for tabs, anchors/aliases (`&`/`*`), duplicate keys, unknown top-level/band/retry keys, invalid fallback tiers (must be in `{flash_lite, flash, pro, inherit}`), empty `prefer` lists, invalid regex in `exclude_patterns`, and non-positive integer retry counts.
  - **Verifier floor invariant:** In the merged policy (and in any single file defining `bands.verifier`), `bands.verifier.fallback` MUST be in `{inherit, pro}` (never `flash` or `flash_lite`), and `bands.verifier.prefer` MUST NOT contain known lower-tier models matching `(?i)\b(?:helium|hydrogen|flash)\b`.
- **Rationale:** Zero third-party dependencies, crisp diagnostics on typos, and programmatic enforcement of the strict Step 2 verifier floor.
- **Alternatives Considered:** Permissive unknown-key warnings (hides typos like `preffer:`).

### D4. Four-Subcommand CLI Contract (`skills/apply-wave/scripts/model_policy.py`)
- **Choice:** Expose four subcommands with global `--openspec-dir <path>` and `--json` flags:
  1. `init [--global | --project] [--force]`: Defaults to `--global`. Refuses to overwrite an existing file unless `--force` is set. Creates parent directories, writes the commented default YAML template, validates it in-process, and prints the written path (or JSON `{path, scope, created, valid}`).
  2. `show [--available <csv>] [--allow-orchestrator]`: Loads active layers, reports `configured` (`true` if global or project file exists, `false` otherwise), `sources` (paths of active files and target editable paths), `retry_escalation`, `exclude_patterns`, and the resolved routing table across all 6 bands (compact Markdown/text table by default, structured dict with `--json`).
  3. `resolve --band <name> [--available <csv>] [--allow-orchestrator]`: Resolves `<name>` against `--available` (comma-separated live model names; whitespace-trimmed; empty entries ignored). Filters out entries matching any regex in `exclude_patterns` unless `--allow-orchestrator` is passed (which bypasses patterns matching `Orchestrator`). Returns first exact match in `prefer` (`source: "exact"`) or `fallback` (`source: "fallback"`), plus `band`, `selected_model`, `source`, `requires_confirmation`, `next_band`, `configured`, and `sources`. Compact single-line text output by default; JSON object with `--json`.
  4. `validate [--path <file> | --all] [--strict]`: Validates an explicit file (`--path`) or all existing active config files (`--all`, default when `--path` omitted, validating global + project individually AND the merged result). Exits `0` if valid (including when no user files exist yet and built-in defaults are valid), non-zero with `file:line` error list otherwise.
- **Rationale:** Directly supports Wave 2's first-run onboarding (`show` -> confirm -> `init`), Pre-Step 1 dispatch (`resolve --band <b1> --available "<csv>"`), and Step 2/user audit (`validate --all --strict`).

### D5. Atomic Phase Decomposition
Decompose Wave 1 (`epic-2-model-routing-wave-1`) into 2 atomic, independently testable phases:
1. **`epic-2-model-routing-wave-1-phase-1-schema-parser-and-merge`**
   - Create `skills/apply-wave/scripts/model_policy.py` implementing the built-in default schema, commented default YAML generator, strict stdlib YAML subset parser with `file:line` diagnostics, layered config discovery/per-field merge (`global` + `project` + env overrides), `validate` logic (including verifier floor enforcement), and `init` / `validate` subcommands.
   - Create `skills/apply-wave/scripts/test_model_policy.py` covering parser happy paths and error diagnostics (tabs, anchors, duplicate/unknown keys, malformed lists/booleans/ints), per-field merge precedence, env var isolation, verifier floor rejection, and `init`/`validate` CLI behavior.
2. **`epic-2-model-routing-wave-1-phase-2-resolver-and-cli`**
   - Complete `skills/apply-wave/scripts/model_policy.py` with the deterministic live-enum + abstract-tier resolution engine (`exclude_patterns`, `--allow-orchestrator`, retry `next_band`), `resolve` and `show` subcommands (compact text + `--json`), and error handling.
   - Expand `skills/apply-wave/scripts/test_model_policy.py` covering full live-enum matching, `Helium -> Hydrogen -> fallback` degradation, `Orchestrator (*)` exclusion and `--allow-orchestrator` override, unconfigured vs configured `show` output, `--json` contracts, and end-to-end subprocess CLI tests.
   - Verify full repo checks (`python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`).

## Risks / Trade-offs

- **Regex complexity in user `exclude_patterns`:** Invalid regexes in hand-edited YAML could crash resolution. **Mitigation:** Compile every regex during `validate` and load, reporting exact `file:line` errors cleanly.
- **Case sensitivity of live enum entries:** Harness model strings (e.g., `Gemini Helium (High)`) are matched exact-string first; trimming surrounding whitespace in `--available` prevents accidental fallback from spaces after commas.
- **Global config side effects during tests:** Tests must never read or mutate the developer's real `~/.config/openspec-flow/model-policy.yaml`. **Mitigation:** `OPENSPEC_FLOW_POLICY_PATH` and `XDG_CONFIG_HOME` overrides are first-class and used in every test case.
