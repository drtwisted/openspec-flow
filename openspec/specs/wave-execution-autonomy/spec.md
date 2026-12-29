# wave-execution-autonomy Specification

## Purpose

Defines objective, ecosystem-agnostic auto-proceed criteria, hard-stop escalation triggers, unattended decision digests, and cross-skill alignment for autonomous wave phase execution in OpenSpec workflows.

## Requirements

### Requirement: Objective Step 0 Explore Gate Auto-Proceed
The `apply-flow` workflow SHALL auto-proceed past the Step 0 Explore-First Gate without waiting for user input when (a) a wave phase has `isPlanningComplete: false` and its parent wave has settled all contracts, scope boundaries, and open questions, or (b) any wave phase or standalone change already has `isPlanningComplete: true`. For standalone changes with `isPlanningComplete: false`, Step 0 SHALL always HARD STOP and enter interactive `openspec-explore`.

#### Scenario: Settled parent wave qualifies for unattended planning
- **WHEN** a wave phase has `isPlanningComplete: false`, zero unsettled open questions, settled upstream contracts and file scope in the parent wave, and no breaking public API or new external dependency introductions
- **THEN** the workflow records an `unattended` (`actor: agent`, `stage: planning`) decision citing the upstream contracts and proceeds directly to authoring and strictly validating `specs/`, `design.md`, and `tasks.md`

#### Scenario: Incomplete standalone change always forces interactive explore
- **WHEN** a standalone OpenSpec change (no parent wave) has `isPlanningComplete: false`
- **THEN** Step 0 MUST HARD STOP and enter interactive `openspec-explore`, recording every resulting human decision as `attended` (`actor: human` or `joint`) before authoring `specs/`, `design.md`, and `tasks.md`

#### Scenario: Fully planned standalone change auto-proceeds after strict validation
- **WHEN** a standalone OpenSpec change already has `isPlanningComplete: true`
- **THEN** Step 0 promotes any prior session decisions, runs `openspec validate <change> --strict` (and strict decision validation if unvalidated decisions exist), and proceeds directly to Pre-Step 1

#### Scenario: Unsettled ambiguity forces interactive explore
- **WHEN** a phase has any unsettled open question, conflicting upstream contract, new external dependency, or breaking API/scope change
- **THEN** the workflow MUST stop and enter interactive `openspec-explore`, recording every resulting human decision as `attended` (`actor: human` or `joint`) before authoring planning files

### Requirement: Deterministic Pre-Step 1 Execution Plan Auto-Dispatch
The `apply-flow` workflow SHALL classify each Step 1 implementation track into a signal-grounded capability band (`mechanical`, `routine`, `complex`, `complex_high`, or `ceiling`), resolve its model via `model_policy.py resolve`, and auto-dispatch without pausing for user confirmation when task dependencies and file scopes are unambiguous and no track crosses into a confirmation-required (`ceiling`) band, recording the dispatch decision via `decisions.py`.

#### Scenario: Standard phase qualifies for Hybrid auto-dispatch
- **WHEN** `tasks.md` is strictly valid and each single or disjoint parallel track resolves to an auto-dispatchable band (`mechanical`, `routine`, `complex`, or `complex_high` with `requires_confirmation: false`)
- **THEN** the workflow records an `unattended` (`actor: agent`, `stage: dispatch`) decision capturing the split, bands, resolved models, and source (`exact` or `fallback`), and dispatches Step 1 implementer subagent(s) immediately

#### Scenario: Ambiguous task overlap or tier override pauses for confirmation
- **WHEN** parallel tracks share overlapping files, ordering is ambiguous, or any track resolves to a confirmation-required band (`ceiling`, such as `Neon XHigh` or `Carbon`) or unrequested override not already requested by the user
- **THEN** the workflow MUST present the Execution Plan with band/model rationale in the message body and wait for explicit user confirmation via the native picker (plain-text fallback), recording the confirmed choice as `attended`

### Requirement: Unattended OpenSpec Skill CLI Fallback with Hard CLI Stop
The `apply-flow` workflow SHALL automatically fall back to the working `openspec` CLI when an `openspec-*` skill file cannot be read, recording an unattended decision, while continuing to hard-stop whenever the `openspec` CLI itself is unavailable or fails.

#### Scenario: Unreadable openspec sub-skill with working CLI
- **WHEN** an `openspec-*` `SKILL.md` cannot be read but `openspec` CLI commands execute cleanly
- **THEN** the workflow records an `unattended` (`actor: agent`) decision documenting the CLI fallback, notifies implementer subagents explicitly, and proceeds with all inline gates enforced

#### Scenario: Missing or broken openspec CLI
- **WHEN** the `openspec` CLI binary is missing, broken, or exits with an unexpected operational failure
- **THEN** the workflow MUST stop immediately, notify the user, and wait for explicit direction before continuing

### Requirement: Objective Step 4 Simple Commit Plan Auto-Commit
The `apply-flow` workflow SHALL auto-execute local-only Conventional Commits in Step 5 (Commit Plan Gate) ONLY when the working tree matches the simple footprint (including routine `manual_dir` topic pages), and SHALL stop for explicit approval on any non-simple change (including `openspec/model-policy.yaml`, `openspec/flow-config.yaml`, `template_path`, and configured project `subagents.*.files` paths) without reprinting Commit Plans or digests afterward.

#### Scenario: Simple phase commit footprint qualifies for unattended local commit
- **WHEN** Step 3 returned a fresh `VERDICT: PASS` with zero gaps, Step 4 archive/sync and strict decision validation succeeded, the working tree contains zero unrelated or pre-existing dirty files, all touched paths are strictly planned source files, related tests, routine topic pages inside `manual_dir`, and related OpenSpec artifacts (`openspec/changes/`, `openspec/specs/`, `openspec/decisions/`, excluding `openspec/model-policy.yaml`, `openspec/flow-config.yaml`, `template_path`, and configured project `subagents.*.files` paths), and no deletions or renames occur outside OpenSpec archive moves
- **THEN** Step 5 records an `unattended` (`actor: agent`, `stage: commit`) decision before committing, executes the ordered local-only Conventional Commits without pushing or tagging, verifies a clean git status, and prints the executed Commit Plan alongside a digest of all `unattended` decisions

#### Scenario: Non-simple changes force explicit user Commit Plan approval
- **WHEN** uncommitted changes include pre-existing unrelated files, `openspec/model-policy.yaml`, `openspec/flow-config.yaml`, the configured project doc template (`template_path`), any project file referenced in `subagents.*.files`, dependency/manifest/lockfile edits, CI/CD workflows, packaging/install scripts, agent/repo configuration, deletions/renames outside archive moves, or any push/tag intent
- **THEN** Step 5 MUST stop, present the formatted Commit Plan and `unattended` decision digest, wait for explicit user approval, record the human approval or adjustments as an `attended` (`actor: human`, `stage: commit`) decision before committing, execute the approved commits, and report only concise SHAs/subjects and clean status without reprinting the Commit Plan or digest

### Requirement: Mandatory Recording of Attended and Unattended Decisions
Both `apply-flow` and `plan-waves` SHALL require recording every substantive planning, execution, verification, archive, commit, and human decision via the bundled decision utility, and Step 2 verification SHALL validate the decision store strictly.

#### Scenario: Human directive or explore choice is recorded
- **WHEN** the user answers an explore question, overrides an execution plan, adjusts a commit plan, approves a descope, or gives a substantive directive during a session
- **THEN** the workflow MUST record that choice with `mode: attended` and `actor: human` (or `joint`) via the decision utility

#### Scenario: Step 2 verifier audits decision tracking completeness and validity
- **WHEN** the independent higher-tier verifier runs Step 2 on a change
- **THEN** the verifier MUST execute strict decision validation on the change and verify that key planning, dispatch, implementation, and human decisions are recorded before returning `VERDICT: PASS`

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

### Requirement: Single-File Skill Compaction Without Weakened Invariants
Both `skills/apply-flow/SKILL.md` and `skills/plan-waves/SKILL.md` SHALL remain single-file skills without extracting `references/*.md` files that add runtime file-read round-trips, while removing intra-file and cross-skill prose duplication, retaining high-signal anti-drift rationalizations and red flags, and passing multi-harness plugin validation and benchmark invariant checks.

#### Scenario: Single-file compaction reduces Surface 1 footprint with zero added round-trips
- **WHEN** `skills/apply-flow/SKILL.md` and `skills/plan-waves/SKILL.md` are maintained as compact single-file skills without adding `references/*.md` runtime reads
- **THEN** `tests/token_benchmark.py --check`, `unittest`, `scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, and `scripts/package_codex.py --check` all pass

#### Scenario: Commit approval invariant anchors directly to the authoritative Commit Plan step
- **WHEN** `tests/token_benchmark.py --check` evaluates the `plan-waves` Commit Plan approval anchor
- **THEN** the authoritative Commit Plan step in `skills/plan-waves/SKILL.md` directly satisfies the mandatory approval-before-commit regex rather than relying on a Rationalizations table row

### Requirement: Interactive Gate Post-Alignment Non-Echo Guardrails
All interactive stop/approval gates across `apply-flow` (Step 0 Explore-First Gate, Pre-Step 1 Execution Plan Gate, Step 4 Commit Plan Gate) and `plan-waves` (Tier 1/2 Explore-First Gate, Tier 1/2 Commit Plan Gate) SHALL include an explicit post-alignment or post-confirmation non-echo rule prohibiting reprinting already-presented option tables, plans, or digests while preserving brief delta notes for user-requested adjustments.

#### Scenario: Interactive explore or execution plan approval avoids cross-turn reprinting
- **WHEN** a user aligns during `apply-flow` Step 0 interactive explore, confirms a Pre-Step 1 Execution Plan, or aligns/confirms the `plan-waves` Tier 1/2 Explore-First Gate (interactive or fast-path)
- **THEN** the workflow records the attended decision and proceeds directly without reprinting already-presented explore option tables, trade-off matrices, fast-path summaries, or Execution Plans, emitting only a brief delta note if the user requested adjustments

#### Scenario: Benchmark harness verifies 5/5 interactive gate non-echo coverage
- **WHEN** `python3 tests/token_benchmark.py --check` evaluates Surface 4 interactive gates and Effectiveness-First structural anchors
- **THEN** all 5 interactive gates report `has_no_reprint_rule: true` (`gates_without_no_reprint_rule: 0`) and stripping any gate's non-echo rule causes `--check` to fail

### Requirement: Unchanged-State Validation and CLI Output Pruning
Both `apply-flow` and `plan-waves` SHALL prune provably redundant unchanged-state validation calls and verbose JSON status/list dumps while retaining every mandatory safety boundary (post-mutation spec validation, independent Step 2 strict decision validation, Step 3 post-archive `--all --strict` / `--specs --strict` / `--archived`, and Tier validation).

#### Scenario: Post-write decision additions validate in-process instead of spawning extra subprocesses
- **WHEN** `apply-flow` (Step 0 or Step 4) or `plan-waves` (post-approval Commit Plan) records a decision where no other decision files changed
- **THEN** the workflow uses `decisions.py add ... --validate` in one invocation rather than running a separate follow-up `decisions.py validate --strict` subprocess

#### Scenario: Plain OpenSpec status/list and conditional spec validation avoid unchanged-state churn
- **WHEN** `apply-flow` or `plan-waves` checks artifact status, lists active changes/child handoffs, or runs post-planning validation with no `openspec/specs/` mutations
- **THEN** the workflow uses concise plain `openspec status` and `openspec list` (avoiding per-child `openspec status --json` loops), skips provably redundant duplicate validates (such as `--change` right before `--all --strict`, pre-`sync` validate, or unchanged Step 1 `openspec validate`), and runs `openspec validate --specs --strict --report findings` only after spec syncs

### Requirement: Path-Referenced Step 1 and Step 2 Dispatch Handoffs
The `apply-flow` orchestrator SHALL pass dynamic execution context inline (change name, assigned task IDs, exact disjoint file scopes, active CLI fallback notice, current `[GAP-k]` retry list, and non-disk user directives) while referencing on-disk OpenSpec artifacts (`proposal.md`, `design.md`, `tasks.md`, `specs/`, `decisions/`, and parent-wave files when present) strictly by concrete path without copy-pasting prose.

#### Scenario: Step 1 dispatch prompt avoids duplicating on-disk artifacts
- **WHEN** the orchestrator dispatches one or more lower-tier Step 1 implementer subagents
- **THEN** the prompt supplies dynamic scope and concrete artifact paths rather than pasted spec/design prose, and requires a concise 5-field return report (`Tasks`, `Files`, `Checks`, `Decisions` with `title | choice | why` tuples in parallel mode, and `Blockers`)

#### Scenario: Parallel implementers report micro-decisions without racing on IDs
- **WHEN** multiple parallel Step 1 implementers run concurrently on disjoint file scopes
- **THEN** each implementer reports substantive micro-decisions as `title | choice | why` tuples in its concise return report so the orchestrator records them sequentially via `decisions.py add --validate`

### Requirement: Asymmetric Step 2 Verifier Reporting and Retry Hygiene
Independent higher-tier Step 2 verification SHALL run every verification command and `decisions.py validate --change <phase> --strict` freshly, returning a compact independently auditable plain-key summary on `VERDICT: PASS` (without prose tables or raw stdout) and structured `[GAP-k]` diagnostics on `VERDICT: FAIL` with lean, gap-only retry handoffs and mandatory full-suite fresh re-verification.

#### Scenario: Clean verification emits compact independently auditable PASS proof
- **WHEN** an independent higher-tier Step 2 verifier confirms zero gaps across all tasks, requirements, workspace scope, strict decision validation, and freshly executed verification commands
- **THEN** it emits plain `Key:` lines listing explicit task IDs, requirement coverage count, workspace cleanliness, strict decision validation exit code + completeness, freshly executed checks with exit codes, `Gaps: None`, and final line `VERDICT: PASS` without multi-column Markdown tables or raw stdout

#### Scenario: Failed verification emits actionable [GAP-k] items and lean retry handoffs
- **WHEN** Step 2 detects one or more gaps and returns `VERDICT: FAIL`
- **THEN** it omits redundant PASS-row Markdown tables, emits structured `[GAP-k] <task/req> | <file:line> | <expected vs observed> | <minimal fix hint> | <verify cmd>` items, and the orchestrator passes only the attempt count, current `[GAP-k]` items, affected file paths, and artifact paths to the fix subagent while requiring a fresh independent full-suite Step 2 re-verification on the final working tree

### Requirement: Native Interactive Gate Prompting with Plain-Text Fallback
Both `apply-flow` and `plan-waves` SHALL prefer the harness's native interactive question tool (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) at mandatory human gates and hard stops, falling back to plain text when unavailable or headless. Each gate SHALL render context above the picker in the same turn, present concrete terminal actions (`(Recommended)` first, unnumbered, no manual `"Other"`), record `attended` decisions via `decisions.py`, and preserve Non-Echo rules.

#### Scenario: Interactive harness renders plan above terminal action picker
- **WHEN** `plan-waves` (Tier 1/2 Explore-First fast-path or Commit Plan gate) or `apply-flow` (Step 0 explore, Pre-Step 1 Execution Plan stop, Step 2 escalation/descope, Step 4 non-simple Commit Plan, or broken CLI hard stop) pauses for human input in a harness that exposes a native interactive question tool
- **THEN** the workflow renders the full summary, Execution Plan, trade-offs, or Commit Plan (plus unattended digest in Step 4) in the response message body and invokes the native question tool in the same turn with 2–4 unnumbered concrete terminal actions (never bare Yes/No or two-turn adjustment options; first prefixed `(Recommended)`; no manual `"Other"` option or `"select all that apply"` wording; question text hinting at built-in `Other` for single-turn adjustments), records the user's selection or `Other` adjustment as an `attended` decision via `decisions.py`, and proceeds without reprinting already-presented plans or digests

#### Scenario: Headless or tool-less environment falls back to plain text
- **WHEN** an interactive gate or hard stop is reached in an environment where no native interactive question tool is exposed or execution is non-interactive
- **THEN** the workflow presents the same rendered context and concrete terminal action choices as a concise plain-text prompt, waits for explicit user input, records the resulting `attended` decision via `decisions.py`, and preserves all safety gates and Non-Echo guardrails

### Requirement: Dependency-Aware Explore Q&A Batching and Direct Post-Resolution Authoring
During interactive Explore-First gates in `plan-waves` (Tier 1/2) and `apply-flow` (Step 0), open questions SHALL use dependency-aware batching via the native interactive question tool (blocking questions first, up to 3–4 independent questions per batch, multi-select for scope checklists where supported) and SHALL proceed directly to recording attended decisions and authoring OpenSpec artifacts once all open questions are resolved cleanly.

#### Scenario: Independent open questions batch into a single picker call and auto-author on clean resolution
- **WHEN** a wave, phase, or standalone change has 2–4 mutually independent open questions during the Explore-First Gate
- **THEN** the workflow renders its grounded findings, trade-offs, and recommendations in the message body, batches those independent questions into a single native picker call (with `(Recommended)` prefixed on each question's default option), records each answered choice via `decisions.py` (`mode: attended`), and proceeds directly to authoring OpenSpec artifacts without an extra "ready to author" confirmation turn unless an answer opens new unsettled trade-offs

#### Scenario: Dependent open questions resolve blocking decisions before follow-ups
- **WHEN** one open question blocks or invalidates downstream open questions
- **THEN** the workflow asks only the blocking question(s) first before presenting dependent follow-up options, and pauses for additional explore only while substantive trade-offs remain unsettled

### Requirement: Conditional Commit Plan Chaining to Next Unblocked Wave or Phase
At Commit Plan approval gates in `plan-waves` (Tier 1/2) and non-simple `apply-flow` Step 4, the native picker SHALL conditionally offer `(Recommended) Approve, commit, and start <next-change>` as option 1 whenever a concrete next unblocked wave or phase exists, and SHALL omit it on final commits or standalone changes. Selecting the chaining option SHALL execute the approved local commits and enter the next tier or phase with all normal safety gates intact.

#### Scenario: Commit Plan with concrete next unblocked wave or phase offers 1-click chaining first
- **WHEN** a Commit Plan gate pauses for approval and a concrete next unblocked wave (`plan-waves` Tier 2) or phase (`apply-flow` Step 0) exists
- **THEN** the native picker presents `(Recommended) Approve, commit, and start <next-change>` first, followed by `Approve and commit locally` and `Leave changes uncommitted for now`; if the user selects the chaining option, the workflow records the `attended` commit decision, executes the approved local commits, reports concise SHAs/status without reprinting the Commit Plan, and immediately starts `<next-change>` with all normal gates intact

#### Scenario: Final commit of a wave or epic omits the chaining option
- **WHEN** a Commit Plan gate pauses for approval on a standalone change or when no concrete next unblocked wave or phase remains
- **THEN** the native picker omits the chaining option and presents `(Recommended) Approve and commit locally` followed by `Leave changes uncommitted for now`

### Requirement: First-Run Model-Policy Onboarding, Live-Enum Resolution, and Smart Escalation
`apply-flow` SHALL resolve subagent models via `model_policy.py` against live enums with abstract-tier fallback, run one-time onboarding when unconfigured (cross-linking `configure-models`), fail fast on invalid YAML without redundant Step 2 validation, enforce the strict Step 2 verifier floor, and step up one band after 1 failed Step 2 attempt on logic/spec/design gaps.

#### Scenario: First implementation launch with no policy YAML previews routing flow and confirms save scope
- **WHEN** `apply-flow` runs `model_policy.py show --available "<live-csv>" --json` and `configured` is `false`
- **THEN** the workflow renders the resolved 6-band routing preview, cost ceiling, editable file paths, and a concise pointer to `configure-models` for preset selection or fine-tuning in the message body, invokes the native picker (plain-text fallback; built-in `Other` hint) with `(Recommended) Save user-global policy (~/.config/openspec-flow/model-policy.yaml) and continue`, `Save project policy (openspec/model-policy.yaml) and continue`, and `Use built-in defaults for this run without saving`, initializes the chosen file (if any), records an `attended` decision, and proceeds without reprinting the table

#### Scenario: Subsequent launches resolve silently with live-enum matching and abstract-tier fallback
- **WHEN** an active valid policy YAML already exists on disk
- **THEN** `apply-flow` skips onboarding, treats invoking `apply-flow` as explicit authorization to pass resolved live picker `Model (Effort)` values up to the policy ceiling (never `Orchestrator (*)` for leaf subagents unless requested), automatically falls back to `flash_lite`/`flash`/`pro`/`inherit` when exact entries are absent, enforces the Step 2 `verifier` floor, steps up one band after 1 failure on logic/spec/design gaps (2 on mechanical misses), and runs `model_policy.py validate --all --strict` in Step 2 only if a policy YAML changed in that change

### Requirement: Conditional Parent-Wave Lifecycle for Standalone vs. Wave Phase Execution
The `apply-flow` workflow SHALL detect whether the target change is a wave phase (`<wave-prefix>-phase-<P>-<phase-slug>`) or a standalone OpenSpec change, executing parent-wave resolution, prerequisite verification, Step 3 parent-wave ticking/archiving, and Step 4 next-phase chaining ONLY when a parent wave applies, while executing standalone changes end-to-end without requiring any parent wave.

#### Scenario: Standalone OpenSpec change completes Steps 0 through 4 without a parent wave
- **WHEN** `apply-flow` executes a standalone OpenSpec change (such as `add-feature-x`) that does not match `<wave-prefix>-phase-<P>-*`
- **THEN** Step 0 skips parent-wave lookup and prerequisite checks, Step 3 syncs specs, archives `<change>`, and runs `decisions.py sync --change <change>` without modifying any parent wave, and Step 4 presents final-commit picker options without wave-phase chaining

#### Scenario: Wave phase change preserves full parent-wave coordination
- **WHEN** `apply-flow` executes a change matching `<wave-prefix>-phase-<P>-<phase-slug>`
- **THEN** Step 0 resolves the parent wave and verifies `Depends on:` prerequisites, Step 3 ticks the phase in `<parent-wave>/tasks.md` and archives `<parent-wave>` on its final phase, and Step 4 offers next-change chaining when a concrete unblocked sibling phase or next wave exists

### Requirement: Wave 1 Atomic Phase Decomposition for Apply-Flow Migration
Wave 1 (`epic-4-flow-restructure-wave-1-apply-flow`) SHALL decompose into two sequential, independently testable Tier 3 phases carrying the `epic-4-flow-restructure-wave-1` prefix verbatim: `epic-4-flow-restructure-wave-1-phase-1-skill-rename-and-generalization` and `epic-4-flow-restructure-wave-1-phase-2-benchmarks-manifests-and-specs`.

#### Scenario: Wave 1 scaffolds two proposal-only phase handoffs
- **WHEN** Wave 1 Tier 2 planning completes
- **THEN** `epic-4-flow-restructure-wave-1-phase-1-skill-rename-and-generalization` and `epic-4-flow-restructure-wave-1-phase-2-benchmarks-manifests-and-specs` exist as proposal-only handoffs (`isPlanningComplete: false`) with Phase 2 depending on Phase 1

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

### Requirement: Step 2 User's Manual Sync and Step 3 Combined Independent Verification
`apply-flow` SHALL execute Steps 0–5, inserting Step 2 (User's Manual Sync) before Step 3 (Combined Independent Verification). Step 2 SHALL reuse resolved `docs:` settings, auto-skip `internal-only` changes, adopt templates on first run, and dispatch a `writer_band` `doc_writer` defaulting strictly to end-user experience only unless overridden by `template_path` or `doc_writer` instructions. Step 3's verifier SHALL audit `Manual:` accuracy, skips, and internal-detail leakage.

#### Scenario: Internal-only change auto-skips Step 2 under ask mode with Step 3 verifier sanity check
- **WHEN** `docs.capture` resolves to `ask` with `exclude_internal: true` and a change modifies only internal refactoring, unit tests, or benchmark maintenance with zero user-facing behavior changes
- **THEN** Step 2 records an `unattended` (`actor: agent`) skip rationale without prompting the user or editing `manual_dir`, and the Step 3 independent verifier reports `Manual: SKIP verified (internal-only)` before issuing `VERDICT: PASS`

#### Scenario: User-facing change updates per-topic manual and is verified by Step 3
- **WHEN** `docs.capture` is `implicit` (or confirmed under `ask`) and a change alters user-facing commands, workflows, or configuration
- **THEN** Step 2 dispatches a `writer_band` `doc_writer` subagent to update affected topic pages and `index_file` under `manual_dir` following `template_path` (documenting end-user CLI flags, config keys/files, public APIs, workflows, examples, and troubleshooting while excluding internal source paths, private symbols, and code architecture by default), and the Step 3 independent verifier audits the manual against the real diff, tests, and end-user surface boundary before issuing `VERDICT: PASS`

#### Scenario: Unpermitted implementation-detail leakage fails Step 3 unless explicitly overridden
- **WHEN** updated User's Manual pages include internal module/file paths, private function/class names, or internal code architecture without an explicit override in `template_path` or resolved `doc_writer` instructions
- **THEN** the Step 3 independent verifier receives `template_path` and resolved `doc_writer` override context, emits a structured `[GAP-k]` item under `Manual:`, and returns `VERDICT: FAIL`, whereas the same details pass when explicitly permitted by `template_path` or resolved `doc_writer` instructions

### Requirement: Wave 3 Atomic Phase Decomposition for User Manual Docs
Wave 3 (`epic-4-flow-restructure-wave-3-user-manual-docs`) SHALL decompose into three sequential, independently testable Tier 3 phases carrying the `epic-4-flow-restructure-wave-3` prefix verbatim: `epic-4-flow-restructure-wave-3-phase-1-flow-config-cli-and-tests`, `epic-4-flow-restructure-wave-3-phase-2-apply-flow-user-manual-step`, and `epic-4-flow-restructure-wave-3-phase-3-benchmarks-and-plugin-sync`.

#### Scenario: Wave 3 scaffolds three proposal-only phase handoffs
- **WHEN** Wave 3 Tier 2 planning completes
- **THEN** all three `epic-4-flow-restructure-wave-3-phase-<P>-<slug>` directories exist as proposal-only handoffs (`isPlanningComplete: false`) with Phase 2 depending on Phase 1 and Phase 3 depending on Phase 2

### Requirement: Apply-Flow Subagent Role Instruction Resolution and Injection
The `apply-flow` workflow SHALL resolve `flow-config.yaml` once up front before Step 1 via `flow_config.py resolve [--override-capture ...] --json`, failing fast on invalid YAML or missing files. It SHALL inject each spawned role's resolved inline `instructions` concisely and `files` strictly by concrete `resolved_path` across Step 1 `implementer`, Step 2 `doc_writer`, Step 3 `verifier`, and Step 3 fix-retry `implementer`, enforcing mandatory gate precedence.

#### Scenario: Up-front resolution injects role instructions across Steps 1 through 3 without pasting file contents
- **WHEN** `openspec/flow-config.yaml` or `~/.config/openspec-flow/flow-config.yaml` defines inline `instructions` and/or `files` under `subagents.{all,implementer,doc_writer,verifier}`
- **THEN** `apply-flow` runs `flow_config.py resolve --json` once before Step 1, reuses the resolved `docs:` and `subagents` payload across Steps 1–3 (including Step 3 fix-retry `implementer`), passes inline entries concisely and referenced files by concrete `resolved_path` only, and directs every subagent that custom instructions MUST NOT relax mandatory workflow gates

#### Scenario: Unconfigured subagents incur zero prompt bloat while broken configs hard-stop early
- **WHEN** `flow_config.py resolve --json` returns empty `instructions` and `files` for a role vs. exits non-zero due to invalid YAML or a missing referenced instruction file
- **THEN** empty roles inject zero boilerplate and zero extra user prompts, whereas invalid YAML or missing files trigger an immediate HARD STOP before Step 1 writes code

### Requirement: Wave 2 Atomic Phase Decomposition for Apply-Flow and Manual Guardrails
Wave 2 (`epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails`) SHALL decompose into two sequential, independently testable Tier 3 phases carrying the `epic-5-subagent-instructions-wave-2` prefix verbatim: `epic-5-subagent-instructions-wave-2-phase-1-apply-flow-integration` and `epic-5-subagent-instructions-wave-2-phase-2-benchmarks-and-plugin-sync`.

#### Scenario: Wave 2 scaffolds two proposal-only phase handoffs
- **WHEN** Wave 2 Tier 2 planning completes
- **THEN** `epic-5-subagent-instructions-wave-2-phase-1-apply-flow-integration` and `epic-5-subagent-instructions-wave-2-phase-2-benchmarks-and-plugin-sync` exist as proposal-only handoffs (`isPlanningComplete: false`) with Phase 2 depending on Phase 1

### Requirement: Apply-Flow Flow Config Policy Cross-Link to Configure-Flow
`skills/apply-flow/SKILL.md` SHALL include a concise pointer to the `configure-flow` skill inside its **Flow Config Policy** section so users can interactively manage `docs:` settings, `detect-docs` starter templates, and `subagents:` role instructions/playbooks without adding extra runtime prompts or overhead to `apply-flow`.

#### Scenario: Apply-flow points users to configure-flow without extra runtime overhead
- **WHEN** an agent or user reads the Flow Config Policy section of `skills/apply-flow/SKILL.md`
- **THEN** it concisely points to `configure-flow` for interactive setup and fine-tuning of `~/.config/openspec-flow/flow-config.yaml` and `openspec/flow-config.yaml` without adding new runtime steps or subagent round-trips

### Requirement: Wave 1 Atomic Phase Decomposition for Configure-Flow Skill
Wave 1 (`epic-6-configure-flow-wave-1-configure-flow-skill`) SHALL decompose into two sequential, independently testable Tier 3 phases carrying the `epic-6-configure-flow-wave-1` prefix verbatim: `epic-6-configure-flow-wave-1-phase-1-skill-and-cross-links` and `epic-6-configure-flow-wave-1-phase-2-benchmarks-and-plugin-sync`.

#### Scenario: Wave 1 scaffolds two proposal-only phase handoffs
- **WHEN** Wave 1 Tier 2 planning completes
- **THEN** `epic-6-configure-flow-wave-1-phase-1-skill-and-cross-links` and `epic-6-configure-flow-wave-1-phase-2-benchmarks-and-plugin-sync` exist as proposal-only handoffs (`isPlanningComplete: false`) with Phase 2 depending on Phase 1
