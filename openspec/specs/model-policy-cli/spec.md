# model-policy-cli Specification

## Purpose

Defines the layered YAML schema, strict Python 3 stdlib parser/validator, per-field merge semantics, and CLI contract for `skills/apply-wave/scripts/model_policy.py`.

## Requirements

### Requirement: Uniform Six-Band Policy YAML Schema and Built-In Defaults
The policy schema (`version: 1`) SHALL define six uniform capability bands (`mechanical`, `routine`, `complex`, `complex_high`, `verifier`, `ceiling`), each specifying `prefer` (ordered exact model strings), `fallback` (one of `flash_lite`, `flash`, `pro`, `inherit`), and `requires_confirmation` (boolean), alongside `exclude_patterns` and `retry_escalation` (`logic_gap_step_up_after`, `mechanical_miss_step_up_after`).

#### Scenario: Built-in default policy matches balanced Approach 1 ladder
- **WHEN** `model_policy.py` loads the built-in default policy with no config files on disk
- **THEN** `mechanical` prefers `Gemini Helium (Medium)` then `Gemini Hydrogen (Medium)` (fallback `flash_lite`), `routine` prefers `Gemini Helium (High)` then `Gemini Hydrogen (High)` (fallback `flash`), `complex` prefers `Gemini Neon (Medium)` (fallback `pro`), `complex_high` prefers `Gemini Neon (High)` (fallback `pro`), `verifier` prefers `Gemini Neon (High)` (fallback `inherit`), `ceiling` prefers `Gemini Neon (XHigh)`, `Gemini Carbon (High)`, `Gemini Carbon (Medium)` (fallback `pro`, `requires_confirmation: true`), `exclude_patterns` includes `^Orchestrator\b`, and `retry_escalation` sets `logic_gap_step_up_after: 1` and `mechanical_miss_step_up_after: 2`

### Requirement: Strict Stdlib YAML Subset Parsing and Schema Validation
`model_policy.py` SHALL parse YAML using Python 3 standard library only, supporting 2-space nested maps, block lists, inline lists, quoted/unquoted strings, booleans, integers, and `#` comments, and `validate --strict` SHALL reject tabs, YAML anchors/aliases, duplicate keys, unknown keys, invalid types, missing required values, invalid regex patterns, and invalid `verifier` floors with `file:line` diagnostics and non-zero exit code.

#### Scenario: Unknown key or tab indentation fails strict validation with file and line
- **WHEN** a hand-edited policy YAML contains an unknown key such as `preffer:` or a tab character
- **THEN** `model_policy.py validate --strict` exits non-zero and prints a diagnostic identifying the file path, line number, and offending key or syntax error

#### Scenario: Verifier band cannot be downgraded below flagship floor
- **WHEN** a policy file sets `bands.verifier.fallback` to `flash` or `flash_lite`, or sets `bands.verifier.prefer` to a non-flagship model such as `Gemini Helium (High)` or `Gemini Hydrogen (High)`
- **THEN** `model_policy.py validate --strict` exits non-zero and reports a verifier-floor invariant violation

### Requirement: Layered Config Discovery and Per-Field Merge
`model_policy.py` SHALL discover and merge layers in ascending precedence: built-in defaults < user-global config (`~/.config/openspec-flow/model-policy.yaml`, honoring `XDG_CONFIG_HOME` and `OPENSPEC_FLOW_POLICY_PATH`) < optional project override (`openspec/model-policy.yaml`, discovered via `--openspec-dir` or repo root), merging per field inside each band so partial overrides inherit unspecified fields.

#### Scenario: Project file overrides one band field while inheriting remaining fields
- **WHEN** global config sets `bands.complex_high.prefer` and `fallback: pro`, and `openspec/model-policy.yaml` sets only `bands.complex_high.requires_confirmation: true`
- **THEN** the merged policy sets `bands.complex_high.requires_confirmation` to `true` while preserving `prefer`, `fallback`, all other bands, `exclude_patterns`, and `retry_escalation` from global and built-in defaults

#### Scenario: Environment variables isolate global config path for tests
- **WHEN** `OPENSPEC_FLOW_POLICY_PATH` or `XDG_CONFIG_HOME` is set in the environment
- **THEN** `model_policy.py` reads and writes the global config at the overridden path without touching the user's real `$HOME/.config/openspec-flow/model-policy.yaml`

### Requirement: Policy CLI Init and Validate Subcommands
`skills/apply-wave/scripts/model_policy.py` SHALL expose `init [--global | --project] [--force]` and `validate [--path <file> | --all] [--strict]` with global `--openspec-dir` and `--json` flags, returning deterministic non-zero exit codes on errors.

#### Scenario: Init writes a commented valid YAML config and refuses accidental overwrite without --force
- **WHEN** `model_policy.py init --global` (or `--project`) runs on an absent target file
- **THEN** it creates parent directories, writes the commented balanced default YAML, validates it in-process, and prints the written path; re-running without `--force` exits non-zero without clobbering user edits
