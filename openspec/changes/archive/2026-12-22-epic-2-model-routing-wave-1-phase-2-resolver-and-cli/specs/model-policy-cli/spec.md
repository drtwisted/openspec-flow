## ADDED Requirements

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
`skills/apply-wave/scripts/model_policy.py` SHALL expose `show [--available <csv>] [--allow-orchestrator]` and `resolve --band <name> [--available <csv>] [--allow-orchestrator]` supporting `--openspec-dir` and `--json`, where `show` reports `configured` state, active layer sources, editable target paths, and resolved routing for all six bands, and `resolve` exits non-zero on unknown bands or invalid active policy files.

#### Scenario: Show reports unconfigured preview before first init and active layered sources afterward
- **WHEN** `model_policy.py show --available "<live-csv>"` runs before and after `init`
- **THEN** before `init` it reports `configured: false` with the built-in preview table and target editable path(s), and after `init` it reports `configured: true` with active source layer(s) and resolved models per band
