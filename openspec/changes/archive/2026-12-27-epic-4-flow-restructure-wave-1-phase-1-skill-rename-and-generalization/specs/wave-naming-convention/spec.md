# Spec Delta

## MODIFIED Requirements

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
