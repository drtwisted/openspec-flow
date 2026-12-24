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
`skills/apply-wave/scripts/model_policy.py` SHALL expose `init [--global | --project] [--preset <name>] [--force] [--dry-run]` and `validate [--path <file> | --all] [--strict]` with global `--openspec-dir` and `--json` flags, returning deterministic non-zero exit codes on errors.

#### Scenario: Init writes a commented valid YAML config and refuses accidental overwrite without --force
- **WHEN** `model_policy.py init --global` (or `--project`) runs on an absent target file
- **THEN** it creates parent directories, writes the commented balanced default YAML, validates it in-process, and prints the written path; re-running without `--force` exits non-zero without clobbering user edits

#### Scenario: Init supports named presets and non-mutating dry-run previews
- **WHEN** `model_policy.py init --global --preset economy --dry-run --json` runs
- **THEN** it validates the rendered `economy` preset YAML in-process, emits the target path and preview payload without creating or modifying any file on disk, and exits 0

### Requirement: Deterministic Live-Enum Resolution with Abstract-Tier Fallback
`model_policy.py resolve --band <name>` SHALL inspect the comma-separated live model list passed via `--available`, filter out entries matching `exclude_patterns` unless `--allow-orchestrator` is explicitly set, pick the first enabled entry in the band's `prefer` chain (`source: exact`), and automatically return the band's `fallback` tier (`source: fallback`) whenever `--available` is absent, empty, or contains no matching exact entry, alongside `requires_confirmation` and retry `next_band`.

#### Scenario: Live enum selects first enabled exact model and degrades when preferred model is missing
- **WHEN** `resolve --band routine --available "Gemini Hydrogen (High),Gemini Neon (High),Orchestrator (Neon)"` runs
- **THEN** resolution skips unavailable `Gemini Helium (High)` and returns `Gemini Hydrogen (High)` with `source: exact`, `requires_confirmation: false`, and `next_band: complex`

#### Scenario: Orchestrator entries are excluded for leaf subagents unless explicitly allowed
- **WHEN** a custom preference list includes `Orchestrator (Neon)` and `--allow-orchestrator` is omitted
- **THEN** resolution ignores `Orchestrator (Neon)` due to `exclude_patterns` and selects the next allowed model or fallback tier; when `--allow-orchestrator` is passed, `Orchestrator (Neon)` is eligible for exact matching

#### Scenario: Missing or non-matching live enum falls back cleanly to abstract tier
- **WHEN** `resolve --band complex` runs with no `--available` list or with only `inherit,flash_lite,flash,pro`
- **THEN** resolution returns `pro` with `source: fallback`, `requires_confirmation: false`, and `next_band: complex_high`

### Requirement: Policy CLI Show and Resolve Subcommands
`skills/apply-wave/scripts/model_policy.py` SHALL expose `show [--available <csv>] [--allow-orchestrator] [--layers]` and `resolve --band <name> [--available <csv>] [--allow-orchestrator]` supporting `--openspec-dir` and `--json`. `show` SHALL report `configured` state, active sources, target paths, resolved routing for all six bands, and optional layer provenance (`default`, `global`, `project`); `resolve` SHALL exit non-zero on unknown bands or invalid policies.

#### Scenario: Show reports unconfigured preview before first init and active layered sources afterward
- **WHEN** `model_policy.py show --available "<live-csv>"` runs before and after `init`
- **THEN** before `init` it reports `configured: false` with the built-in preview table and target editable path(s), and after `init` it reports `configured: true` with active source layer(s) and resolved models per band

#### Scenario: Show with --layers attributes every field to its originating layer
- **WHEN** `model_policy.py show --layers --json` runs with a global config and a sparse project override on `bands.complex.prefer`
- **THEN** the response reports `project` provenance for `bands.complex.prefer`, `global` provenance for fields inherited from the global file, and `default` provenance for fields falling back to built-in defaults

### Requirement: Built-In Named Presets Catalog
`skills/apply-wave/scripts/model_policy.py` SHALL define three built-in presets (`economy`, `balanced`, `quality`) upholding the strict `verifier` flagship floor and `ceiling` confirmation gate, exposed via `presets [--available <csv>] [--allow-orchestrator] [--json]`. `balanced` SHALL match `DEFAULT_POLICY`, `economy` SHALL shift implementation bands downward while keeping auto-dispatch, and `quality` SHALL shift them upward with 1-fail mechanical retry step-up.

#### Scenario: Presets command lists all three presets with live-enum resolution preview
- **WHEN** `model_policy.py presets --available "<live-csv>" --json` runs
- **THEN** it exits 0 and returns `economy`, `balanced`, and `quality` definitions together with each preset's resolved 6-band models, fallbacks, confirmation gates, and retry escalation thresholds

#### Scenario: Unknown preset name fails cleanly
- **WHEN** `model_policy.py init --global --preset nonexistent` runs
- **THEN** it exits non-zero with a clear diagnostic listing valid preset names (`economy`, `balanced`, `quality`) without touching disk

### Requirement: Structured Per-Field Policy Mutation and Unset Subcommands
`skills/apply-wave/scripts/model_policy.py` SHALL expose `set --global|--project <key> <value...> [--append | --remove] [--dry-run]` and `unset --global|--project <key> [--dry-run]` accepting dotted leaf paths (`bands.<band>.prefer|fallback|requires_confirmation`, `retry_escalation.<field>`, `exclude_patterns`) plus section-level `unset` (`bands.<band>`, `retry_escalation`, `exclude_patterns`), validating both the target layer and merged policy strictly before atomic write.

#### Scenario: Sparse project set writes only overridden fields and preserves global inheritance
- **WHEN** `model_policy.py set --project bands.complex.prefer "Gemini Neon (High)"` runs in a repo without `openspec/model-policy.yaml`
- **THEN** it creates `openspec/model-policy.yaml` containing only `version: 1` and `bands.complex.prefer`, passes strict merged validation, and inherits all other fields from global and built-in defaults

#### Scenario: List append and remove edit list keys without replacing unrelated entries
- **WHEN** `model_policy.py set --global bands.routine.prefer "Gemini Neon (Medium)" --append` runs followed by `--remove` of that same value
- **THEN** the list adds the entry without duplicating existing entries, removes it cleanly afterward, and refuses `--remove` if it would leave `bands.<band>.prefer` empty

#### Scenario: Unset removes leaf or whole-band overrides and deletes empty sparse project file
- **WHEN** `model_policy.py unset --project bands.complex` removes the last remaining override key in `openspec/model-policy.yaml`
- **THEN** `model_policy.py` deletes `openspec/model-policy.yaml` cleanly so the project reverts to pure global/default inheritance

#### Scenario: Invalid mutation or verifier downgrade fails before writing
- **WHEN** `model_policy.py set --project bands.verifier.fallback flash` or `set --global bands.verifier.prefer "Gemini Helium (High)"` runs
- **THEN** the command exits non-zero with a verifier-floor diagnostic and leaves all policy YAML files unchanged on disk

### Requirement: Policy Reset Subcommand
`skills/apply-wave/scripts/model_policy.py` SHALL expose `reset --global|--project [--preset <name>] [--delete] [--dry-run]` where `reset --project` deletes `openspec/model-policy.yaml` cleanly (or reports no-op if absent), and `reset --global` rewrites `~/.config/openspec-flow/model-policy.yaml` to the selected preset (default `balanced`) or deletes the global file when `--delete` is passed.

#### Scenario: Reset project deletes sparse override file cleanly
- **WHEN** `model_policy.py reset --project` runs while `openspec/model-policy.yaml` exists
- **THEN** it removes `openspec/model-policy.yaml` and reports the removed path; running with `--dry-run` reports the planned deletion without removing the file

#### Scenario: Reset global rewrites preset or deletes global config
- **WHEN** `model_policy.py reset --global --preset quality` runs
- **THEN** it atomically overwrites `~/.config/openspec-flow/model-policy.yaml` with the validated `quality` preset; when `reset --global --delete` runs, it removes the global file cleanly

### Requirement: Policy Diff and Dry-Run Simulation Subcommand
`skills/apply-wave/scripts/model_policy.py` SHALL expose `diff [--available <csv>] [--allow-orchestrator] [--json]` reporting every field where the effective policy or any active layer (`global`, `project`) differs from built-in defaults alongside live-enum vs. abstract-tier fallback resolution previews without writing any files.

#### Scenario: Diff highlights active global and project deviations from built-in defaults
- **WHEN** `model_policy.py diff --available "<live-csv>" --json` runs with a global preset and a sparse project override
- **THEN** it exits 0, lists each overridden key with its `default`, `global`, `project`, and `effective` values plus originating layer, and includes simulated resolved models for both the supplied `--available` list and abstract fallback tiers

### Requirement: Wave 1 Atomic Phase Decomposition
Wave 1 (`epic-3-configure-models-wave-1-policy-cli-mutations`) SHALL decompose into two sequential, independently testable Tier 3 phases carrying the `epic-3-configure-models-wave-1` prefix verbatim: `epic-3-configure-models-wave-1-phase-1-presets-and-mutations` and `epic-3-configure-models-wave-1-phase-2-attribution-diff-and-specs`.

#### Scenario: Wave 1 scaffolds two proposal-only phase handoffs
- **WHEN** Wave 1 Tier 2 planning completes
- **THEN** `epic-3-configure-models-wave-1-phase-1-presets-and-mutations` and `epic-3-configure-models-wave-1-phase-2-attribution-diff-and-specs` exist as proposal-only handoffs (`isPlanningComplete: false`) with Phase 2 depending on Phase 1
