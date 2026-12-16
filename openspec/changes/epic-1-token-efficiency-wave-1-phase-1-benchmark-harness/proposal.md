# Proposal

## Why

Wave 1 (`epic-1-token-efficiency-wave-1-baseline-and-benchmarks`) requires a reproducible, zero-dependency Python 3 measurement and regression-gating CLI before generating baseline snapshots or optimizing skill prompts and CLI outputs in Waves 2–4. Delivering the benchmark harness and its unit test suite as an isolated first phase ensures all measurement logic, effectiveness invariants, and regression checks are verified independently before authoring the baseline audit report.

## What Changes

Deliver the stdlib-only token-footprint benchmark CLI and its `unittest` suite under `tests/` (excluded from distributed Codex archives and plugin validation):

- `tests/token_benchmark.py`:
  - Calibrated deterministic stdlib token estimator (`est_tokens`: regex splitting identifiers/punctuation and chunking tokens >6 chars at `ceil(len/4)`) paired with exact `bytes`, `chars`, and `lines`.
  - **Surface 1 analyzer (Skills):** Per-skill and per-`##`-section footprints for `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, and any future `references/*.md`, plus intra-file and cross-skill normalized 6-word shingle duplication ratios.
  - **Surface 2 analyzer (CLI & Validation):** Temp-workspace synthetic benchmarks measuring `skills/apply-wave/scripts/decisions.py` `summary --markdown` and `list` output sizes at `N = 5, 20, 50` decisions, plus static lifecycle command counts (`decisions.py validate`, `openspec validate`, `openspec status`, `openspec list`) extracted from `SKILL.md`.
  - **Surface 3 analyzer (Subagent Payloads):** Static measurement of Step 1 dispatch and Step 2 verifier contract blocks in `apply-wave/SKILL.md`, plus representative simulated Step 2 PASS vs. FAIL verifier payloads.
  - **Surface 4 analyzer (Interactive Gates):** Static inventory of interactive stop/approval gates across `apply-wave` and `plan-waves` with explicit no-reprint/non-echo post-approval rule detection.
  - **Effectiveness-First structural invariant checks (`D-005`):** Semantic/structural anchor assertions for both skills enforced in `--check` mode so stripping mandatory safety gates fails even when byte/token counts drop.
  - **CLI modes:** `--json`, `--markdown` (or default summary report), `--check` (`+2%` warn / `+5%` fail against baseline JSON, plus effectiveness invariants), `--write-baseline <path>`, `--baseline <path>`, and optional repeatable `--transcript <path>` ingestion (JSONL or Markdown/text logs).
- `tests/test_token_benchmark.py`:
  - Comprehensive `unittest` suite verifying determinism, estimator behavior, all four surface analyzers, regression thresholds (`<=+2%` pass, `+2%..+5%` warn, `>+5%` fail), Effectiveness-First invariant failures when mandatory gates are stripped, `--write-baseline`, and optional `--transcript` parsing (JSONL, text, and missing-file error handling).

## Capabilities

### New Capabilities

- `token-footprint-benchmarking`: Implements the deterministic 4-surface measurement engine, calibrated stdlib token estimator, Effectiveness-First structural invariant verifier, `+2%`/`+5%` baseline regression gate, and optional `--transcript` parser.

### Modified Capabilities

<!-- None; existing skills and decisions.py are not modified in Wave 1. -->

## Impact

- **Parent wave:** `openspec/changes/epic-1-token-efficiency-wave-1-baseline-and-benchmarks/`
- **Depends on:** None
- **Consumed by:** `epic-1-token-efficiency-wave-1-phase-2-baseline-and-audit-report`, plus Waves 2–4 regression checks
- **Files touched at apply time:** `tests/token_benchmark.py`, `tests/test_token_benchmark.py` (strictly stdlib-only Python 3; zero changes to `skills/`, `scripts/`, or existing manifests)
