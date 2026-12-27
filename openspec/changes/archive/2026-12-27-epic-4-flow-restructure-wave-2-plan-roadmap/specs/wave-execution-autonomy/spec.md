# Spec Delta

## ADDED Requirements

### Requirement: Optional Roadmap Link and Completion Hooks in Plan-Waves
`skills/plan-waves/SKILL.md` SHALL integrate optionally with `skills/plan-roadmap/scripts/roadmap.py` so Tier 1 links promoted `RE-*` items via `roadmap.py epic link <RE-ID> --change <epic>` and Tier 2 epic archival runs `roadmap.py epic complete --change <epic>`, while silently no-oping whenever `openspec/roadmap/roadmap.yaml` does not exist.

#### Scenario: Repository with roadmap links and completes RE-epic automatically across Tiers 1 and 2
- **WHEN** `plan-waves` promotes a roadmap epic `RE-001` into `epic-5-auth` in Tier 1 and later archives `epic-5-auth` upon completing its final wave in Tier 2
- **THEN** `plan-waves` runs `roadmap.py epic link RE-001 --change epic-5-auth` in Tier 1, runs `roadmap.py epic complete --change epic-5-auth` upon epic archival in Tier 2, and validates via `roadmap.py validate --strict`

#### Scenario: Repository without roadmap runs plan-waves with zero roadmap noise
- **WHEN** `plan-waves` runs in a repository where `openspec/roadmap/roadmap.yaml` is absent
- **THEN** `plan-waves` skips all `roadmap.py` invocations silently and executes Tier 1 and Tier 2 identically to standalone epic/wave workflows

### Requirement: Wave 2 Atomic Phase Decomposition for Plan-Roadmap
Wave 2 (`epic-4-flow-restructure-wave-2-plan-roadmap`) SHALL decompose into three sequential, independently testable Tier 3 phases carrying the `epic-4-flow-restructure-wave-2` prefix verbatim: `epic-4-flow-restructure-wave-2-phase-1-roadmap-cli-and-tests`, `epic-4-flow-restructure-wave-2-phase-2-skill-and-plan-waves-integration`, and `epic-4-flow-restructure-wave-2-phase-3-benchmarks-and-plugin-sync`.

#### Scenario: Wave 2 scaffolds three proposal-only phase handoffs
- **WHEN** Wave 2 Tier 2 planning completes
- **THEN** all three `epic-4-flow-restructure-wave-2-phase-<P>-<slug>` directories exist as proposal-only handoffs (`isPlanningComplete: false`) with Phase 2 depending on Phase 1 and Phase 3 depending on Phase 2

## MODIFIED Requirements

### Requirement: Sibling Skill Synchronization
`plan-waves` SHALL stay synchronized with `apply-flow` via a concise Tier 3 summary (policy routing, autonomous gates, split Step 4 reporting) and with `plan-roadmap` via optional Tier 0 roadmap link/complete hooks, record Tier 1/2 decisions via `skills/apply-flow/scripts/decisions.py`, avoid reprinting confirmed plans across interactive gates, and share the epic-scoped naming contract.

#### Scenario: Tier 1 and Tier 2 planning records decisions via shared utility
- **WHEN** an agent runs Tier 1 Epic planning or Tier 2 Wave planning using `plan-waves`
- **THEN** the skill directs recording both attended human decisions and session/change planning decisions with the bundled decision utility in `skills/apply-flow/scripts/decisions.py` and displays a concise, synchronized Tier 3 autonomous + policy-routed + decision-tracked summary (including distinct auto-commit vs. post-approval Step 4 handoff outputs) in its workflow diagram

#### Scenario: Tier 1 and Tier 2 post-approval commit confirmation avoids reprinting the Commit Plan
- **WHEN** the user approves a Tier 1 or Tier 2 Commit Plan in `plan-waves` and the workflow executes the approved commits
- **THEN** the workflow reports only concise executed commit SHAs, commit subjects, clean working tree status, and any brief adjustment note without reprinting the already-approved Commit Plan

#### Scenario: Sibling skills share epic-scoped wave and phase naming conventions
- **WHEN** an agent transitions from Tier 2 wave planning in `plan-waves` to Tier 3 phase execution in `apply-flow`
- **THEN** both skills use the identical `epic-<E>-<short-name>-wave-<W>-phase-<P>-<phase-slug>` naming contract, derive `<wave-prefix>` from the parent wave (supporting legacy `wave-<W>-*` waves), and reference `apply-flow` consistently
