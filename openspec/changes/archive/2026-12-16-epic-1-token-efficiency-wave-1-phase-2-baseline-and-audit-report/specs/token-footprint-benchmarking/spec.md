# Spec Delta

## ADDED Requirements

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
