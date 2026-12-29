# Design

## Context

Phase 2 completes Wave 1 (`epic-6-configure-flow-wave-1-configure-flow-skill`) after Phase 1 introduced the 5th skill (`skills/configure-flow/SKILL.md`, `skills/configure-flow/agents/openai.yaml`) and updated `skills/apply-flow/SKILL.md`, `README.md`, `agent-plugin.json`, and `docs/manual/{flow-config.md,INDEX.md}`.

Grounded in parent wave `design.md` (Decision 3 / D-003) and `specs/token-footprint-benchmarking/spec.md`, Phase 2 locks `configure-flow`'s core safety and UX invariants into `tests/token_benchmark.py` and `tests/test_token_benchmark.py`, refreshes `docs/benchmarks/token-baseline.json` for the 5-skill layout, and synchronizes/validates all multi-harness plugin manifests and Codex packaging.

## Goals / Non-Goals

**Goals:**
- Add `_CONFIGURE_FLOW_ANCHORS` with 5 Effectiveness-First anchor groups in `tests/token_benchmark.py` and register `"configure-flow"` in `evaluate_effectiveness_invariants()` (raising total checks across all 5 skills from `33` to `38`).
- Update `tests/test_token_benchmark.py` assertions (`33` -> `38`, Surface 1 includes `skills/configure-flow/SKILL.md`), add strip-mutation regression coverage for every pattern in all 5 `configure-flow` anchor groups, and add `test_configure_flow_anchors_pass`.
- Recalibrate `docs/benchmarks/token-baseline.json` for the 5-skill layout and verify `python3 tests/token_benchmark.py --check` exits 0 with zero warnings.
- Run `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, and all three `unittest` suites cleanly.

**Non-Goals:**
- Changing runtime behavior in `skills/apply-flow/scripts/flow_config.py` or `skills/configure-flow/SKILL.md`.
- Editing User's Manual documentation (strictly `internal-only` benchmark, test, and manifest synchronization phase).

## Decisions

### 1. Five `_CONFIGURE_FLOW_ANCHORS` Groups in `tests/token_benchmark.py` (Grounded in Wave 1 D-003)
Register `"configure-flow": _CONFIGURE_FLOW_ANCHORS` in `evaluate_effectiveness_invariants()` alongside `apply-flow`, `plan-waves`, `configure-models`, and `plan-roadmap`, with these 5 anchor groups mirroring `_CONFIGURE_MODELS_ANCHORS`:
1. `flow_config_cli_and_hard_stop`: `flow_config.py`/`$FLOW_CONFIG_CLI`, CLI subcommands (`show --layers`, `resolve`, `init`, `set`, `unset`, `reset`, `validate`, `detect-docs`), `HARD STOP`, invalid/malformed YAML `file:line` diagnostic, and never hand-editing YAML to bypass CLI.
2. `dry_run_preview_and_interactive_prompting`: mandatory `--dry-run` preview, native interactive question tools (`ask_question`..`request_user_input`), `plain-text fallback`, and post-confirmation non-echo (`_NO_REPRINT_RE`).
3. `subagent_roles_playbooks_and_gate_precedence`: canonical roles (`all`, `implementer`, `doc_writer`, `verifier`), Markdown playbook creation/editing + default path (`openspec/instructions/`), layer-aware path-safety rules, explicit gate precedence (MUST NOT weaken mandatory gates), and end-user-only manual override guidance (`subagents.doc_writer` / `template_path`).
4. `sparse_project_overrides_and_reset`: `~/.config/openspec-flow/flow-config.yaml`, `openspec/flow-config.yaml`, `unset --project`, `reset --project`.
5. `docs_templates_and_git_discipline`: `docs.*` / `detect-docs`, `uncommitted by default`, and `Never run git add or git commit`.

### 2. Strip-Mutation Regression Coverage & 5-Skill Calibration
- In `tests/test_token_benchmark.py`, update total anchor check assertions from `33` to `38`, assert `"skills/configure-flow/SKILL.md"` appears in Surface 1 `paths`, add strip-mutation entries in `test_stripping_mandatory_anchors_fails_check_even_when_smaller` covering every pattern across the 5 `configure-flow` anchor groups, and add `test_configure_flow_anchors_pass`.
- Regenerate `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` so `--check` passes with 0 warnings and 0 failures.
- Run `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` so `.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`, and Codex packaging match `agent-plugin.json` and the 5-skill layout.

## Risks / Trade-offs

- **Regex fragility in strip-mutation tests:** Each strip-mutation regex must match at least once (`count > 0`) and remove all occurrences that would otherwise satisfy the corresponding anchor pattern. Verified directly by running `python3 -m unittest discover -s tests -p 'test_*.py' -v`.
