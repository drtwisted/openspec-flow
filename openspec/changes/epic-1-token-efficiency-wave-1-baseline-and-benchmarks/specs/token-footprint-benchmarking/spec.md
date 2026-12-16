# Spec Delta

## Purpose

Defines the reproducible, Python 3 stdlib-only token-footprint benchmarking, 4-surface quantitative audit, effectiveness-first invariant checking, regression gating, and atomic phase decomposition for Wave 1 of `epic-1-token-efficiency`.

## ADDED Requirements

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
In check mode, the benchmark tool SHALL verify that required workflow safety and clarity anchors remain present in `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` so skill compaction cannot pass token checks by stripping mandatory gates.

#### Scenario: Stripping a mandatory gate fails check mode even when size drops
- **WHEN** a skill file removes a mandatory anchor such as the Explore-First Gate, Model Tier Policy, independent Step 2 `VERDICT: PASS`/`FAIL`, Step 3 `decisions.py sync`, Step 4 simple-footprint denylist or no-reprint rule, broken-CLI hard stop, or 3-tier Naming Contract
- **THEN** check mode fails with a non-zero exit code and identifies every missing invariant anchor

#### Scenario: Complete safety anchors pass invariant verification
- **WHEN** both `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` retain all required safety and clarity anchors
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
