# Spec Delta

## MODIFIED Requirements

### Requirement: Policy CLI Init and Validate Subcommands
`skills/apply-wave/scripts/model_policy.py` SHALL expose `init [--global | --project] [--preset <name>] [--force] [--dry-run]` and `validate [--path <file> | --all] [--strict]` with global `--openspec-dir` and `--json` flags, returning deterministic non-zero exit codes on errors.

#### Scenario: Init writes a commented valid YAML config and refuses accidental overwrite without --force
- **WHEN** `model_policy.py init --global` (or `--project`) runs on an absent target file
- **THEN** it creates parent directories, writes the commented balanced default YAML, validates it in-process, and prints the written path; re-running without `--force` exits non-zero without clobbering user edits

#### Scenario: Init supports named presets and non-mutating dry-run previews
- **WHEN** `model_policy.py init --global --preset economy --dry-run --json` runs
- **THEN** it validates the rendered `economy` preset YAML in-process, emits the target path and preview payload without creating or modifying any file on disk, and exits 0

## ADDED Requirements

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
