# Design

## Context

Implements Phase 2 (the final phase) of `epic-1-token-efficiency-wave-1-baseline-and-benchmarks`, building directly on Phase 1's archived benchmark harness (`tests/token_benchmark.py` and `tests/test_token_benchmark.py`). All target locations (`docs/benchmarks/token-baseline.json` and `docs/benchmarks/token-audit.md`) and verification rules are settled in Wave 1's `design.md` (`D-002`, `D-003`, `D-005`, `D-006`).

## Goals / Non-Goals

**Goals:**
- Generate and commit the canonical pre-optimization baseline JSON at `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json`.
- Author a clear, quantitative, evidence-backed 4-surface audit and prioritized Waves 2–4 optimization roadmap at `docs/benchmarks/token-audit.md` whose every figure matches `docs/benchmarks/token-baseline.json` verbatim.
- Verify that default `python3 tests/token_benchmark.py --check`, `unittest` discovery, `test_decisions.py`, strict plugin validation, and Codex packaging check all pass cleanly.

**Non-Goals:**
- Editing `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, `skills/apply-wave/scripts/decisions.py`, `tests/token_benchmark.py`, or any plugin manifests.
- Performing Wave 2–4 optimizations prematurely.

## Decisions

1. **Generate `docs/benchmarks/token-baseline.json` Strictly via CLI (`--write-baseline`)**
   - *Choice:* Produce `docs/benchmarks/token-baseline.json` solely by executing `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` with zero hand-editing.
   - *Rationale:* Guarantees exact schema alignment (`schema_version`, `thresholds`, 4 surfaces, 12 effectiveness invariants) and zero diff when verified by `python3 tests/token_benchmark.py --check`.
   - *Alternatives Considered:* Hand-curating summary JSON (error-prone and breaks byte-exact reproducibility).

2. **Structure `docs/benchmarks/token-audit.md` Around the 4 Surfaces + Ranked Waves 2–4 Roadmap**
   - *Choice:* Organize `docs/benchmarks/token-audit.md` into:
     1. **Executive Summary** (overall 4-surface baseline totals, reproducibility command, and Effectiveness-First Guardrail framing).
     2. **Surface 1: Skill Prompt Footprint & Duplication** (per-skill totals, full `##`-section tables for `apply-wave` and `plan-waves`, intra-file & cross-skill 6-word shingle duplication ratios, and concrete data for Wave 2's `references/*.md` vs. single-file compaction trade-off).
     3. **Surface 2: CLI Output Scaling & Lifecycle Validation Churn** (`decisions.py` `summary --markdown` and `list` byte/token scaling at `N = 5, 20, 50` plus static per-lifecycle `decisions.py validate`, `openspec validate`, `openspec status`, and `openspec list` invocation counts for Wave 3).
     4. **Surface 3: Step 1 Dispatch & Step 2 Verifier Payloads** (Step 1/Step 2 contract sizes and simulated PASS vs. FAIL verifier payload asymmetry for Wave 4).
     5. **Surface 4: Interactive Stop/Approval Gate Echo Audit** (all 5 gates across `apply-wave` and `plan-waves`, highlighting the 3 gates currently lacking explicit no-reprint rules).
     6. **Prioritized Optimization Roadmap (Waves 2–4)** (ranked table mapping each hotspot -> target wave -> baseline footprint -> expected savings -> Effectiveness-First Guardrail risk & mitigation).
   - *Rationale:* Gives Waves 2, 3, and 4 immediately actionable, verified baseline numbers tied directly to the committed JSON snapshot.
   - *Alternatives Considered:* Raw dump of `--markdown` output without analytical breakdown or ranked Waves 2–4 roadmap (misses Wave 1's proposal requirement for a prioritized roadmap).

## Risks / Trade-offs

- **Numeric drift between `token-audit.md` tables and `token-baseline.json`** -> Mitigated by reading exact values directly from `docs/benchmarks/token-baseline.json` when authoring `docs/benchmarks/token-audit.md` and verifying numbers in Step 2 independent verification.
