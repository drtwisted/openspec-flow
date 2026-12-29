# Tasks

## 1. Add `configure-flow` Effectiveness-First Anchors and Unit Tests

- [x] 1.1 Add `_CONFIGURE_FLOW_ANCHORS` (5 anchor groups: `flow_config_cli_and_hard_stop`, `dry_run_preview_and_interactive_prompting`, `subagent_roles_playbooks_and_gate_precedence`, `sparse_project_overrides_and_reset`, `docs_templates_and_git_discipline`) to `tests/token_benchmark.py` and register `"configure-flow"` in `evaluate_effectiveness_invariants()` (raising total checks across all 5 skills from `33` to `38`)
- [x] 1.2 Update `tests/test_token_benchmark.py` to assert `38` total checks and `skills/configure-flow/SKILL.md` in Surface 1, add strip-mutation regression entries covering every pattern across all 5 `configure-flow` anchor groups in `test_stripping_mandatory_anchors_fails_check_even_when_smaller`, and add `test_configure_flow_anchors_pass`

## 2. Refresh 5-Skill Token Baseline and Sync Multi-Harness Manifests

- [x] 2.1 Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and verify `python3 tests/token_benchmark.py --check` exits 0 with zero warnings
- [x] 2.2 Run multi-harness plugin sync, strict validation, and Codex packaging check (`python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`)

## 3. Run Full Verification Suites

- [x] 3.1 Verify `python3 tests/token_benchmark.py --check`, `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s skills/plan-roadmap/scripts -p 'test_*.py' -v`, and `python3 -m unittest discover -s tests -p 'test_*.py' -v` all exit 0 with zero warnings
