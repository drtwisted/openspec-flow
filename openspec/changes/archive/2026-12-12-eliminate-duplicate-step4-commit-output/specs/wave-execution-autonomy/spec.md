# Spec Delta

## MODIFIED Requirements

### Requirement: Objective Step 4 Simple Commit Plan Auto-Commit
The `apply-wave` workflow SHALL auto-execute local-only Conventional Commits in Step 4 without waiting for user approval ONLY when the working tree matches the simple commit footprint, and SHALL stop for explicit approval on any non-simple change without reprinting already-presented Commit Plans or unattended decision digests after approval.

#### Scenario: Simple phase commit footprint qualifies for unattended local commit
- **WHEN** Step 2 returned a fresh `VERDICT: PASS` with zero gaps, Step 3 archive/sync and strict decision validation succeeded, the working tree contains zero unrelated or pre-existing dirty files, all touched paths are strictly planned source files, related tests, and related OpenSpec artifacts (`openspec/changes/`, `openspec/specs/`, `openspec/decisions/`), and no deletions or renames occur outside OpenSpec archive moves
- **THEN** the workflow records an `unattended` (`actor: agent`, `stage: commit`) decision before committing, executes the ordered local-only Conventional Commits without pushing or tagging, verifies a clean git status, and prints the executed Commit Plan alongside a digest of all `unattended` decisions

#### Scenario: Non-simple changes force explicit user Commit Plan approval
- **WHEN** uncommitted changes include pre-existing unrelated files, dependency/manifest/lockfile edits, CI/CD workflows, packaging/install scripts, agent/repo configuration, deletions/renames outside archive moves, or any push/tag intent
- **THEN** the workflow MUST stop, present the formatted Commit Plan and `unattended` decision digest, wait for explicit user approval, record the human approval or adjustments as an `attended` (`actor: human`, `stage: commit`) decision before committing, execute the approved commits, and report only a concise commit confirmation (executed commit SHAs and subjects, clean working tree status, and a brief delta note only if the user requested adjustments) without re-running the unattended decision summary or reprinting the already-presented Commit Plan or unattended decision digest

### Requirement: Sibling Skill Synchronization
The `plan-waves` skill SHALL remain synchronized with `apply-wave` so its Tier 3 workflow diagram reflects autonomous gates and split Step 4 post-commit reporting, its Tier 1 and Tier 2 planning workflows record explore and planning decisions using the shared decision utility, and Tier 1/2 post-approval commit confirmations avoid reprinting already-approved Commit Plans.

#### Scenario: Tier 1 and Tier 2 planning records decisions via shared utility
- **WHEN** an agent runs Tier 1 Epic planning or Tier 2 Wave planning using `plan-waves`
- **THEN** the skill directs recording both attended human decisions and session/change planning decisions with the bundled decision utility and displays the updated Tier 3 autonomous + decision-tracked flow (including distinct auto-commit vs. post-approval Step 4 handoff outputs) in its workflow diagram

#### Scenario: Tier 1 and Tier 2 post-approval commit confirmation avoids reprinting the Commit Plan
- **WHEN** the user approves a Tier 1 or Tier 2 Commit Plan in `plan-waves` and the workflow executes the approved commits
- **THEN** the workflow reports only concise executed commit SHAs, commit subjects, clean working tree status, and any brief adjustment note without reprinting the already-approved Commit Plan
