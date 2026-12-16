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
In `--check` mode (and reported in all modes), the harness SHALL verify mandatory workflow safety and clarity anchors in `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` and fail `--check` with a non-zero exit code whenever any anchor is missing.

#### Scenario: Intact skills pass all effectiveness anchors
- **WHEN** both `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` preserve their mandatory gate and contract anchors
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
