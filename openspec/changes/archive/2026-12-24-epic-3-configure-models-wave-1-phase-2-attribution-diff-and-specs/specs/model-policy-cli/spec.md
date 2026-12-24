# Spec Delta

## MODIFIED Requirements

### Requirement: Policy CLI Show and Resolve Subcommands
`skills/apply-wave/scripts/model_policy.py` SHALL expose `show [--available <csv>] [--allow-orchestrator] [--layers]` and `resolve --band <name> [--available <csv>] [--allow-orchestrator]` supporting `--openspec-dir` and `--json`. `show` SHALL report `configured` state, active sources, target paths, resolved routing for all six bands, and optional layer provenance (`default`, `global`, `project`); `resolve` SHALL exit non-zero on unknown bands or invalid policies.

#### Scenario: Show reports unconfigured preview before first init and active layered sources afterward
- **WHEN** `model_policy.py show --available "<live-csv>"` runs before and after `init`
- **THEN** before `init` it reports `configured: false` with the built-in preview table and target editable path(s), and after `init` it reports `configured: true` with active source layer(s) and resolved models per band

#### Scenario: Show with --layers attributes every field to its originating layer
- **WHEN** `model_policy.py show --layers --json` runs with a global config and a sparse project override on `bands.complex.prefer`
- **THEN** the response reports `project` provenance for `bands.complex.prefer`, `global` provenance for fields inherited from the global file, and `default` provenance for fields falling back to built-in defaults

## ADDED Requirements

### Requirement: Policy Diff and Dry-Run Simulation Subcommand
`skills/apply-wave/scripts/model_policy.py` SHALL expose `diff [--available <csv>] [--allow-orchestrator] [--json]` reporting every field where the effective policy or any active layer (`global`, `project`) differs from built-in defaults alongside live-enum vs. abstract-tier fallback resolution previews without writing any files.

#### Scenario: Diff highlights active global and project deviations from built-in defaults
- **WHEN** `model_policy.py diff --available "<live-csv>" --json` runs with a global preset and a sparse project override
- **THEN** it exits 0, lists each overridden key with its `default`, `global`, `project`, and `effective` values plus originating layer, and includes simulated resolved models for both the supplied `--available` list and abstract fallback tiers
