# Proposal

## Why

After Phase 1 introduces the 5th skill (`skills/configure-flow/`) and updates cross-links and plugin metadata, the benchmark harness must lock `configure-flow`'s core safety and UX invariants against future compaction drift, recalibrate `docs/benchmarks/token-baseline.json` for the 5-skill layout, and synchronize/validate all multi-harness plugin manifests and Codex packaging.

## What Changes

- Update `tests/token_benchmark.py`:
  - Add `_CONFIGURE_FLOW_ANCHORS` with 5 Effectiveness-First anchor groups (`flow_config_cli_and_hard_stop`, `dry_run_preview_and_interactive_prompting`, `subagent_roles_playbooks_and_gate_precedence`, `sparse_project_overrides_and_reset`, and `docs_templates_and_git_discipline`) and register `"configure-flow"` in `evaluate_effectiveness_invariants()` (raising total checks across all 5 skills from `33` to `38`).
- Update `tests/test_token_benchmark.py`:
  - Update total anchor assertions from `33` to `38` and verify `skills/configure-flow/SKILL.md` appears in Surface 1.
  - Add strip-mutation regression entries in `test_stripping_mandatory_anchors_fails_check_even_when_smaller` covering every pattern across all 5 `configure-flow` anchor groups.
  - Add a dedicated `test_configure_flow_anchors_pass` test method verifying all 5 `configure-flow` anchor groups pass cleanly.
- Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and confirm `python3 tests/token_benchmark.py --check` exits 0 with zero warnings.
- Run multi-harness plugin sync, strict validation, Codex packaging check, and full `unittest` suites:
  - `python3 scripts/sync_plugin.py --root .`
  - `python3 scripts/validate_plugin.py --root . --strict`
  - `python3 scripts/package_codex.py --root . --check`
  - `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`
  - `python3 -m unittest discover -s skills/plan-roadmap/scripts -p 'test_*.py' -v`
  - `python3 -m unittest discover -s tests -p 'test_*.py' -v`
- Sync delta spec for `token-footprint-benchmarking`.

## Capabilities

### New Capabilities

<!-- None; modifies existing token-footprint-benchmarking capability. -->

### Modified Capabilities

- `token-footprint-benchmarking`: Add 5 Effectiveness-First anchor groups for `skills/configure-flow/SKILL.md` (38 total checks across 5 skills), strip-mutation tests, refreshed `docs/benchmarks/token-baseline.json`, and verified multi-harness manifest sync/packaging parity.

## Impact

- **Parent Wave:** `openspec/changes/epic-6-configure-flow-wave-1-configure-flow-skill/`
- **Depends on:** `epic-6-configure-flow-wave-1-phase-1-skill-and-cross-links`
- **Consumed by:** CI/release checks and all multi-harness distributions (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`)
- **Target files:** `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, `openspec/specs/token-footprint-benchmarking/spec.md`, and synced plugin manifests (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`, `agent-plugin.json` if touched by sync)
