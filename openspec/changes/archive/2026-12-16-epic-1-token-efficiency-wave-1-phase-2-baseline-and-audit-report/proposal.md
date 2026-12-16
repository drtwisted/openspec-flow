# Proposal

## Why

Once `tests/token_benchmark.py` is implemented and tested in Phase 1, Wave 1 must capture the committed pre-optimization baseline snapshot and produce a concrete, evidence-backed 4-surface quantitative audit and prioritized optimization roadmap so Waves 2–4 target the highest-leverage token-burn sources under the Effectiveness-First Guardrail.

## What Changes

Run the Phase 1 benchmark harness against the unmodified repository and commit the Wave 1 baseline and analytical deliverables under `docs/benchmarks/` (excluded from distributed Codex archives and plugin validation):

- `docs/benchmarks/token-baseline.json`:
  - Generated via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json`, capturing deterministic baseline measurements across all four surfaces, effectiveness invariant pass status, and configured `+2%` warn / `+5%` fail regression thresholds.
- `docs/benchmarks/token-audit.md`:
  - Human-readable quantitative 4-surface audit grounded in the committed baseline JSON:
    1. Skill prompt section-by-section breakdown and intra-file / cross-skill duplication hotspots across `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` (with data to inform Wave 2's `references/*.md` decision).
    2. `decisions.py` `summary --markdown` and `list` scaling across `N = 5, 20, 50` decisions plus per-phase validation call inventory for Wave 3.
    3. Step 1 dispatch and Step 2 PASS vs. FAIL verifier payload breakdown for Wave 4.
    4. Interactive stop/approval gate echo-guardrail audit across `apply-wave` and `plan-waves`.
  - Prioritized optimization roadmap for Waves 2–4 ranked by net impact (token reduction paired with Effectiveness-First Guardrail risk/efficiency assessment).
- Full end-to-end verification that `python3 tests/token_benchmark.py --check`, `python3 -m unittest discover -s tests -v`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` all pass cleanly.

## Capabilities

### New Capabilities

- `token-footprint-benchmarking`: Commits the verified repo-local baseline snapshot (`docs/benchmarks/token-baseline.json`) and 4-surface quantitative audit report (`docs/benchmarks/token-audit.md`) consumed by Waves 2–4.

### Modified Capabilities

<!-- None; existing skills and decisions.py remain unmodified in Wave 1. -->

## Impact

- **Parent wave:** `openspec/changes/epic-1-token-efficiency-wave-1-baseline-and-benchmarks/`
- **Depends on:** `epic-1-token-efficiency-wave-1-phase-1-benchmark-harness`
- **Consumed by:** `epic-1-token-efficiency-wave-2-skill-prompt-compaction`, `epic-1-token-efficiency-wave-3-cli-and-validation-trim`, `epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`
- **Files touched at apply time:** `docs/benchmarks/token-baseline.json`, `docs/benchmarks/token-audit.md`
