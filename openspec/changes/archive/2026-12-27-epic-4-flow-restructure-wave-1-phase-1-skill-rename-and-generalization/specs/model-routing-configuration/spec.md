# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: Non-Intrusive Apply-Wave Cross-Link and Project-Policy Git Discipline`
- TO: `### Requirement: Non-Intrusive Apply-Flow Cross-Link and Project-Policy Git Discipline`

## MODIFIED Requirements

### Requirement: Structured Zero-Dependency Policy CLI Mutations and Presets
`skills/apply-flow/scripts/model_policy.py` SHALL remain in place using Python 3 standard library modules only, preserve full backward compatibility with `init`, `show`, `resolve`, and `validate`, and add structured commands for named presets (`economy`, `balanced`, `quality`), per-field mutations (`set`, `unset`), resets, and `--dry-run` previews that enforce strict schema and verifier-floor invariants before writing.

#### Scenario: Invalid mutation or verifier downgrade is rejected before writing disk files
- **WHEN** a user or skill invokes a mutation or preset command that would violate schema rules or downgrade `bands.verifier` below flagship floor
- **THEN** `model_policy.py` exits non-zero with an actionable diagnostic and leaves existing global and project policy YAML files untouched

### Requirement: Non-Intrusive Apply-Flow Cross-Link and Project-Policy Git Discipline
`skills/apply-flow/SKILL.md` onboarding and `README.md` SHALL cross-link `configure-models` as the dedicated customization path without replacing `apply-flow`'s lightweight first-run flow, and `configure-models` SHALL leave project `openspec/model-policy.yaml` edits uncommitted by default (preserving `apply-flow` Step 4's auto-commit denylist) unless the user explicitly approves a commit.

#### Scenario: Saving a project override does not auto-commit repository changes
- **WHEN** `configure-models` creates or updates `openspec/model-policy.yaml`
- **THEN** the file is written and strictly validated while remaining uncommitted in git unless the user explicitly chooses to commit it after reviewing changes
