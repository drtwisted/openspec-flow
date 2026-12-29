# token-footprint-benchmarking Specification

## Purpose

Defines the observable CLI behavior, deterministic 4-surface measurement contract, calibrated stdlib token estimation, regression threshold gating, Effectiveness-First structural anchor verification, and optional transcript ingestion provided by `tests/token_benchmark.py`.

## Requirements

### Requirement: Benchmark Harness 4-Surface Measurement CLI
The `tests/token_benchmark.py` CLI SHALL measure all four `openspec-flow` token-burn surfaces deterministically using Python 3 standard library modules only and emit either structured JSON (`--json`) or a concise Markdown summary (`--markdown` / default).

#### Scenario: Running JSON output captures all four surfaces deterministically
- **WHEN** a user runs `python3 tests/token_benchmark.py --json` twice against an unchanged repository checkout
- **THEN** both runs exit 0 and emit identical JSON containing `surface_1_skills` (per-skill and per-`##`-section metrics plus intra-file and cross-skill 6-word shingle duplication ratios), `surface_2_cli` (synthetic `N=5`, `N=20`, `N=50` `decisions.py` `summary --markdown` and `list` output sizes plus static lifecycle validation counts), `surface_3_subagents` (Step 1 dispatch and Step 2 verifier contract block sizes plus simulated PASS/FAIL verifier payloads), and `surface_4_gates` (interactive stop/approval gate no-reprint coverage inventory)

#### Scenario: Running Markdown output renders concise 4-surface summary
- **WHEN** a user runs `python3 tests/token_benchmark.py --markdown` (or with no format flag)
- **THEN** the tool exits 0 and prints a readable Markdown report summarizing all four surfaces and invariant check status

### Requirement: Calibrated Stdlib Regex Token Estimator
The benchmark harness SHALL report exact UTF-8 `bytes`, `chars`, and `lines` alongside a deterministic `est_tokens` integer computed by splitting text on `\w+|[^\w\s]` and counting each token as `1` when `len <= 6` or `ceil(len / 4)` when `len > 6`.

#### Scenario: Punctuation, CLI flags, and kebab-case paths produce deterministic estimates
- **WHEN** the estimator evaluates empty text, plain prose, and Markdown with CLI flags and long kebab-case OpenSpec paths
- **THEN** empty text returns `0`, repeated calls return identical integers, and punctuation/path-heavy Markdown yields higher `est_tokens` than raw whitespace word count alone

### Requirement: Baseline Snapshot Writing and Regression Gating
The CLI SHALL support `--write-baseline <path>` to persist a deterministic baseline JSON snapshot and `--check [--baseline <path>]` to compare current 4-surface totals against the baseline, warning above `+2%` and exiting non-zero above `+5%`.

#### Scenario: Check mode passes within +2% tolerance
- **WHEN** `--check` compares current metrics against a baseline where every tracked surface total is at most `1.02x` baseline
- **THEN** check mode emits zero regression warnings and exits with code 0

#### Scenario: Check mode warns between +2% and +5%
- **WHEN** `--check` detects a tracked surface total strictly above `+2%` and at most `+5%` over baseline
- **THEN** check mode prints an explicit warning identifying the surface and percentage delta and exits with code 0

#### Scenario: Check mode fails above +5%
- **WHEN** `--check` detects any tracked surface total strictly above `+5%` over baseline
- **THEN** check mode prints the failing surface and percentage delta and exits with a non-zero exit code

#### Scenario: Write-baseline persists reproducible JSON
- **WHEN** a user invokes `python3 tests/token_benchmark.py --write-baseline <path>`
- **THEN** the tool creates parent directories as needed and writes a formatted, deterministic baseline JSON file containing schema metadata, thresholds (`warn_pct: 2.0`, `fail_pct: 5.0`), 4-surface metrics, and effectiveness invariant status

### Requirement: Effectiveness-First Structural Anchor Verification
In `--check` mode (and reported in all modes), the harness SHALL verify mandatory workflow safety and clarity anchors in `skills/apply-flow/SKILL.md` and `skills/plan-waves/SKILL.md` and fail `--check` with a non-zero exit code whenever any anchor is missing.

#### Scenario: Intact skills pass all effectiveness anchors
- **WHEN** both `skills/apply-flow/SKILL.md` and `skills/plan-waves/SKILL.md` preserve their mandatory gate and contract anchors
- **THEN** the effectiveness invariant report marks all checks as PASS

#### Scenario: Removing a mandatory gate fails check mode
- **WHEN** `--check` runs against a repository root where a mandatory anchor (such as Explore-First Gate, Model Tier Policy, independent Step 2 `VERDICT: PASS`/`FAIL`, Step 3 `decisions.py sync`, Step 4 simple-footprint denylist or no-reprint rule, broken-CLI hard stop, or 3-tier Naming Contract) was removed from a skill
- **THEN** `--check` exits non-zero and names every missing anchor

### Requirement: Optional Transcript Ingestion CLI
The CLI SHALL accept zero or more repeatable `--transcript <path>` arguments for JSONL or plain Markdown/text logs, reporting parsed turn count, detected `openspec` and `decisions.py` CLI invocation counts, and `est_tokens` in an optional `transcripts` section while omitting that section when no transcripts are passed.

#### Scenario: JSONL and Markdown transcripts are summarized cleanly
- **WHEN** a user supplies `--transcript <file.jsonl> --transcript <file.md>`
- **THEN** the output includes a `transcripts` list with deterministic per-file `path`, `format`, `turns`, `openspec_calls`, `decisions_calls`, `bytes`, `lines`, and `est_tokens`

#### Scenario: Unreadable or missing transcript path fails cleanly
- **WHEN** a user supplies `--transcript /nonexistent/log.jsonl`
- **THEN** the CLI prints an actionable error message to stderr and exits non-zero

### Requirement: Committed Repository Baseline Snapshot
The repository SHALL include a deterministic baseline snapshot at `docs/benchmarks/token-baseline.json` generated directly by `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` so default `--check` regression verification passes cleanly out of the box without modifying distributed plugin packages.

#### Scenario: Default regression check passes against the committed baseline
- **WHEN** a contributor runs `python3 tests/token_benchmark.py --check` against the unmodified repository after Phase 2
- **THEN** the command loads `docs/benchmarks/token-baseline.json`, verifies all 12 Effectiveness-First structural anchors and all 4 surface totals within tolerance, emits zero warnings, and exits with code 0

#### Scenario: Committed baseline excludes distributed Codex packaging
- **WHEN** `python3 scripts/validate_plugin.py --root . --strict` and `python3 scripts/package_codex.py --root . --check` run after committing `docs/benchmarks/`
- **THEN** both pass with zero errors and zero `docs/` files are included in the Codex plugin archive

### Requirement: Four-Surface Quantitative Audit and Waves 2-4 Roadmap
The repository SHALL include an evidence-backed audit report at `docs/benchmarks/token-audit.md` documenting exact measurements from `docs/benchmarks/token-baseline.json` across all four token-burn surfaces and ranking downstream optimization opportunities for Waves 2–4 under the Effectiveness-First Guardrail.

#### Scenario: Audit report grounds every surface in committed baseline figures
- **WHEN** a maintainer reads `docs/benchmarks/token-audit.md`
- **THEN** it reports exact baseline metrics matching `docs/benchmarks/token-baseline.json` for Surface 1 (per-skill and per-`##`-section footprints plus intra-file and cross-skill duplication ratios to inform Wave 2's `references/*.md` decision), Surface 2 (`decisions.py` `N=5, 20, 50` scaling and static lifecycle validation counts for Wave 3), Surface 3 (Step 1/Step 2 contract and PASS vs. FAIL verifier payloads for Wave 4), and Surface 4 (interactive gate echo-guardrail inventory)

#### Scenario: Prioritized Waves 2-4 roadmap enforces Effectiveness-First Guardrail
- **WHEN** `docs/benchmarks/token-audit.md` ranks optimization opportunities for Waves 2, 3, and 4
- **THEN** each ranked item specifies its target wave, quantified baseline cost, expected savings, and explicit Effectiveness-First Guardrail risk/mitigation assessment

### Requirement: Deterministic 4-Surface Repo-Local Measurement
The benchmark tool SHALL deterministically measure exact bytes, characters, lines, and calibrated regex-based estimated tokens across all four `openspec-flow` token-burn surfaces using Python 3 standard library modules only, without requiring network access or external session transcripts.

#### Scenario: Running repo-local measurement produces all four surfaces
- **WHEN** the benchmark tool runs against the repository root without external transcript arguments
- **THEN** it emits structured JSON and Markdown covering Surface 1 (skill files, per-section sizes, intra-file and cross-skill duplication ratios), Surface 2 (synthetic N=5, N=20, N=50 `decisions.py` outputs plus static lifecycle validation counts), Surface 3 (Step 1 dispatch and Step 2 PASS/FAIL payload sizes), and Surface 4 (interactive gate echo-guardrail inventory)

#### Scenario: Repeated runs on identical repository state are deterministic
- **WHEN** the benchmark tool runs twice against an unchanged repository checkout
- **THEN** all measured byte counts, line counts, estimated token counts, duplication ratios, and invariant results are identical across both runs

### Requirement: Calibrated Stdlib Token Estimator
The benchmark tool SHALL pair exact byte, character, and line counts with a deterministic Markdown- and code-aware estimated token count that splits identifiers and punctuation/symbols and chunks tokens longer than 6 characters at `ceil(len / 4)`.

#### Scenario: Punctuation-heavy Markdown and paths are reflected in estimated tokens
- **WHEN** the estimator evaluates Markdown skill text containing CLI flags, punctuation, and kebab-case OpenSpec paths
- **THEN** it returns a deterministic non-negative integer `est_tokens` alongside exact `bytes`, `chars`, and `lines` without importing any third-party package

### Requirement: Baseline Regression Gating
The benchmark tool SHALL compare current 4-surface totals against a committed repository baseline snapshot, emit a warning when any tracked surface total increases by more than 2%, and exit non-zero in check mode when any tracked surface total increases by more than 5%.

#### Scenario: Footprint within tolerance passes regression check
- **WHEN** check mode runs and every tracked surface total is at or below 102% of the committed baseline
- **THEN** the tool reports zero warnings and exits with code 0

#### Scenario: Footprint between +2% and +5% warns without failing
- **WHEN** check mode runs and a tracked surface total increases by more than 2% but no more than 5% over baseline
- **THEN** the tool emits an explicit regression warning naming the affected surface and exits with code 0

#### Scenario: Footprint exceeding +5% fails regression check
- **WHEN** check mode runs and any tracked surface total increases by more than 5% over the committed baseline
- **THEN** the tool reports the failing surface delta and exits with a non-zero status code

#### Scenario: Deliberate baseline refresh updates snapshot
- **WHEN** a maintainer invokes the baseline-write option after an intentional optimization wave
- **THEN** the tool writes the updated deterministic baseline JSON snapshot cleanly to the configured baseline path

### Requirement: Effectiveness-First Structural Invariant Checks
In check mode, the benchmark tool SHALL verify that required workflow safety and clarity anchors remain present in `skills/apply-flow/SKILL.md` and `skills/plan-waves/SKILL.md` so skill compaction cannot pass token checks by stripping mandatory gates.

#### Scenario: Stripping a mandatory gate fails check mode even when size drops
- **WHEN** a skill file removes a mandatory anchor such as the Explore-First Gate, Model Tier Policy, independent Step 2 `VERDICT: PASS`/`FAIL`, Step 3 `decisions.py sync`, Step 4 simple-footprint denylist or no-reprint rule, broken-CLI hard stop, or 3-tier Naming Contract
- **THEN** check mode fails with a non-zero exit code and identifies every missing invariant anchor

#### Scenario: Complete safety anchors pass invariant verification
- **WHEN** both `skills/apply-flow/SKILL.md` and `skills/plan-waves/SKILL.md` retain all required safety and clarity anchors
- **THEN** the effectiveness invariant check reports PASS for all anchors

### Requirement: Optional External Transcript Analysis
The benchmark tool SHALL accept zero or more optional `--transcript <path>` arguments pointing to JSONL or plain Markdown/text session logs and report parsed turn counts, `openspec`/`decisions.py` CLI call counts, and estimated tokens without making transcripts a prerequisite for repo-local checks.

#### Scenario: Optional JSONL or text transcript is summarized
- **WHEN** a user supplies one or more `--transcript <path>` files
- **THEN** the report includes an optional `transcripts` section listing each file's turn count, detected `openspec` and `decisions.py` invocation counts, and `est_tokens`

#### Scenario: Missing transcript path reports a clear error
- **WHEN** a user supplies a `--transcript` path that does not exist or cannot be read
- **THEN** the tool prints an actionable error message and exits non-zero

### Requirement: Clean Plugin Packaging Placement and Atomic Phase Decomposition
Wave 1 SHALL store its benchmark CLI and `unittest` suite under `tests/`, store its committed baseline JSON and 4-surface audit report under `docs/benchmarks/` so distributed plugin packages remain clean, and decompose delivery into atomic Tier 3 phase handoffs carrying the `epic-1-token-efficiency-wave-1` prefix verbatim.

#### Scenario: Plugin validation and Codex packaging stay clean with Wave 1 artifacts
- **WHEN** Wave 1 adds `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and `docs/benchmarks/token-audit.md`
- **THEN** `python3 scripts/validate_plugin.py --root . --strict` and `python3 scripts/package_codex.py --root . --check` pass cleanly without bundling benchmark scripts or reports into the Codex plugin archive

#### Scenario: Wave 1 decomposes into two proposal-only phase handoffs
- **WHEN** Wave 1 Tier 2 planning completes
- **THEN** `epic-1-token-efficiency-wave-1-phase-1-benchmark-harness` and `epic-1-token-efficiency-wave-1-phase-2-baseline-and-audit-report` exist as proposal-only handoffs (`isPlanningComplete: false`) with Phase 2 depending on Phase 1

### Requirement: Surface 3 Verifier Asymmetry and Wave 4 Structural Invariants
The `tests/token_benchmark.py` harness SHALL model Wave 4's compact plain-key `VERDICT: PASS` and structured `[GAP-k]` `VERDICT: FAIL` verifier payloads, report an additive `pass_to_fail_ratio` (`<= 0.55`) in `surface_3_subagents`, and enforce Effectiveness-First structural anchors verifying path-referenced handoffs, asymmetric PASS/FAIL verifier contracts, and mandatory full-suite re-verification in `skills/apply-flow/SKILL.md`.

#### Scenario: Surface 3 simulated verifier fixtures demonstrate compact PASS vs. structured FAIL asymmetry
- **WHEN** `python3 tests/token_benchmark.py --json` evaluates `surface_3_subagents`
- **THEN** the simulated `VERDICT: PASS` payload contains plain `Key:` lines with no Markdown table (`| --- |`), the simulated `VERDICT: FAIL` payload omits PASS-row tables and includes structured `[GAP-1]` and `[GAP-2]` pipe items, `simulated_pass_payload.est_tokens < simulated_fail_payload.est_tokens`, and `pass_to_fail_ratio <= 0.55`

#### Scenario: Stripping Wave 4 handoff or verifier invariants fails check mode
- **WHEN** `python3 tests/token_benchmark.py --check` runs against a skill file missing the path-referenced context boundary, 5-field return contract, `[GAP-k]` asymmetric verifier contract, or mandatory full-suite (non-delta-only) re-verification rule
- **THEN** `--check` exits non-zero and identifies the missing Wave 4 effectiveness invariant anchor

#### Scenario: Final full-epic baseline and audit summarize Wave 1 through Wave 4 outcomes
- **WHEN** Wave 4 Phase 2 refreshes `docs/benchmarks/token-baseline.json` and updates `docs/benchmarks/token-audit.md`
- **THEN** `python3 tests/token_benchmark.py --check` passes cleanly with zero warnings against the committed baseline, `docs/benchmarks/token-audit.md` documents exact Wave 3 -> Wave 4 and cumulative Wave 1 -> Wave 4 4-surface metrics while preserving historical sections intact, and multi-harness plugin validation and Codex packaging pass without bundling `docs/`

### Requirement: Configurable Model-Routing Structural Invariants and Baseline Refresh
`tests/token_benchmark.py` and `tests/test_token_benchmark.py` SHALL verify mandatory configurable model-routing anchors in `skills/apply-flow/SKILL.md` (policy CLI integration, first-run onboarding preview/confirm, live-enum + abstract-tier fallback, cost-ceiling confirmation stop, strict verifier floor, and 1-fail logic-gap retry step-up), fail `--check` when any anchor is stripped, and refresh `docs/benchmarks/token-baseline.json` once skill updates land cleanly.

#### Scenario: Stripping model-routing or ceiling-stop anchors fails token benchmark check
- **WHEN** a test strips the `model_policy.py` policy anchor, cost-ceiling confirmation stop, first-run onboarding gate, or abstract-tier fallback rule from `skills/apply-flow/SKILL.md`
- **THEN** `python3 tests/token_benchmark.py --check` exits non-zero and names the missing anchor even if Surface 1 token count decreases

#### Scenario: Refreshed baseline and full plugin checks pass after Wave 2 integration
- **WHEN** skill updates, anchor/strip-test updates, and baseline refresh complete
- **THEN** `python3 tests/token_benchmark.py --check`, `python3 -m unittest discover -s tests -v`, `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` all exit 0 with zero warnings

### Requirement: Configure-Models Skill Structural Invariants and 3-Skill Baseline
`tests/token_benchmark.py` and `tests/test_token_benchmark.py` SHALL enforce 5 Effectiveness-First structural anchors on `skills/configure-models/SKILL.md` (sibling `model_policy.py` CLI + hard stop, `--dry-run` preview + interactive prompting, strict `verifier` floor / `ceiling` gate, sparse project override + reset, and multi-harness fallback + no-auto-commit git discipline), fail `--check` when any anchor is stripped, and refresh `docs/benchmarks/token-baseline.json` for the 3-skill layout.

#### Scenario: Stripping any configure-models invariant anchor fails benchmark check
- **WHEN** a strip test removes the `model_policy.py` CLI/hard-stop anchor, `--dry-run` preview rule, `verifier` floor/ceiling guardrail, sparse project override/reset guidance, or multi-harness fallback/no-auto-commit rule from `skills/configure-models/SKILL.md`
- **THEN** `python3 tests/token_benchmark.py --check` exits non-zero and identifies the missing `configure-models` anchor even if Surface 1 token count decreases

#### Scenario: Refreshed 3-skill baseline and full multi-harness validation pass cleanly
- **WHEN** Wave 2 refreshes `docs/benchmarks/token-baseline.json` and syncs all target manifests via `scripts/sync_plugin.py --root .`
- **THEN** `tests/token_benchmark.py --check`, `unittest` suites, `scripts/validate_plugin.py --strict`, and `scripts/package_codex.py --check` all exit 0 with zero warnings

### Requirement: Wave 2 Atomic Phase Decomposition
Wave 2 (`epic-3-configure-models-wave-2-configure-models-skill`) SHALL decompose into two sequential, independently testable Tier 3 phases carrying the `epic-3-configure-models-wave-2` prefix verbatim: `epic-3-configure-models-wave-2-phase-1-skill-and-cross-links` and `epic-3-configure-models-wave-2-phase-2-benchmarks-and-plugin-sync`.

#### Scenario: Wave 2 scaffolds two proposal-only phase handoffs
- **WHEN** Wave 2 Tier 2 planning completes
- **THEN** `epic-3-configure-models-wave-2-phase-1-skill-and-cross-links` and `epic-3-configure-models-wave-2-phase-2-benchmarks-and-plugin-sync` exist as proposal-only handoffs (`isPlanningComplete: false`) with Phase 2 depending on Phase 1

### Requirement: Zero Stale Apply-Wave Reference Regression Guard
`tests/test_token_benchmark.py` SHALL include a regression test asserting that zero stale `apply-wave` references remain across active `skills/`, `scripts/`, `README.md`, `agent-plugin.json`, and synced multi-harness manifests (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`), while ignoring historical records under `openspec/changes/archive/` and `openspec/decisions/`.

#### Scenario: Regression test catches accidental stale apply-wave paths
- **WHEN** `python3 -m unittest discover -s tests -v` runs on the repository after Wave 1
- **THEN** the stale-reference regression test scans active skills, scripts, docs, and manifests, verifies zero occurrences of `apply-wave`, and fails with file paths and line numbers if any stale reference is introduced

### Requirement: Plan-Roadmap Skill Structural Invariants and 4-Skill Baseline
`tests/token_benchmark.py` and `tests/test_token_benchmark.py` SHALL enforce Effectiveness-First structural anchors on `skills/plan-roadmap/SKILL.md` (Explore-First Gate + non-echo, `roadmap.py` CLI + broken-CLI hard stop, Parking Lot & active-item `--force --reason` guard, `decisions.py --general` tracking, and mandatory Commit Plan approval + non-echo), fail `--check` when any anchor is stripped, and refresh `docs/benchmarks/token-baseline.json` for the 4-skill layout.

#### Scenario: Stripping any plan-roadmap invariant anchor fails benchmark check
- **WHEN** a strip test removes a mandatory `plan-roadmap` anchor (Explore-First Gate, `roadmap.py` CLI/hard stop, Parking Lot `--force` guard, `decisions.py --general`, or Commit Plan approval/non-echo) from `skills/plan-roadmap/SKILL.md`
- **THEN** `python3 tests/token_benchmark.py --check` exits non-zero and identifies the missing `plan-roadmap` anchor even if Surface 1 token count decreases

#### Scenario: Refreshed 4-skill baseline and full multi-harness validation pass cleanly
- **WHEN** Wave 2 Phase 3 refreshes `docs/benchmarks/token-baseline.json` and syncs all target manifests via `scripts/sync_plugin.py --root .`
- **THEN** `tests/token_benchmark.py --check`, `unittest` suites across `skills/apply-flow/scripts`, `skills/plan-roadmap/scripts`, and `tests/`, `scripts/validate_plugin.py --strict`, and `scripts/package_codex.py --check` all exit 0 with zero warnings

### Requirement: User's Manual Flow-Config Structural Invariants and Steps 0-5 Baseline
`tests/token_benchmark.py` and `tests/test_token_benchmark.py` SHALL enforce Steps 0–5 Effectiveness-First anchors on `skills/apply-flow/SKILL.md` (`flow_config.py`, Step 2 User's Manual sync + `internal-only` skip + template adoption, Step 3 `Manual:` verifier audit, and Step 5 `openspec/flow-config.yaml` denylist), fail `--check` when stripped, and refresh `docs/benchmarks/token-baseline.json`.

#### Scenario: Stripping flow-config or User's Manual anchors fails benchmark check
- **WHEN** a strip test removes the `flow_config.py` anchor, Step 2 User's Manual sync / `internal-only` skip rule, Step 3 `Manual:` verifier audit line, or Step 5 `openspec/flow-config.yaml` denylist from `skills/apply-flow/SKILL.md`
- **THEN** `python3 tests/token_benchmark.py --check` exits non-zero and identifies the missing anchor even if Surface 1 token count decreases

#### Scenario: Refreshed Steps 0-5 baseline and full multi-harness validation pass cleanly
- **WHEN** Wave 3 Phase 3 refreshes `docs/benchmarks/token-baseline.json` and syncs all target manifests via `scripts/sync_plugin.py --root .`
- **THEN** `tests/token_benchmark.py --check`, `unittest` suites across `skills/apply-flow/scripts`, `skills/plan-roadmap/scripts`, and `tests/`, `scripts/validate_plugin.py --strict`, and `scripts/package_codex.py --check` all exit 0 with zero warnings

### Requirement: Subagent Role Instructions and End-User Manual Guardrail Structural Invariants
`tests/token_benchmark.py` and `tests/test_token_benchmark.py` SHALL enforce a dedicated `subagent_role_instructions_and_manual_guardrails` anchor group on `skills/apply-flow/SKILL.md` (33 total checks across all 4 skills) with strip-mutation regression tests, fail `--check` whenever any anchor pattern is stripped even when size decreases, refresh `docs/benchmarks/token-baseline.json`, and pass multi-harness plugin sync and validation.

#### Scenario: Stripping role-instruction or end-user manual guardrail anchors fails benchmark check
- **WHEN** a strip-mutation test removes any pattern in `apply-flow:subagent_role_instructions_and_manual_guardrails` (role-instruction resolution/injection across `implementer`/`doc_writer`/`verifier`, path-referenced `resolved_path` files, gate precedence, Step 2 end-user-only manual default, Step 3 leakage `[GAP-k]` audit with `template_path`/`doc_writer` override check, or Step 5 `subagents.*.files` denylist) from `skills/apply-flow/SKILL.md`
- **THEN** `python3 tests/token_benchmark.py --check` exits non-zero and names `apply-flow:subagent_role_instructions_and_manual_guardrails` even if Surface 1 token count decreases

#### Scenario: Refreshed baseline and multi-harness plugin checks pass cleanly after Wave 2
- **WHEN** Wave 2 Phase 2 updates `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and syncs manifests via `python3 scripts/sync_plugin.py --root .`
- **THEN** `python3 tests/token_benchmark.py --check`, all `unittest` suites (`skills/apply-flow/scripts`, `skills/plan-roadmap/scripts`, `tests/`), `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` all exit 0 with zero warnings

### Requirement: Configure-Flow Skill Structural Invariants and 5-Skill Baseline
`tests/token_benchmark.py` and `tests/test_token_benchmark.py` SHALL enforce 5 Effectiveness-First anchor groups on `skills/configure-flow/SKILL.md` (38 total checks across all 5 skills), fail `--check` whenever any anchor is stripped even when size decreases, and refresh `docs/benchmarks/token-baseline.json` for the 5-skill layout.

#### Scenario: Stripping any configure-flow invariant anchor fails benchmark check
- **WHEN** a strip-mutation test removes a pattern from any of the 5 `configure-flow` anchor groups (`flow_config_cli_and_hard_stop`, `dry_run_preview_and_interactive_prompting`, `subagent_roles_playbooks_and_gate_precedence`, `sparse_project_overrides_and_reset`, or `docs_templates_and_git_discipline`) in `skills/configure-flow/SKILL.md`
- **THEN** `python3 tests/token_benchmark.py --check` exits non-zero and names the missing `configure-flow` anchor even if Surface 1 token count decreases

#### Scenario: Refreshed 5-skill baseline and full multi-harness validation pass cleanly
- **WHEN** Wave 1 Phase 2 updates `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and syncs manifests via `python3 scripts/sync_plugin.py --root .`
- **THEN** `python3 tests/token_benchmark.py --check`, all `unittest` suites (`skills/apply-flow/scripts`, `skills/plan-roadmap/scripts`, `tests/`), `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` all exit 0 with zero warnings
