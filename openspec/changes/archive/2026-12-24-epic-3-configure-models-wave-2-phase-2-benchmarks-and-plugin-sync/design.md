# Design: Wave 2 Phase 2 — Benchmark Anchors, 3-Skill Baseline & Multi-Harness Sync

## Context

See parent Wave 2 [design.md](file:///Users/shyguy/playground/openspec-flow/openspec/changes/epic-3-configure-models-wave-2-configure-models-skill/design.md) and Phase 2 [proposal.md](file:///Users/shyguy/playground/openspec-flow/openspec/changes/epic-3-configure-models-wave-2-phase-2-benchmarks-and-plugin-sync/proposal.md).

Phase 1 added `skills/configure-models/SKILL.md` (93 lines), `skills/configure-models/agents/openai.yaml`, the 1-line `apply-wave` onboarding cross-link, and `README.md` / `agent-plugin.json` updates. Phase 2 completes Wave 2 (and Epic 3) by:
1. Adding 5 Effectiveness-First structural anchors (`_CONFIGURE_MODELS_ANCHORS`) to `tests/token_benchmark.py` and matching strip tests to `tests/test_token_benchmark.py`.
2. Syncing all four multi-harness manifests via `python3 scripts/sync_plugin.py --root .`.
3. Refreshing `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json`.
4. Passing every validation, packaging, benchmark, and `unittest` check with zero warnings.

## Goals / Non-Goals

**Goals:**
- Protect `skills/configure-models/SKILL.md` against regressions with 5 focused Effectiveness-First anchors in `tests/token_benchmark.py` (raising total invariant checks from 21 to 26 while keeping existing `apply-wave` 12/12 and `plan-waves` 9/9 anchors untouched).
- Add strip tests in `tests/test_token_benchmark.py` proving that stripping each of the 5 `configure-models` anchors causes `--check` to exit non-zero and name the missing anchor, and update any hardcoded total-check or skill-count assertions in `tests/test_token_benchmark.py` cleanly.
- Sync all target manifests (`.claude-plugin/plugin.json`, `.antigravity-plugin/plugin.json`, `plugin.json`, `.codex-plugin/plugin.json`, `package.json`, `.opencode/plugins/_generated.js`) via `python3 scripts/sync_plugin.py --root .`.
- Refresh `docs/benchmarks/token-baseline.json` deterministically for the 3-skill plugin layout and verify `python3 tests/token_benchmark.py --check` exits 0 with 0.00% delta and 26/26 invariants passing.

**Non-Goals:**
- Changing `skills/configure-models/SKILL.md`, `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, or `skills/apply-wave/scripts/model_policy.py` (all already verified in earlier phases).
- Modifying `docs/benchmarks/token-audit.md` historical Epic 1 sections.

## Implementation Details

### 1. `_CONFIGURE_MODELS_ANCHORS` in `tests/token_benchmark.py`
Add `_CONFIGURE_MODELS_ANCHORS` and register `"configure-models": _CONFIGURE_MODELS_ANCHORS` inside `evaluate_effectiveness_invariants`:
1. `policy_cli_and_hard_stop`:
   - `model_policy.py` / `$POLICY_CLI` reference
   - CLI subcommand coverage (`presets`, `init`, `set`, `unset`, `reset`, `show`, `diff`, `validate`)
   - `HARD STOP` runtime/invalid-YAML stop trigger
2. `dry_run_preview_and_interactive_prompting`:
   - mandatory `--dry-run` preview rule
   - native interactive question tools (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`)
   - plain-text fallback (`plain-text fallback`)
   - post-confirmation non-echo (`_NO_REPRINT_RE`)
3. `verifier_floor_and_ceiling_guardrails`:
   - `verifier` flagship floor prohibition on `flash`/`flash_lite` and `Helium`/`Hydrogen`
   - `ceiling` cost gate (`requires_confirmation: true`)
4. `sparse_project_overrides_and_reset`:
   - user-global policy path (`~/.config/openspec-flow/model-policy.yaml`)
   - sparse project override path (`openspec/model-policy.yaml`)
   - clean removal via `unset` / `reset`
5. `multi_harness_fallback_and_git_discipline`:
   - abstract fallback tiers (`flash_lite`, `flash`, `pro`, `inherit`)
   - project-policy no-auto-commit discipline (`uncommitted by default` or prohibition on running `git add`/`git commit` on `openspec/model-policy.yaml` without explicit user approval)

### 2. Strip Tests in `tests/test_token_benchmark.py`
- Verify `configure-models` appears in `evaluate_effectiveness_invariants(...)["skills"]` and passes all 5 checks (26/26 total).
- Add parametrized or explicit strip tests covering each of the 5 `configure-models` anchors (`policy_cli_and_hard_stop`, `dry_run_preview_and_interactive_prompting`, `verifier_floor_and_ceiling_guardrails`, `sparse_project_overrides_and_reset`, `multi_harness_fallback_and_git_discipline`) confirming `token_benchmark.py --check` exits non-zero and names `configure-models:<anchor>` even when token count drops.

### 3. Manifest Sync & Baseline Refresh
- Run `python3 scripts/sync_plugin.py --root .`
- Run `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json`
- Run full verification suite:
  - `python3 tests/token_benchmark.py --check`
  - `python3 scripts/validate_plugin.py --root . --strict`
  - `python3 scripts/package_codex.py --root . --check`
  - `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`
  - `python3 -m unittest discover -s tests -p 'test_*.py' -v`
