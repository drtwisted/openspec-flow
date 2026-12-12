# wave-execution-autonomy Specification

## Purpose

Defines objective, ecosystem-agnostic auto-proceed criteria, hard-stop escalation triggers, unattended decision digests, and cross-skill alignment for autonomous wave phase execution in OpenSpec workflows.

## Requirements

### Requirement: Objective Step 0 Explore Gate Auto-Proceed
The `executing-wave-phases` workflow SHALL auto-proceed past the Step 0 Explore-First Gate without waiting for user input when the parent wave has settled all contracts, scope boundaries, and open questions, and SHALL record an unattended planning decision explaining why.

#### Scenario: Settled parent wave qualifies for unattended planning
- **WHEN** a phase has `isPlanningComplete: false`, zero unsettled open questions, settled upstream contracts and file scope in the parent wave, and no breaking public API or new external dependency introductions
- **THEN** the workflow records an `unattended` (`actor: agent`, `stage: planning`) decision citing the upstream contracts and proceeds directly to authoring and strictly validating `specs/`, `design.md`, and `tasks.md`

#### Scenario: Unsettled ambiguity forces interactive explore
- **WHEN** a phase has any unsettled open question, conflicting upstream contract, new external dependency, or breaking API/scope change
- **THEN** the workflow MUST stop and enter interactive `openspec-explore`, recording every resulting human decision as `attended` (`actor: human` or `joint`) before authoring planning files

### Requirement: Deterministic Pre-Step 1 Execution Plan Auto-Dispatch
The `executing-wave-phases` workflow SHALL auto-dispatch Step 1 implementation using the deterministic Hybrid rule without pausing for user confirmation when task dependencies and file scopes are unambiguous, and SHALL record the dispatch decision.

#### Scenario: Standard phase qualifies for Hybrid auto-dispatch
- **WHEN** `tasks.md` is strictly valid and either fits a single lower-tier implementer (`<= 5` sequential tasks) or splits cleanly into disjoint parallel task groups without tier overrides
- **THEN** the workflow records an `unattended` (`actor: agent`, `stage: dispatch`) decision capturing the split and model tiers and dispatches Step 1 implementer subagent(s) immediately

#### Scenario: Ambiguous task overlap or tier override pauses for confirmation
- **WHEN** parallel tracks share overlapping files or require non-default model tier overrides not requested by the user
- **THEN** the workflow MUST present the Execution Plan and wait for explicit user confirmation, recording the confirmed choice as `attended`

### Requirement: Unattended OpenSpec Skill CLI Fallback with Hard CLI Stop
The `executing-wave-phases` workflow SHALL automatically fall back to the working `openspec` CLI when an `openspec-*` skill file cannot be read, recording an unattended decision, while continuing to hard-stop whenever the `openspec` CLI itself is unavailable or fails.

#### Scenario: Unreadable openspec sub-skill with working CLI
- **WHEN** an `openspec-*` `SKILL.md` cannot be read but `openspec` CLI commands execute cleanly
- **THEN** the workflow records an `unattended` (`actor: agent`) decision documenting the CLI fallback, notifies implementer subagents explicitly, and proceeds with all inline gates enforced

#### Scenario: Missing or broken openspec CLI
- **WHEN** the `openspec` CLI binary is missing, broken, or exits with an unexpected operational failure
- **THEN** the workflow MUST stop immediately, notify the user, and wait for explicit direction before continuing

### Requirement: Objective Step 4 Simple Commit Plan Auto-Commit
The `executing-wave-phases` workflow SHALL auto-execute local-only Conventional Commits in Step 4 without waiting for user approval ONLY when the working tree matches the simple commit footprint, and SHALL stop for explicit approval on any non-simple change.

#### Scenario: Simple phase commit footprint qualifies for unattended local commit
- **WHEN** Step 2 returned a fresh `VERDICT: PASS` with zero gaps, Step 3 archive/sync and strict decision validation succeeded, the working tree contains zero unrelated or pre-existing dirty files, all touched paths are strictly planned source files, related tests, and related OpenSpec artifacts (`openspec/changes/`, `openspec/specs/`, `openspec/decisions/`), and no deletions or renames occur outside OpenSpec archive moves
- **THEN** the workflow records an `unattended` (`actor: agent`, `stage: commit`) decision before committing, executes the ordered local-only Conventional Commits without pushing or tagging, verifies a clean git status, and prints the executed Commit Plan alongside a digest of all `unattended` decisions

#### Scenario: Non-simple changes force explicit user Commit Plan approval
- **WHEN** uncommitted changes include pre-existing unrelated files, dependency/manifest/lockfile edits, CI/CD workflows, packaging/install scripts, agent/repo configuration, deletions/renames outside archive moves, or any push/tag intent
- **THEN** the workflow MUST stop, present the formatted Commit Plan and `unattended` decision digest, wait for explicit user approval, and record the human approval or adjustments as an `attended` (`actor: human`, `stage: commit`) decision before committing

### Requirement: Mandatory Recording of Attended and Unattended Decisions
Both `executing-wave-phases` and `planning-epic-waves` SHALL require recording every substantive planning, execution, verification, archive, commit, and human decision via the bundled decision utility, and Step 2 verification SHALL validate the decision store strictly.

#### Scenario: Human directive or explore choice is recorded
- **WHEN** the user answers an explore question, overrides an execution plan, adjusts a commit plan, approves a descope, or gives a substantive directive during a session
- **THEN** the workflow MUST record that choice with `mode: attended` and `actor: human` (or `joint`) via the decision utility

#### Scenario: Step 2 verifier audits decision tracking completeness and validity
- **WHEN** the independent higher-tier verifier runs Step 2 on a phase
- **THEN** the verifier MUST execute strict decision validation on the phase and verify that key planning, dispatch, implementation, and human decisions are recorded before returning `VERDICT: PASS`

### Requirement: Sibling Skill Synchronization
The `planning-epic-waves` skill SHALL remain synchronized with `executing-wave-phases` so its Tier 3 workflow diagram reflects autonomous gates and its Tier 1 and Tier 2 planning workflows record explore and planning decisions using the shared decision utility.

#### Scenario: Tier 1 and Tier 2 planning records decisions via shared utility
- **WHEN** an agent runs Tier 1 Epic planning or Tier 2 Wave planning using `planning-epic-waves`
- **THEN** the skill directs recording both attended human decisions and session/change planning decisions with the bundled decision utility and displays the updated Tier 3 autonomous + decision-tracked flow in its workflow diagram
