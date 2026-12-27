# wave-naming-convention Specification

## Purpose

Defines the 3-tier epic-scoped OpenSpec change naming contract (`epic-<E>-<short-name>`, `epic-<E>-<short-name>-wave-<W>-<wave-slug>`, and `<wave-prefix>-phase-<P>-<phase-slug>`), including global epic numbering, per-epic wave numbering, and backwards-compatible parent-prefix derivation for legacy waves.

## Requirements

### Requirement: Global Sequential Epic Numbering
The `plan-waves` workflow SHALL name every new Tier 1 epic change `epic-<E>-<short-name>`, where `<E>` is a globally sequential positive integer across both active and archived changes and `<short-name>` is a concise kebab-case slug containing neither `wave-` nor `phase-`.

#### Scenario: First epic in a repository starts at epic-1
- **WHEN** an agent plans a new Tier 1 epic and neither `openspec/changes/` nor `openspec/changes/archive/` contains any `epic-<E>-*` directory (after stripping `YYYY-MM-DD-` archive prefixes)
- **THEN** the workflow names the new epic `epic-1-<short-name>` using a concise kebab-case slug without `wave-` or `phase-` segments

#### Scenario: Subsequent epic increments the highest existing epic number
- **WHEN** an agent plans a new Tier 1 epic and active or archived changes already include `epic-1-auth` and `2026-12-10-epic-2-billing`
- **THEN** the workflow names the new epic `epic-3-<short-name>` and never reuses an active or archived epic number

### Requirement: Epic-Scoped Sequential Wave Numbering
The `plan-waves` workflow SHALL scope Tier 2 wave numbering within its parent epic as `epic-<E>-<short-name>-wave-<W>-<wave-slug>`, starting at `W = 1` for every new epic and continuing from `max_W + 1` only when extending that same epic.

#### Scenario: New epic starts its waves at wave-1 even when other epics exist
- **WHEN** `epic-1-do-stuff` already has active or archived waves `epic-1-do-stuff-wave-1-do-this` and `epic-1-do-stuff-wave-2-do-that` (or legacy `wave-5-old` exists) and an agent scaffolds Tier 2 wave handoffs for a new `epic-2-do-stuff`
- **THEN** the workflow scaffolds `epic-2-do-stuff-wave-1-<wave-slug>` and `epic-2-do-stuff-wave-2-<wave-slug>` starting at `1` rather than continuing any other epic's or legacy wave number

#### Scenario: Extending an existing epic continues that epic's wave counter
- **WHEN** an agent adds a follow-up wave to an existing `epic-1-do-stuff` that already has active or archived waves through `epic-1-do-stuff-wave-2-do-that`
- **THEN** the workflow inspects active and archived `epic-1-do-stuff-wave-<W>-*` directories and names the new wave `epic-1-do-stuff-wave-3-<wave-slug>`

### Requirement: Parent-Derived Phase Naming with Legacy Compatibility
Both `plan-waves` (Tier 2 phase scaffolding) and `apply-flow` (Tier 3 phase resolution) SHALL derive `<wave-prefix>` directly from the parent wave's directory name and name child phases `<wave-prefix>-phase-<P>-<phase-slug>` starting at `P = 1` per wave.

#### Scenario: Epic-scoped wave scaffolds and resolves epic-prefixed phases
- **WHEN** Tier 2 decomposes `epic-1-do-stuff-wave-1-do-this` into atomic phases or `apply-flow` executes one of its phases
- **THEN** the child phases are named `epic-1-do-stuff-wave-1-phase-1-<phase-slug>`, `epic-1-do-stuff-wave-1-phase-2-<phase-slug>`, preserving the full `epic-1-do-stuff-wave-1` prefix without dropping `epic-1-do-stuff-`

#### Scenario: Existing legacy unprefixed wave preserves its unprefixed parent prefix
- **WHEN** Tier 2 decomposes an existing unprefixed legacy wave `wave-3-core-foundation` or `apply-flow` executes an existing `wave-3-phase-1-setup` change
- **THEN** the workflow derives `<wave-prefix>` as `wave-3` from the existing parent wave directory and resolves or scaffolds `wave-3-phase-<P>-<phase-slug>` without breaking in-flight legacy waves

### Requirement: Skill Discovery Triggers Match Epic-Scoped and Legacy Names
`plan-waves` frontmatter `description` SHALL express triggering conditions matching epic-scoped (`epic-<E>-...-wave-<W>-*`) and legacy unprefixed (`wave-<W>-*`) wave names, and `apply-flow` frontmatter `description` SHALL trigger narrowly when explicitly invoking `apply-flow` or `openspec apply` on any standalone OpenSpec change or wave phase (`epic-<E>-...-wave-<W>-phase-<P>-*` / legacy `wave-<W>-phase-<P>-*`) without summarizing internal workflow steps.

#### Scenario: Agent discovers skills on epic-scoped wave and phase names
- **WHEN** an agent encounters a proposal-only wave `epic-2-do-stuff-wave-1-do-this` or receives an explicit `apply-flow` / `openspec apply` request for a standalone change or phase `epic-2-do-stuff-wave-1-phase-1-setup`
- **THEN** `plan-waves` matches Tier 2 wave investigation and `apply-flow` matches explicit apply execution based on their frontmatter trigger descriptions
