# Spec Delta

## ADDED Requirements

### Requirement: Step 2 User's Manual Sync and Step 3 Combined Independent Verification
`apply-flow` SHALL execute Steps 0–5, inserting Step 2 (User's Manual Sync) before Step 3 (Combined Independent Verification). Step 2 SHALL resolve `docs:` via `flow_config.py`, auto-skip `internal-only` changes when `exclude_internal: true`, adopt greenfield/brownfield templates in one picker turn on first run, dispatch a `writer_band` subagent for user-facing changes, and require Step 3's verifier to audit `Manual:` accuracy and skips.

#### Scenario: Internal-only change auto-skips Step 2 under ask mode with Step 3 verifier sanity check
- **WHEN** `docs.capture` resolves to `ask` with `exclude_internal: true` and a change modifies only internal refactoring, unit tests, or benchmark maintenance with zero user-facing behavior changes
- **THEN** Step 2 records an `unattended` (`actor: agent`) skip rationale without prompting the user or editing `manual_dir`, and the Step 3 independent verifier reports `Manual: SKIP verified (internal-only)` before issuing `VERDICT: PASS`

#### Scenario: User-facing change updates per-topic manual and is verified by Step 3
- **WHEN** `docs.capture` is `implicit` (or confirmed under `ask`) and a change alters user-facing commands, workflows, or configuration
- **THEN** Step 2 dispatches a `writer_band` subagent to update affected topic pages and `index_file` under `manual_dir` following `template_path`, and the Step 3 independent verifier audits the manual against the real diff and tests before issuing `VERDICT: PASS`

### Requirement: Wave 3 Atomic Phase Decomposition for User Manual Docs
Wave 3 (`epic-4-flow-restructure-wave-3-user-manual-docs`) SHALL decompose into three sequential, independently testable Tier 3 phases carrying the `epic-4-flow-restructure-wave-3` prefix verbatim: `epic-4-flow-restructure-wave-3-phase-1-flow-config-cli-and-tests`, `epic-4-flow-restructure-wave-3-phase-2-apply-flow-user-manual-step`, and `epic-4-flow-restructure-wave-3-phase-3-benchmarks-and-plugin-sync`.

#### Scenario: Wave 3 scaffolds three proposal-only phase handoffs
- **WHEN** Wave 3 Tier 2 planning completes
- **THEN** all three `epic-4-flow-restructure-wave-3-phase-<P>-<slug>` directories exist as proposal-only handoffs (`isPlanningComplete: false`) with Phase 2 depending on Phase 1 and Phase 3 depending on Phase 2

## MODIFIED Requirements

### Requirement: Objective Step 4 Simple Commit Plan Auto-Commit
The `apply-flow` workflow SHALL auto-execute local-only Conventional Commits in Step 5 (Commit Plan Gate) ONLY when the working tree matches the simple footprint (including routine `manual_dir` topic pages), and SHALL stop for explicit approval on any non-simple change (including `openspec/model-policy.yaml`, `openspec/flow-config.yaml`, and `template_path`) without reprinting Commit Plans or digests afterward.

#### Scenario: Simple phase commit footprint qualifies for unattended local commit
- **WHEN** Step 3 returned a fresh `VERDICT: PASS` with zero gaps, Step 4 archive/sync and strict decision validation succeeded, the working tree contains zero unrelated or pre-existing dirty files, all touched paths are strictly planned source files, related tests, routine topic pages inside `manual_dir`, and related OpenSpec artifacts (`openspec/changes/`, `openspec/specs/`, `openspec/decisions/`, excluding `openspec/model-policy.yaml`, `openspec/flow-config.yaml`, and `template_path`), and no deletions or renames occur outside OpenSpec archive moves
- **THEN** Step 5 records an `unattended` (`actor: agent`, `stage: commit`) decision before committing, executes the ordered local-only Conventional Commits without pushing or tagging, verifies a clean git status, and prints the executed Commit Plan alongside a digest of all `unattended` decisions

#### Scenario: Non-simple changes force explicit user Commit Plan approval
- **WHEN** uncommitted changes include pre-existing unrelated files, `openspec/model-policy.yaml`, `openspec/flow-config.yaml`, the configured project doc template (`template_path`), dependency/manifest/lockfile edits, CI/CD workflows, packaging/install scripts, agent/repo configuration, deletions/renames outside archive moves, or any push/tag intent
- **THEN** Step 5 MUST stop, present the formatted Commit Plan and `unattended` decision digest, wait for explicit user approval, record the human approval or adjustments as an `attended` (`actor: human`, `stage: commit`) decision before committing, execute the approved commits, and report only concise SHAs/subjects and clean status without reprinting the Commit Plan or digest

### Requirement: Sibling Skill Synchronization
`plan-waves` SHALL stay synchronized with `apply-flow` via a concise Tier 3 summary (Steps 0–5 covering policy routing, Step 2 User's Manual sync, Step 3 combined verifier, Step 4 archive/sync, and split Step 5 commit reporting) and with `plan-roadmap` via optional Tier 0 roadmap link/complete hooks, record Tier 1/2 decisions via `skills/apply-flow/scripts/decisions.py`, avoid reprinting confirmed plans across interactive gates, and share the epic-scoped naming contract.

#### Scenario: Tier 1 and Tier 2 planning records decisions via shared utility
- **WHEN** an agent runs Tier 1 Epic planning or Tier 2 Wave planning using `plan-waves`
- **THEN** the skill directs recording both attended human decisions and session/change planning decisions with the bundled decision utility in `skills/apply-flow/scripts/decisions.py` and displays a concise, synchronized Tier 3 Steps 0–5 summary (including User's Manual sync, combined verification, and split Step 5 reporting) in its workflow diagram

#### Scenario: Tier 1 and Tier 2 post-approval commit confirmation avoids reprinting the Commit Plan
- **WHEN** the user approves a Tier 1 or Tier 2 Commit Plan in `plan-waves` and the workflow executes the approved commits
- **THEN** the workflow reports only concise executed commit SHAs, commit subjects, clean working tree status, and any brief adjustment note without reprinting the already-approved Commit Plan

#### Scenario: Sibling skills share epic-scoped wave and phase naming conventions
- **WHEN** an agent transitions from Tier 2 wave planning in `plan-waves` to Tier 3 phase execution in `apply-flow`
- **THEN** both skills use the identical `epic-<E>-<short-name>-wave-<W>-phase-<P>-<phase-slug>` naming contract, derive `<wave-prefix>` from the parent wave (supporting legacy `wave-<W>-*` waves), and reference `apply-flow` consistently
