# Design

## Context

See `proposal.md` for Wave 1 motivation and `openspec/changes/epic-1-token-efficiency/design.md` for the 4-wave architecture and Effectiveness-First Guardrail (`D-005`).

Repository packaging constraints verified during Wave 1 exploration:
- `scripts/package_codex.py` (`CODEX_EXCLUDED_TOP_LEVEL`) and `scripts/validate_plugin.py` (`_SKIP_DIR_NAMES`) already exclude top-level `tests/` and `docs/` from distributed Codex archives and strict plugin checks, while `scripts/` is included in Codex packages.
- `skills/apply-wave/SKILL.md` currently measures 304 lines / 31,592 bytes and `skills/plan-waves/SKILL.md` measures 333 lines / 31,237 bytes.
- All Wave 1 deliverables must run on Python 3 stdlib only, leave `openspec/changes/investigate-workflow-token-burn/` untouched (`epic-1-token-efficiency` `D-004`), and leave existing runtime specs unmodified until Waves 2–4.

## Goals / Non-Goals

**Goals:**
- Deliver a deterministic, stdlib-only CLI (`tests/token_benchmark.py`) and `unittest` suite (`tests/test_token_benchmark.py`) measuring all four token-burn surfaces.
- Pair raw size/token regression gating (`+2%` warn / `+5%` fail) with mandatory Effectiveness-First structural gate checks so downstream waves cannot cut tokens by removing safety gates.
- Produce a committed machine-readable baseline (`docs/benchmarks/token-baseline.json`) and quantitative 4-surface audit + prioritized Waves 2–4 roadmap (`docs/benchmarks/token-audit.md`).
- Support optional repeatable `--transcript <path>` ingestion (JSONL or Markdown/text) without requiring external transcripts for deterministic repo-local runs.

**Non-Goals:**
- Modifying `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, or `skills/apply-wave/scripts/decisions.py` in Wave 1 (all optimizations happen in Waves 2–4).
- Adding third-party tokenizer libraries (e.g., `tiktoken`), network calls, or changes to `scripts/package_codex.py` / `scripts/validate_plugin.py`.

## Architecture

```text
+-----------------------------------------------------------------------+
|                WAVE 1 BENCHMARK & AUDIT ARCHITECTURE                  |
+-----------------------------------------------------------------------+
|                                                                       |
|  Deterministic Repo Inputs              Optional External Input       |
|   * skills/apply-wave/SKILL.md           * --transcript <path>...     |
|     (+ future references/*.md)             (JSONL or Markdown/text)   |
|   * skills/plan-waves/SKILL.md                                        |
|     (+ future references/*.md)                                        |
|   * skills/apply-wave/scripts/decisions.py                            |
|     (temp-dir synthetic N=5, 20, 50 runs)                             |
|                 \                                /                    |
|                  v                              v                     |
|      +----------------------------------------------------+           |
|      |       tests/token_benchmark.py (stdlib CLI)        |           |
|      |  - Surface 1: skill & section bytes/lines/est_tok  |           |
|      |               + intra/cross-skill shingle overlap  |           |
|      |  - Surface 2: decisions.py N=5/20/50 output sizes  |           |
|      |               + static lifecycle validation counts |           |
|      |  - Surface 3: Step 1/2 contract & PASS/FAIL sizes  |           |
|      |  - Surface 4: interactive gate no-reprint audit    |           |
|      |  - Guardrails: Effectiveness-First anchor checks   |           |
|      |  - Gate: --check (+2% warn / +5% fail vs baseline) |           |
|      +-------------------------+--------------------------+           |
|                                |                                      |
|                +---------------+---------------+                      |
|                v                               v                      |
|   docs/benchmarks/token-baseline.json   docs/benchmarks/              |
|   (baseline snapshot & tolerances)      token-audit.md                |
|                                         (4-surface quantitative       |
|                                          audit + Waves 2-4 roadmap)   |
+-----------------------------------------------------------------------+
```

## Decisions

1. **Calibrated Stdlib Regex Estimator Paired with Exact Byte/Line Counts (`D-001`)**
   - *Choice:* Report exact `bytes`, `chars`, and `lines` as primary hard metrics alongside a deterministic Markdown/code-aware heuristic `est_tokens` (regex tokenizing `\w+|[^\w\s]` and chunking tokens longer than 6 characters as `ceil(len / 4)`).
   - *Rationale:* Zero third-party dependencies, 100% deterministic across platforms, and far more representative of punctuation-, flag-, and path-heavy Markdown/CLI outputs than plain `chars / 4`.
   - *Alternatives Considered:* Plain `ceil(chars / 4)` (undercounts punctuation-heavy CLI flags, YAML, and code fences); third-party BPE libraries (violates stdlib-only requirement).

2. **Dev-Only Artifact Placement in `tests/` and `docs/benchmarks/` (`D-002`)**
   - *Choice:* Place `tests/token_benchmark.py` and `tests/test_token_benchmark.py` in `tests/`, and commit `docs/benchmarks/token-baseline.json` and `docs/benchmarks/token-audit.md` in `docs/benchmarks/`.
   - *Rationale:* Both `tests/` and `docs/` are already excluded by `CODEX_EXCLUDED_TOP_LEVEL` in `scripts/package_codex.py` and `_SKIP_DIR_NAMES` in `scripts/validate_plugin.py`. This keeps distributed plugin packages lean without modifying packaging scripts and enables `python3 -m unittest discover -s tests -v`.
   - *Alternatives Considered:* Placing the benchmark script in `scripts/` (would bundle dev-only benchmark tooling into every Codex archive).

3. **4-Surface Metric Schema and `+2%` Warn / `+5%` Fail Regression Gate (`D-003`)**
   - *Choice:* Measure all four surfaces in a single deterministic JSON schema:
     - `surface_1_skills`: per-skill (`apply-wave`, `plan-waves`, plus any `references/*.md` when present) totals, per-`##`-section breakdown, and normalized 6-word shingle duplication ratios (intra-file and cross-skill).
     - `surface_2_cli`: synthetic temp-workspace `decisions.py` `summary --markdown` and `list` output sizes at `N = 5, 20, 50` decisions, plus static lifecycle command counts (`decisions.py validate`, `openspec validate`, `openspec status`, `openspec list`) referenced in `SKILL.md`.
     - `surface_3_subagents`: static sizes of Step 1 dispatch and Step 2 verifier contract blocks in `apply-wave/SKILL.md` plus representative simulated Step 2 PASS vs. FAIL verifier payloads.
     - `surface_4_gates`: inventory of interactive stop/approval gates in `apply-wave` (Step 0, Pre-Step 1, Step 4) and `plan-waves` (Tier 1/2 Explore & Commit Plan), recording whether each defines an explicit no-reprint/non-echo post-approval rule.
     - Regression policy: `--check` emits warnings above `+2%` and fails non-zero above `+5%` over `docs/benchmarks/token-baseline.json` on any tracked surface total; `--write-baseline` refreshes the committed baseline deliberately after optimization waves.
   - *Rationale:* Balances regression protection with low churn while covering every surface targeted by Waves 2–4.
   - *Alternatives Considered:* Hard-failing on any `+1` byte drift (too brittle for minor wording fixes); tracking only `SKILL.md` bytes (blind to CLI output and gate bloat).

4. **Optional Repeatable `--transcript <path>` Ingestion (`D-004`)**
   - *Choice:* Accept zero or more `--transcript <path>` flags parsing JSONL session logs (extracting text/tool-call payloads across common message structures) or plain Markdown/text transcripts into an optional `"transcripts"` section reporting turn count, `openspec`/`decisions.py` CLI invocation counts, and `est_tokens`.
   - *Rationale:* Lets maintainers analyze real sessions when available while keeping default runs 100% repo-local and reproducible (`epic-1-token-efficiency` `D-003`).
   - *Alternatives Considered:* Requiring local transcript fixtures in the repo (bloats git history and leaks environment-specific paths).

5. **Effectiveness-First Structural Gate Invariants in `--check` (`D-005`)**
   - *Choice:* Embed explicit anchor assertions in `--check` covering:
     - `skills/apply-wave/SKILL.md`: Explore-First Gate (auto-proceed + hard stops), Model Tier Policy (lower-tier Step 1 + higher-tier Step 2), independent Step 2 `VERDICT: PASS`/`FAIL`, Step 3 archive + `decisions.py sync`, Step 4 simple-footprint denylist + no-reprint rule, and missing/broken `openspec` & `decisions.py` hard stops.
     - `skills/plan-waves/SKILL.md`: 3-tier cascade, Naming Contract (`epic-<E>-<short-name>`, per-epic `wave-1` reset, verbatim `<wave-prefix>`), Explore-First Gate, proposal-only child handoff rule, `decisions.py` tracking/promotion, and Commit Plan approval + no-reprint rule.
   - *Rationale:* Directly operationalizes `epic-1-token-efficiency` `D-005` so downstream compaction cannot game size metrics by deleting mandatory safety or clarity rules.
   - *Alternatives Considered:* Relying solely on manual code review during Wave 2 (error-prone under aggressive text edits).

6. **Atomic Phase Decomposition (`D-006`)**
   - *Choice:* Derive `<wave-prefix>` verbatim as `epic-1-token-efficiency-wave-1` and split Wave 1 into two cohesive Tier 3 phases:
     1. `epic-1-token-efficiency-wave-1-phase-1-benchmark-harness`: Deliver `tests/token_benchmark.py` and `tests/test_token_benchmark.py` implementing all four surface analyzers, token estimator, Effectiveness-First invariant checks, regression gating, and optional `--transcript` parsing.
     2. `epic-1-token-efficiency-wave-1-phase-2-baseline-and-audit-report` *(Depends on Phase 1)*: Run the Phase 1 harness to generate and commit `docs/benchmarks/token-baseline.json` and author `docs/benchmarks/token-audit.md` (4-surface quantitative breakdown + prioritized Waves 2–4 optimization roadmap), verifying `--check` and full plugin validation pass cleanly.
   - *Rationale:* Clean separation between reusable measurement code/tests and committed baseline/analytical deliverables keeps each phase small, focused, and independently verifiable.
   - *Alternatives Considered:* Combining harness code, tests, baseline JSON, and the audit report into a single large phase (harder to review and mixes code verification with analytical roadmap authorship).

## Risks / Trade-offs

- **Regex token heuristic diverges slightly from provider-specific BPE tokenizers** -> Mitigated by pairing `est_tokens` with exact `bytes`/`chars`/`lines` and tracking relative deltas against a fixed repo-local baseline rather than billing estimates.
- **Anchor checks could be overly fragile to benign wording changes in Wave 2** -> Mitigated by matching semantic/structural patterns (canonical command names, section/gate keywords, regex patterns) rather than brittle full-sentence string equality.
- **Synthetic `decisions.py` benchmarks invoking subprocesses could slow unit tests** -> Mitigated by using fast `tempfile.TemporaryDirectory` fixtures (or direct CLI entrypoint calls in temp dirs) so the full benchmark + test suite completes in under a few seconds.
