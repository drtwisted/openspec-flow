# Design

## Context

Implements Phase 1 of `epic-1-token-efficiency-wave-1-baseline-and-benchmarks` (`openspec/changes/epic-1-token-efficiency-wave-1-baseline-and-benchmarks/design.md`). All architecture decisions (`D-001`–`D-006`) are settled in the parent wave. This phase delivers only `tests/token_benchmark.py` and `tests/test_token_benchmark.py` (Python 3 stdlib only, zero modifications to `skills/`, `scripts/`, or `docs/`).

## Goals / Non-Goals

**Goals:**
- Provide a clean, modular, zero-dependency Python 3 module (`tests/token_benchmark.py`) usable both as a CLI (`python3 tests/token_benchmark.py ...`) and importable by `tests/test_token_benchmark.py`.
- Keep total runtime fast (<3s) and 100% deterministic across repeated runs and platforms.
- Cover all four surfaces, regression thresholds, Effectiveness-First structural anchors, and optional `--transcript` parsing with thorough `unittest` coverage.

**Non-Goals:**
- Generating or committing `docs/benchmarks/token-baseline.json` or `docs/benchmarks/token-audit.md` (deferred to Phase 2: `epic-1-token-efficiency-wave-1-phase-2-baseline-and-audit-report`).
- Modifying `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, `skills/apply-wave/scripts/decisions.py`, or any packaging scripts.

## Decisions

1. **CLI Interface & Flags (`tests/token_benchmark.py`)**
   - `--root <path>`: repository root (defaults to parent of `tests/`).
   - `--json`: emit deterministic pretty-printed JSON (`sort_keys=True`, trailing newline) to stdout.
   - `--markdown`: emit concise Markdown summary (default when neither `--json` nor `--write-baseline` is specified).
   - `--baseline <path>`: path to baseline JSON (defaults to `<root>/docs/benchmarks/token-baseline.json`).
   - `--write-baseline [path]`: write deterministic baseline JSON snapshot (to `<path>` if given, else `--baseline`).
   - `--check`: evaluate Effectiveness-First structural anchors AND compare current surface totals against `--baseline` (`warn_pct=2.0`, `fail_pct=5.0`); exit `0` on pass/warn-only, exit `1` on any `+5%` regression, missing baseline, or failed effectiveness anchor.
   - `--warn-pct <float>` / `--fail-pct <float>`: optional threshold overrides (default `2.0` / `5.0`).
   - `--transcript <path>` (repeatable `action="append"`): parse JSONL or Markdown/text session logs into optional `"transcripts"` section.

2. **Metric Calculation Details**
   - **Estimator (`estimate_tokens(text)`):** Find all regex matches for `r"\w+|[^\w\s]"`; each token contributes `1` if `len(tok) <= 6` else `math.ceil(len(tok) / 4)`. Pair with `measure_text(text) -> {"bytes": ..., "chars": ..., "lines": ..., "words": ..., "est_tokens": ...}`.
   - **Surface 1 (`surface_1_skills`):** Scan `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, and any sorted `skills/<name>/references/*.md`. Split each `SKILL.md` into `## ` sections with per-section metrics. Compute 6-word normalized (lowercased alphanumeric) shingle duplication ratios:
     - `intra_file_duplication_ratio`: fraction of total 6-word shingles in a file that repeat at least once inside that same file.
     - `cross_skill_overlap_ratio`: Jaccard/overlap fraction of unique 6-word shingles shared between `apply-wave/SKILL.md` and `plan-waves/SKILL.md`.
     - Tracked total metric: `total_est_tokens` and `total_bytes` across all discovered skill files.
   - **Surface 2 (`surface_2_cli`):** Create an isolated `tempfile.TemporaryDirectory`, initialize a minimal `openspec/changes/bench-phase/` directory, and invoke `skills/apply-wave/scripts/decisions.py` (`add` in deterministic order using fixed titles/choices/rationales, alternating attended/unattended and stages, then `summary --change bench-phase --markdown` and `list --change bench-phase`) at `N = 5, 20, 50` (loading `decisions.py` via `importlib` or running cleanly with fixed synthetic inputs—capturing stdout verbatim so timestamps/temp paths never perturb output bytes). Also compute static lifecycle command reference counts in `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` for `decisions.py validate`, `openspec validate`, `openspec status`, and `openspec list`.
     - Tracked total metric: `synthetic_output_total_est_tokens` (sum of `summary` + `list` `est_tokens` at `N=5, 20, 50`) and `static_lifecycle_command_refs`.
   - **Surface 3 (`surface_3_subagents`):** Extract `Step 1` and `Step 2` section sizes from `skills/apply-wave/SKILL.md` (capturing dispatch instructions and verifier contract footprints) plus deterministic representative simulated Step 2 verifier responses for a 5-task phase (`simulated_pass` with per-task PASS table + decision audit + commands + `VERDICT: PASS`; `simulated_fail` with 2 verified gaps + retry context + `VERDICT: FAIL`).
     - Tracked total metric: `contract_total_est_tokens` (Step 1 + Step 2 sections).
   - **Surface 4 (`surface_4_gates`):** Inspect interactive stop/approval gates across `skills/apply-wave/SKILL.md` (`Step 0 Explore-First Gate`, `Pre-Step 1 Execution Plan Gate`, `Step 4 Commit Plan Gate`) and `skills/plan-waves/SKILL.md` (`Tier 1/2 Explore-First Gate`, `Tier 1/2 Commit Plan Gate`), reporting each gate's byte/token footprint and boolean `has_no_reprint_rule` (detecting explicit non-echo / no-reprint post-approval guidance).
     - Tracked total metric: `gates_without_no_reprint_rule` (count) and `gates_total_est_tokens`.

3. **Effectiveness-First Structural Invariants (`effectiveness_invariants`)**
   - Evaluate named regex/pattern anchor groups (resistant to benign rewording, strict on safety semantics):
     - `apply-wave`:
       1. `explore_first_gate`: matches Explore-First Gate auto-proceed and `openspec-explore` hard-stop criteria.
       2. `model_tier_policy`: matches lower-tier Step 1 implementer (`Hydrogen` / `flash`) and higher-tier Step 2 verifier (`Neon` / `inherit` / `pro`).
       3. `step_2_independent_verdict`: matches independent verifier requirement plus `VERDICT: PASS` and `VERDICT: FAIL`.
       4. `step_3_archive_and_decision_sync`: matches phase archive plus `decisions.py` `sync`.
       5. `step_4_commit_denylist_and_no_reprint`: matches non-simple Commit Plan hard-stop denylist (manifests/lockfiles/CI/dirty tree) AND post-approval no-reprint rule.
       6. `broken_cli_hard_stops`: matches hard stop when `openspec` CLI is missing/broken AND hard stop when `decisions.py` cannot run.
     - `plan-waves`:
       1. `three_tier_cascade`: matches Tier 1 Epic, Tier 2 Wave, and Tier 3 Phase cascade.
       2. `naming_contract`: matches `epic-<E>-<short-name>`, `wave-1` reset per epic, and verbatim `<wave-prefix>` phase naming.
       3. `explore_first_gate`: matches mandatory Explore-First Gate (`openspec-explore` + fast-path confirmation).
       4. `proposal_only_handoffs`: matches proposal-only child handoff rule (no speculative `specs/`/`design.md`/`tasks.md` in child handoffs).
       5. `decision_tracking_and_promotion`: matches `decisions.py` recording and `--from-session` promotion.
       6. `commit_plan_approval_and_no_reprint`: matches mandatory Commit Plan approval before `git commit` AND post-approval no-reprint guardrail.

4. **Deterministic Synthetic `decisions.py` Execution**
   - To guarantee `surface_2_cli` outputs are 100% deterministic across runs (zero date/timestamp or temp-path variance):
     - Notice `decisions.py list` and `decisions.py summary --markdown` render Scope, ID, Mode, Actor, Stage, Status, Title, Choice, Rationale (no wall-clock timestamps or absolute temp paths!). We will verify this explicitly in `test_token_benchmark.py` by running measurement twice and asserting byte-for-byte identical JSON!
     - Invoking `decisions.main([...])` in-process via `importlib` + `contextlib.redirect_stdout` (or subprocess) against a `tempfile.TemporaryDirectory` keeps execution super fast (<1s) with zero mutation of the repository.

## Risks / Trade-offs

- **In-process import of `decisions.py` mutating global state** -> Mitigated by loading `decisions.py` cleanly without mutating module globals (passing explicit `--openspec-dir <tmp>` on every call) and verifying repeated runs produce byte-identical output.
- **Section-header regexes changing in Wave 2 compaction** -> Mitigated by matching flexible heading patterns (e.g., `^##\s+Step\s+1\b`, `^##\s+Step\s+2\b`) so Wave 2 can tighten section titles without breaking Surface 3/4 extraction.
