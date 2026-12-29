# Spec Delta

## ADDED Requirements

### Requirement: Configure-Flow Skill Structural Invariants and 5-Skill Baseline
`tests/token_benchmark.py` and `tests/test_token_benchmark.py` SHALL enforce 5 Effectiveness-First anchor groups on `skills/configure-flow/SKILL.md` (38 total checks across all 5 skills), fail `--check` whenever any anchor is stripped even when size decreases, and refresh `docs/benchmarks/token-baseline.json` for the 5-skill layout.

#### Scenario: Stripping any configure-flow invariant anchor fails benchmark check
- **WHEN** a strip-mutation test removes a pattern from any of the 5 `configure-flow` anchor groups (`flow_config_cli_and_hard_stop`, `dry_run_preview_and_interactive_prompting`, `subagent_roles_playbooks_and_gate_precedence`, `sparse_project_overrides_and_reset`, or `docs_templates_and_git_discipline`) in `skills/configure-flow/SKILL.md`
- **THEN** `python3 tests/token_benchmark.py --check` exits non-zero and names the missing `configure-flow` anchor even if Surface 1 token count decreases

#### Scenario: Refreshed 5-skill baseline and full multi-harness validation pass cleanly
- **WHEN** Wave 1 Phase 2 updates `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and syncs manifests via `python3 scripts/sync_plugin.py --root .`
- **THEN** `python3 tests/token_benchmark.py --check`, all `unittest` suites (`skills/apply-flow/scripts`, `skills/plan-roadmap/scripts`, `tests/`), `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` all exit 0 with zero warnings
