# Spec Delta

## ADDED Requirements

### Requirement: Interactive Gate Post-Alignment Non-Echo Guardrails
All interactive stop/approval gates across `apply-wave` (Step 0 Explore-First Gate, Pre-Step 1 Execution Plan Gate, Step 4 Commit Plan Gate) and `plan-waves` (Tier 1/2 Explore-First Gate, Tier 1/2 Commit Plan Gate) SHALL include an explicit post-alignment or post-confirmation non-echo rule prohibiting reprinting already-presented option tables, plans, or digests while preserving brief delta notes for user-requested adjustments.

#### Scenario: Interactive explore or execution plan approval avoids cross-turn reprinting
- **WHEN** a user aligns during `apply-wave` Step 0 interactive explore, confirms a Pre-Step 1 Execution Plan, or aligns/confirms the `plan-waves` Tier 1/2 Explore-First Gate (interactive or fast-path)
- **THEN** the workflow records the attended decision and proceeds directly without reprinting already-presented explore option tables, trade-off matrices, fast-path summaries, or Execution Plans, emitting only a brief delta note if the user requested adjustments

#### Scenario: Benchmark harness verifies 5/5 interactive gate non-echo coverage
- **WHEN** `python3 tests/token_benchmark.py --check` evaluates Surface 4 interactive gates and Effectiveness-First structural anchors after Wave 2
- **THEN** all 5 interactive gates report `has_no_reprint_rule: true` (`gates_without_no_reprint_rule: 0`) and stripping any gate's non-echo rule causes `--check` to fail

### Requirement: Single-File Skill Compaction Without Weakened Invariants
Both `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` SHALL remain single-file skills in Wave 2 (without extracting `references/*.md` files that add runtime file-read round-trips) while removing intra-file and cross-skill prose duplication, retaining high-signal anti-drift rationalizations and red flags, and passing multi-harness plugin validation and hardened benchmark invariant checks.

#### Scenario: Single-file compaction reduces Surface 1 footprint with zero added round-trips
- **WHEN** Wave 2 removes duplicated diagrams, repeated `$DECISIONS_CLI add` flag blocks, verbatim step restatements in Rationalizations/Red Flags, and redundant Naming/Explore prose across both skills
- **THEN** `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` reduce Surface 1 token footprint measurably without introducing `references/*.md` runtime reads, and `sync_plugin.py`, `validate_plugin.py --strict`, `package_codex.py --check`, and `token_benchmark.py --check` all pass

#### Scenario: Commit approval invariant anchors directly to the authoritative Commit Plan step
- **WHEN** `tests/token_benchmark.py --check` evaluates the `plan-waves` Commit Plan approval anchor
- **THEN** the invariant matches the authoritative Commit Plan step in `skills/plan-waves/SKILL.md` rather than depending on a Rationalizations table row

## MODIFIED Requirements

### Requirement: Sibling Skill Synchronization
The `plan-waves` skill SHALL remain synchronized with `apply-wave` via a concise Tier 3 workflow summary reflecting autonomous gates and split Step 4 post-commit reporting, record Tier 1 and Tier 2 explore and planning decisions using the shared decision utility, avoid reprinting already-confirmed plans or explore summaries across all interactive gates, and enforce the same epic-scoped wave/phase naming contract and parent-prefix derivation.

#### Scenario: Tier 1 and Tier 2 planning records decisions via shared utility
- **WHEN** an agent runs Tier 1 Epic planning or Tier 2 Wave planning using `plan-waves`
- **THEN** the skill directs recording both attended human decisions and session/change planning decisions with the bundled decision utility and displays a concise, synchronized Tier 3 autonomous + decision-tracked summary (including distinct auto-commit vs. post-approval Step 4 handoff outputs) in its workflow diagram

#### Scenario: Tier 1 and Tier 2 post-approval commit confirmation avoids reprinting the Commit Plan
- **WHEN** the user approves a Tier 1 or Tier 2 Commit Plan in `plan-waves` and the workflow executes the approved commits
- **THEN** the workflow reports only concise executed commit SHAs, commit subjects, clean working tree status, and any brief adjustment note without reprinting the already-approved Commit Plan

#### Scenario: Sibling skills share epic-scoped wave and phase naming conventions
- **WHEN** an agent transitions from Tier 2 wave planning in `plan-waves` to Tier 3 phase execution in `apply-wave`
- **THEN** both skills use the identical `epic-<E>-<short-name>-wave-<W>-phase-<P>-<phase-slug>` naming contract, derive `<wave-prefix>` from the parent wave (supporting legacy `wave-<W>-*` waves), and match both forms in their frontmatter discovery descriptions
