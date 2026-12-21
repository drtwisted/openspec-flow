# Spec Delta

## ADDED Requirements

### Requirement: Single-File Skill Compaction Without Weakened Invariants
Both `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` SHALL remain single-file skills without extracting `references/*.md` files that add runtime file-read round-trips, while removing intra-file and cross-skill prose duplication, retaining high-signal anti-drift rationalizations and red flags, and passing multi-harness plugin validation and benchmark invariant checks.

#### Scenario: Single-file compaction reduces Surface 1 footprint with zero added round-trips
- **WHEN** `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` are compacted in place by removing duplicated workflow diagrams, repeated `$DECISIONS_CLI add` flag blocks, verbatim step restatements in Rationalizations and Red Flags, and redundant Naming/Explore prose
- **THEN** Surface 1 token footprint decreases measurably without adding `references/*.md` runtime reads, and `tests/token_benchmark.py --check`, `unittest`, `scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, and `scripts/package_codex.py --check` all pass

#### Scenario: Commit approval invariant anchors directly to the authoritative Commit Plan step
- **WHEN** `tests/token_benchmark.py --check` evaluates the `plan-waves` Commit Plan approval anchor
- **THEN** the authoritative Commit Plan step in `skills/plan-waves/SKILL.md` directly satisfies the mandatory approval-before-commit regex rather than relying on a Rationalizations table row

## MODIFIED Requirements

### Requirement: Sibling Skill Synchronization
The `plan-waves` skill SHALL remain synchronized with `apply-wave` via a concise Tier 3 workflow summary reflecting autonomous gates and split Step 4 post-commit reporting, record Tier 1 and Tier 2 explore and planning decisions using the shared decision utility, avoid reprinting already-approved Tier 1/2 Commit Plans, and enforce the same epic-scoped wave/phase naming contract and parent-prefix derivation.

#### Scenario: Tier 1 and Tier 2 planning records decisions via shared utility
- **WHEN** an agent runs Tier 1 Epic planning or Tier 2 Wave planning using `plan-waves`
- **THEN** the skill directs recording both attended human decisions and session/change planning decisions with the bundled decision utility and displays a concise, synchronized Tier 3 autonomous + decision-tracked summary (including distinct auto-commit vs. post-approval Step 4 handoff outputs) in its workflow diagram

#### Scenario: Tier 1 and Tier 2 post-approval commit confirmation avoids reprinting the Commit Plan
- **WHEN** the user approves a Tier 1 or Tier 2 Commit Plan in `plan-waves` and the workflow executes the approved commits
- **THEN** the workflow reports only concise executed commit SHAs, commit subjects, clean working tree status, and any brief adjustment note without reprinting the already-approved Commit Plan

#### Scenario: Sibling skills share epic-scoped wave and phase naming conventions
- **WHEN** an agent transitions from Tier 2 wave planning in `plan-waves` to Tier 3 phase execution in `apply-wave`
- **THEN** both skills use the identical `epic-<E>-<short-name>-wave-<W>-phase-<P>-<phase-slug>` naming contract, derive `<wave-prefix>` from the parent wave (supporting legacy `wave-<W>-*` waves), and match both forms in their frontmatter discovery descriptions
