## MODIFIED Requirements

### Requirement: Deterministic Pre-Step 1 Execution Plan Auto-Dispatch
The `apply-wave` workflow SHALL classify each Step 1 implementation track into a signal-grounded capability band (`mechanical`, `routine`, `complex`, `complex_high`, or `ceiling`), resolve its model via `model_policy.py resolve`, and auto-dispatch without pausing for user confirmation when task dependencies and file scopes are unambiguous and no track crosses into a confirmation-required (`ceiling`) band, recording the dispatch decision via `decisions.py`.

#### Scenario: Standard phase qualifies for Hybrid auto-dispatch
- **WHEN** `tasks.md` is strictly valid and each single or disjoint parallel track resolves to an auto-dispatchable band (`mechanical`, `routine`, `complex`, or `complex_high` with `requires_confirmation: false`)
- **THEN** the workflow records an `unattended` (`actor: agent`, `stage: dispatch`) decision capturing the split, bands, resolved models, and source (`exact` or `fallback`), and dispatches Step 1 implementer subagent(s) immediately

#### Scenario: Ambiguous task overlap or tier override pauses for confirmation
- **WHEN** parallel tracks share overlapping files, ordering is ambiguous, or any track resolves to a confirmation-required band (`ceiling`, such as `Neon XHigh` or `Carbon`) or unrequested override not already requested by the user
- **THEN** the workflow MUST present the Execution Plan with band/model rationale in the message body and wait for explicit user confirmation via the native picker (plain-text fallback), recording the confirmed choice as `attended`

### Requirement: Objective Step 4 Simple Commit Plan Auto-Commit
The `apply-wave` workflow SHALL auto-execute local-only Conventional Commits in Step 4 without waiting for user approval ONLY when the working tree matches the simple commit footprint, and SHALL stop for explicit approval on any non-simple change (including project-scoped `openspec/model-policy.yaml` changes) without reprinting already-presented Commit Plans or unattended decision digests after approval.

#### Scenario: Simple phase commit footprint qualifies for unattended local commit
- **WHEN** Step 2 returned a fresh `VERDICT: PASS` with zero gaps, Step 3 archive/sync and strict decision validation succeeded, the working tree contains zero unrelated or pre-existing dirty files, all touched paths are strictly planned source files, related tests, and related OpenSpec artifacts (`openspec/changes/`, `openspec/specs/`, `openspec/decisions/`, excluding `openspec/model-policy.yaml`), and no deletions or renames occur outside OpenSpec archive moves
- **THEN** the workflow records an `unattended` (`actor: agent`, `stage: commit`) decision before committing, executes the ordered local-only Conventional Commits without pushing or tagging, verifies a clean git status, and prints the executed Commit Plan alongside a digest of all `unattended` decisions

#### Scenario: Non-simple changes force explicit user Commit Plan approval
- **WHEN** uncommitted changes include pre-existing unrelated files, `openspec/model-policy.yaml`, dependency/manifest/lockfile edits, CI/CD workflows, packaging/install scripts, agent/repo configuration, deletions/renames outside archive moves, or any push/tag intent
- **THEN** the workflow MUST stop, present the formatted Commit Plan and `unattended` decision digest, wait for explicit user approval, record the human approval or adjustments as an `attended` (`actor: human`, `stage: commit`) decision before committing, execute the approved commits, and report only a concise commit confirmation (executed commit SHAs and subjects, clean working tree status, and a brief delta note only if the user requested adjustments) without re-running the unattended decision summary or reprinting the already-presented Commit Plan or unattended decision digest

### Requirement: Sibling Skill Synchronization
The `plan-waves` skill SHALL remain synchronized with `apply-wave` via a concise Tier 3 workflow summary reflecting policy-driven model routing, autonomous gates, and split Step 4 post-commit reporting, record Tier 1 and Tier 2 explore and planning decisions using the shared decision utility, avoid reprinting already-confirmed plans or explore summaries across all interactive gates, and enforce the same epic-scoped wave/phase naming contract and parent-prefix derivation.

#### Scenario: Tier 1 and Tier 2 planning records decisions via shared utility
- **WHEN** an agent runs Tier 1 Epic planning or Tier 2 Wave planning using `plan-waves`
- **THEN** the skill directs recording both attended human decisions and session/change planning decisions with the bundled decision utility and displays a concise, synchronized Tier 3 autonomous + policy-routed + decision-tracked summary (including distinct auto-commit vs. post-approval Step 4 handoff outputs) in its workflow diagram

#### Scenario: Tier 1 and Tier 2 post-approval commit confirmation avoids reprinting the Commit Plan
- **WHEN** the user approves a Tier 1 or Tier 2 Commit Plan in `plan-waves` and the workflow executes the approved commits
- **THEN** the workflow reports only concise executed commit SHAs, commit subjects, clean working tree status, and any brief adjustment note without reprinting the already-approved Commit Plan

#### Scenario: Sibling skills share epic-scoped wave and phase naming conventions
- **WHEN** an agent transitions from Tier 2 wave planning in `plan-waves` to Tier 3 phase execution in `apply-wave`
- **THEN** both skills use the identical `epic-<E>-<short-name>-wave-<W>-phase-<P>-<phase-slug>` naming contract, derive `<wave-prefix>` from the parent wave (supporting legacy `wave-<W>-*` waves), and match both forms in their frontmatter discovery descriptions

## ADDED Requirements

### Requirement: First-Run Model-Policy Onboarding, Live-Enum Resolution, and Smart Escalation
`apply-wave` SHALL resolve subagent models via `model_policy.py` against the live `invoke_subagent` `Model` enum (or `/swarm` models) with automatic abstract-tier fallback, run a one-time interactive onboarding preview when no policy YAML exists yet, fail fast on invalid policy files without redundant Step 2 validation churn, enforce the strict Step 2 verifier floor, and step up one band immediately after the first failed Step 2 attempt on logic, spec, or design gaps.

#### Scenario: First implementation launch with no policy YAML previews routing flow and confirms save scope
- **WHEN** `apply-wave` runs `model_policy.py show --available "<live-csv>" --json` and `configured` is `false`
- **THEN** the workflow renders the resolved 6-band routing preview, cost ceiling, and editable file paths in the message body and invokes the native picker (plain-text fallback; built-in `Other` hint) with `(Recommended) Save user-global policy (~/.config/openspec-flow/model-policy.yaml) and continue`, `Save project policy (openspec/model-policy.yaml) and continue`, and `Use built-in defaults for this run without saving`, initializes the chosen file (if any), records an `attended` decision, and proceeds without reprinting the table

#### Scenario: Subsequent launches resolve silently with live-enum matching and abstract-tier fallback
- **WHEN** an active valid policy YAML already exists on disk
- **THEN** `apply-wave` skips onboarding, treats invoking `apply-wave` as explicit authorization to pass resolved live picker `Model (Effort)` values up to the policy ceiling (never `Orchestrator (*)` for leaf subagents unless requested), automatically falls back to `flash_lite`/`flash`/`pro`/`inherit` when exact entries are absent, enforces the Step 2 `verifier` floor, steps up one band after 1 failure on logic/spec/design gaps (2 on mechanical misses), and runs `model_policy.py validate --all --strict` in Step 2 only if a policy YAML changed in that phase
