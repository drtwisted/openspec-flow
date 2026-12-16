# Spec Delta

## MODIFIED Requirements

### Requirement: Sibling Skill Synchronization
The `plan-waves` skill SHALL remain synchronized with `apply-wave` so its Tier 3 workflow diagram reflects autonomous gates and split Step 4 post-commit reporting, its Tier 1 and Tier 2 planning workflows record explore and planning decisions using the shared decision utility, Tier 1/2 post-approval commit confirmations avoid reprinting already-approved Commit Plans, and both skills enforce the same epic-scoped wave/phase naming contract and parent-prefix derivation.

#### Scenario: Tier 1 and Tier 2 planning records decisions via shared utility
- **WHEN** an agent runs Tier 1 Epic planning or Tier 2 Wave planning using `plan-waves`
- **THEN** the skill directs recording both attended human decisions and session/change planning decisions with the bundled decision utility and displays the updated Tier 3 autonomous + decision-tracked flow (including distinct auto-commit vs. post-approval Step 4 handoff outputs) in its workflow diagram

#### Scenario: Tier 1 and Tier 2 post-approval commit confirmation avoids reprinting the Commit Plan
- **WHEN** the user approves a Tier 1 or Tier 2 Commit Plan in `plan-waves` and the workflow executes the approved commits
- **THEN** the workflow reports only concise executed commit SHAs, commit subjects, clean working tree status, and any brief adjustment note without reprinting the already-approved Commit Plan

#### Scenario: Sibling skills share epic-scoped wave and phase naming conventions
- **WHEN** an agent transitions from Tier 2 wave planning in `plan-waves` to Tier 3 phase execution in `apply-wave`
- **THEN** both skills use the identical `epic-<E>-<short-name>-wave-<W>-phase-<P>-<phase-slug>` naming contract, derive `<wave-prefix>` from the parent wave (supporting legacy `wave-<W>-*` waves), and match both forms in their frontmatter discovery descriptions
