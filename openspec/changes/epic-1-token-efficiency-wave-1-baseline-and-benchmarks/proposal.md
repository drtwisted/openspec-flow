# Proposal

## Why

Optimizing `openspec-flow` without quantitative baseline evidence risks cutting helpful context while missing the highest-leverage token-burn sources—violating our Effectiveness-First Guardrail (never sacrifice workflow effectiveness, safety, or end-to-end execution efficiency for the mere sake of lower token usage). Wave 1 establishes an evidence-backed audit of all four token-burn surfaces and ships a reproducible, stdlib-only local benchmark and regression harness that Waves 2–4 validate against.

## What Changes

Investigate and decompose Wave 1 (`epic-1-token-efficiency-wave-1-baseline-and-benchmarks`) to deliver:

- **4-surface quantitative audit:** Measure baseline token/byte footprint across:
  1. `skills/apply-wave/SKILL.md` (304 lines / 31.6 KB) and `skills/plan-waves/SKILL.md` (333 lines / 31.2 KB), including section-by-section size and duplicated prose/tables across Overview, Steps, Rationalizations, and Red Flags.
  2. CLI & validation churn per phase lifecycle (`decisions.py validate`, `openspec validate`, `openspec status`, `openspec list --json`) and `decisions.py summary` / `list` Markdown output scaling across small, medium, and large decision counts.
  3. Step 1 implementer and Step 2 verifier prompt/response payload sizes (PASS vs. FAIL runs and retry loops).
  4. Remaining interactive stop/approval gates (Step 0, Pre-Step 1, `plan-waves` Tier 1/2) for cross-turn output duplication.
- **Reproducible stdlib-only benchmark & regression harness:** Design and deliver a zero-dependency Python 3 script (plus unit tests) that computes deterministic footprint metrics from the repository, emits structured JSON + concise Markdown reports, enforces configurable budget/regression checks, and optionally ingests external session transcript paths when provided.
- **Prioritized optimization roadmap:** Rank findings by net impact (token reduction without sacrificing workflow effectiveness or execution efficiency) to guide Waves 2–4.
- **Handoff Output:** Atomic proposal-only Tier 3 phase handoffs named `epic-1-token-efficiency-wave-1-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

- `token-footprint-benchmarking`: Reproducible, stdlib-only measurement and regression checking of `openspec-flow` skill prompts, CLI outputs, and workflow token-burn surfaces.

### Modified Capabilities

<!-- None expected in Wave 1; downstream behavioral spec changes belong in Waves 2-4. -->

## Impact

- **Parent epic:** `openspec/changes/epic-1-token-efficiency/`
- **Depends on:** None (first unblocked wave in `epic-1-token-efficiency`)
- **Consumed by:** `epic-1-token-efficiency-wave-2-skill-prompt-compaction`, `epic-1-token-efficiency-wave-3-cli-and-validation-trim`, `epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`
- **Open Questions to Investigate:**
  1. Which deterministic stdlib-only token estimator (e.g., char/4 + word/token heuristic or calibrated approximation) gives the best accuracy and zero-dependency portability for tracking skill and CLI footprint deltas?
  2. Where should the benchmark/budget script and baseline snapshot live in the repo so `scripts/validate_plugin.py --strict` and `scripts/package_codex.py --check` stay completely clean and portable?
  3. Which concrete metrics (per-skill byte/token counts, duplicated prose ratio, CLI output bytes at N=5/20/50 decisions, validation call counts per phase) should be tracked in the baseline JSON and enforced as regression gates?
  4. What optional input interface should accept real external `apply-wave` / `plan-waves` session transcripts (if supplied) without making transcripts a prerequisite for deterministic repo-local runs?
  5. What effectiveness/clarity checks should accompany size metrics so future edits cannot game token budgets by stripping essential gate clarity?
