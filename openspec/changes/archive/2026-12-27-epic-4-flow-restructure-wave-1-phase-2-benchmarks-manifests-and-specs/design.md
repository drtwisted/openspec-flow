# Design: Phase 2 — Benchmarks, Multi-Harness Manifests & Stale-Reference Guard

## Context

See `proposal.md` — Why, and parent Wave 1 `openspec/changes/epic-4-flow-restructure-wave-1-apply-flow/design.md` (decisions D3–D4).

Phase 1 cleanly moved `skills/apply-wave/` to `skills/apply-flow/`, generalized standalone + wave-phase execution, updated sibling skills, `README.md`, `agent-plugin.json`, and release tooling/CI workflow/tests, and synced 6 main specs. Phase 2 finishes Wave 1 by migrating the token benchmark harness and tests to `apply-flow`, adding the automated zero-stale-`apply-wave`-reference regression guard, refreshing `docs/benchmarks/token-baseline.json`, and syncing/strictly validating all four multi-harness plugin manifests.

## Goals / Non-Goals

**Goals:**
- Migrate every `apply-wave` anchor, key, fixture path, and script lookup in `tests/token_benchmark.py` and `tests/test_token_benchmark.py` to `apply-flow`.
- Add a deterministic regression test in `tests/test_token_benchmark.py` verifying zero `apply-wave` occurrences across active `skills/`, `scripts/`, `.github/workflows/release.yml`, `README.md`, `agent-plugin.json`, and synced manifests (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`, `package.json`, `plugin.json`, `opencode.json`), ignoring `openspec/changes/archive/`, `openspec/decisions/`, and `__pycache__`.
- Refresh `docs/benchmarks/token-baseline.json` and verify `--check` passes with zero warnings.
- Sync and strictly verify all four target manifests (`sync_plugin.py --root .`, `validate_plugin.py --root . --strict`, `package_codex.py --root . --check`) plus full unit test suites.

**Non-Goals:**
- Changing skill workflows (`skills/apply-flow/`, `skills/plan-waves/`, `skills/configure-models/`) unless a benchmark check uncovers an unintended anchor mismatch.
- Editing historical records (`CHANGELOG.md`, `docs/benchmarks/token-audit.md`, `openspec/changes/archive/`, `openspec/decisions/`).

## Decisions

### D1. Stale-Reference Regression Test Scope and Failure Diagnostics
- **Choice:** Add a helper and `unittest` test method in `tests/test_token_benchmark.py` that scans all UTF-8 text files under `skills/`, `scripts/`, `.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`, plus `.github/workflows/release.yml`, `README.md`, `agent-plugin.json`, `package.json`, `plugin.json`, and `opencode.json` (skipping `__pycache__` directories and binary files), matching `apply-wave` (case-insensitive) and reporting exact `relative/path:line: <snippet>` entries on failure. Also test the helper against a temporary directory containing a synthetic stale `apply-wave` reference to prove the guard catches regressions.
- **Rationale:** Covers every active runtime, manifest, CI, and doc surface while cleanly excluding historical archives (`openspec/changes/archive/`, `openspec/decisions/`, `CHANGELOG.md`, `docs/benchmarks/token-audit.md`), and self-tests its detection logic.
- **Alternatives Considered:**
  - *Scan entire repository with an allowlist:* Fragile against new historical docs or future archived OpenSpec changes.

### D2. Refresh Baseline In-Place Without Lowering Anchor Coverage
- **Choice:** Keep all 12 `apply-flow`, 9 `plan-waves`, and 5 `configure-models` Effectiveness-First anchors plus 5/5 Surface 4 interactive gate non-echo checks intact while migrating identifiers from `apply-wave` to `apply-flow`, then regenerate `docs/benchmarks/token-baseline.json` using `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json`.
- **Rationale:** Preserves 100% of safety anchor enforcement and gives downstream Waves 2–3 an accurate post-Wave-1 baseline.

## Risks / Trade-offs

- **Synced manifests touch `package.json` / plugin manifests** -> Mitigation: `package.json` and plugin manifest updates are expected outputs of `scripts/sync_plugin.py --root .`; Step 4 will naturally enforce the non-simple Commit Plan approval gate before any git commit.
