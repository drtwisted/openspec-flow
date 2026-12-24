# model-routing-configuration Specification

## Purpose

Defines the cross-cutting contract for interactive global and per-project model-routing setup and fine-tuning via the `configure-models` skill, structured stdlib CLI mutation/preset/attribution extensions in `skills/apply-wave/scripts/model_policy.py`, sparse project overrides, multi-harness guidance, non-intrusive `apply-wave` integration, and the `epic-3-configure-models` 3-tier wave-to-phase cascade convention.

## Requirements

### Requirement: Dedicated Multi-Harness Configure-Models Skill
The plugin SHALL provide a standalone `configure-models` skill (`skills/configure-models/SKILL.md` and `skills/configure-models/agents/openai.yaml`) packaged cleanly across Antigravity, Claude Code, OpenCode, and Codex for interactive setup, inspection, and fine-tuning of global and per-project model-routing policies.

#### Scenario: User invokes configure-models to tune routing outside apply-wave
- **WHEN** a user invokes `configure-models` in any supported harness
- **THEN** the skill inspects active policy layers via `model_policy.py`, presents live routing status and tuning actions via native interactive prompting (with plain-text fallback), and executes validated updates without starting wave implementation

### Requirement: Structured Zero-Dependency Policy CLI Mutations and Presets
`skills/apply-wave/scripts/model_policy.py` SHALL remain in place using Python 3 standard library modules only, preserve full backward compatibility with `init`, `show`, `resolve`, and `validate`, and add structured commands for named presets (`economy`, `balanced`, `quality`), per-field mutations (`set`, `unset`), resets, and `--dry-run` previews that enforce strict schema and verifier-floor invariants before writing.

#### Scenario: Invalid mutation or verifier downgrade is rejected before writing disk files
- **WHEN** a user or skill invokes a mutation or preset command that would violate schema rules or downgrade `bands.verifier` below flagship floor
- **THEN** `model_policy.py` exits non-zero with an actionable diagnostic and leaves existing global and project policy YAML files untouched

### Requirement: Sparse Project Override Management and Clean Reset
Users SHALL be able to create, update, and selectively unset or reset project-scoped overrides in `openspec/model-policy.yaml` so only explicitly overridden bands or fields are written while all unspecified settings continue inheriting from `~/.config/openspec-flow/model-policy.yaml` and built-in defaults.

#### Scenario: Sparse project override modifies one field while preserving global inheritance
- **WHEN** a user overrides `bands.complex.prefer` in `openspec/model-policy.yaml` via the structured CLI or `configure-models` skill
- **THEN** `openspec/model-policy.yaml` writes only the overridden field and required version header, leaving other fields and bands to inherit dynamically from global defaults, and unsetting or resetting that override restores inheritance cleanly

### Requirement: Layer Attribution and Dry-Run Resolution Simulation
The policy CLI and `configure-models` skill SHALL attribute each effective band field and top-level setting to its originating layer (`default`, `global`, or `project`) and support dry-run simulation showing resolved models under live available enums as well as abstract-tier fallbacks (`flash_lite`, `flash`, `pro`, `inherit`).

#### Scenario: Inspecting effective policy reveals layer provenance and fallback behavior
- **WHEN** a user inspects or simulates routing with both global and sparse project overrides present
- **THEN** the output identifies which layer supplied each field and previews both exact live-enum selections and abstract-tier fallbacks without modifying any file on disk

### Requirement: Multi-Harness Routing Guidance
`skills/configure-models/SKILL.md` SHALL guide users appropriately for both Antigravity sessions exposing exact Gemini `Model (Effort)` picker entries and alternate harnesses or accounts (Claude Code, OpenCode, Codex, Workspace/Enterprise, partner models) that resolve via abstract fallback tiers (`flash_lite`, `flash`, `pro`, `inherit`).

#### Scenario: Harness without exact Gemini entries focuses tuning on fallback tiers and gates
- **WHEN** `configure-models` runs in an environment where no exact Gemini `Model (Effort)` enum entries are exposed
- **THEN** the skill explains that resolution uses each band's `fallback` tier, highlights `requires_confirmation` and `retry_escalation` tuning, and still allows pre-configuring `prefer` chains for future exact-enum sessions

### Requirement: Non-Intrusive Apply-Wave Cross-Link and Project-Policy Git Discipline
`skills/apply-wave/SKILL.md` onboarding and `README.md` SHALL cross-link `configure-models` as the dedicated customization path without replacing `apply-wave`'s lightweight first-run flow, and `configure-models` SHALL leave project `openspec/model-policy.yaml` edits uncommitted by default (preserving `apply-wave` Step 4's auto-commit denylist) unless the user explicitly approves a commit.

#### Scenario: Saving a project override does not auto-commit repository changes
- **WHEN** `configure-models` creates or updates `openspec/model-policy.yaml`
- **THEN** the file is written and strictly validated while remaining uncommitted in git unless the user explicitly chooses to commit it after reviewing changes

### Requirement: Epic-3 Wave and Phase Cascade Naming Contract
All child work under `epic-3-configure-models` SHALL follow the 3-tier just-in-time OpenSpec cascade using `epic-3-configure-models-wave-<W>-<wave-slug>` for Tier 2 waves (`W = 1..2`) and `epic-3-configure-models-wave-<W>-phase-<P>-<phase-slug>` for Tier 3 phases (`P = 1..K` per wave), scaffolding each next tier strictly as proposal-only handoffs.

#### Scenario: Tier 1 scaffolds proposal-only wave handoffs
- **WHEN** Tier 1 completes planning for `epic-3-configure-models`
- **THEN** Waves 1 and 2 exist under `openspec/changes/epic-3-configure-models-wave-<W>-<wave-slug>/` containing only `.openspec.yaml` and `proposal.md` (`isPlanningComplete: false`), with zero `*-phase-*` directories created prematurely

#### Scenario: Tier 2 decomposes a wave into verbatim-prefixed phase handoffs
- **WHEN** Tier 2 investigates `epic-3-configure-models-wave-<W>-<wave-slug>`
- **THEN** it scaffolds atomic proposal-only phases named `epic-3-configure-models-wave-<W>-phase-<P>-<phase-slug>` carrying the full `epic-3-configure-models-wave-<W>` prefix verbatim and resolves every wave open question before execution via `apply-wave`
