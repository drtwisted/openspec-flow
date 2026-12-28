# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

### Requirement: Objective Step 4 Simple Commit Plan Auto-Commit
The `apply-flow` workflow SHALL auto-execute local-only Conventional Commits in Step 5 (Commit Plan Gate) ONLY when the working tree matches the simple footprint (including routine `manual_dir` topic pages), and SHALL stop for explicit approval on any non-simple change (including `openspec/model-policy.yaml`, `openspec/flow-config.yaml`, `template_path`, and configured project `subagents.*.files` paths) without reprinting Commit Plans or digests afterward.

#### Scenario: Simple phase commit footprint qualifies for unattended local commit
- **WHEN** Step 3 returned a fresh `VERDICT: PASS` with zero gaps, Step 4 archive/sync and strict decision validation succeeded, the working tree contains zero unrelated or pre-existing dirty files, all touched paths are strictly planned source files, related tests, routine topic pages inside `manual_dir`, and related OpenSpec artifacts (`openspec/changes/`, `openspec/specs/`, `openspec/decisions/`, excluding `openspec/model-policy.yaml`, `openspec/flow-config.yaml`, `template_path`, and configured project `subagents.*.files` paths), and no deletions or renames occur outside OpenSpec archive moves
- **THEN** Step 5 records an `unattended` (`actor: agent`, `stage: commit`) decision before committing, executes the ordered local-only Conventional Commits without pushing or tagging, verifies a clean git status, and prints the executed Commit Plan alongside a digest of all `unattended` decisions

#### Scenario: Non-simple changes force explicit user Commit Plan approval
- **WHEN** uncommitted changes include pre-existing unrelated files, `openspec/model-policy.yaml`, `openspec/flow-config.yaml`, the configured project doc template (`template_path`), any project file referenced in `subagents.*.files`, dependency/manifest/lockfile edits, CI/CD workflows, packaging/install scripts, agent/repo configuration, deletions/renames outside archive moves, or any push/tag intent
- **THEN** Step 5 MUST stop, present the formatted Commit Plan and `unattended` decision digest, wait for explicit user approval, record the human approval or adjustments as an `attended` (`actor: human`, `stage: commit`) decision before committing, execute the approved commits, and report only concise SHAs/subjects and clean status without reprinting the Commit Plan or digest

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
