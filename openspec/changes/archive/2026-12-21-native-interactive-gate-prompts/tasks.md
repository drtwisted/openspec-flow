# Tasks

## 1. Skill Prompt Updates (`plan-waves` and `apply-wave`)

- [x] 1.1 Update `skills/plan-waves/SKILL.md` with the concise **Interactive Gate Prompting** policy (harness-agnostic native question tool preference for `ask_question`/`AskUserQuestion`/`question`/`request_user_input`, plain-text fallback, same-turn render-before-ask, terminal-only actions with `(Recommended)` prefix on option 1, unnumbered options with no manual `"Other"` or `"select all that apply"`, built-in `Other` hint, `decisions.py` attended recording, and Non-Echo), update the Tier 1/2 Explore-First Gate (fast-path 3-option picker, dependency-aware batching of 2–4 independent open questions, multi-select for scope checklists, direct auto-authoring after clean resolution), and update the Tier 1/2 Commit Plan gate with conditional `(Recommended) Approve, commit, and start <next-change>` chaining first when a concrete next unblocked wave/phase exists (omitted on final commit); verify existing `plan-waves` anchors and zero `gates_without_no_reprint_rule` via `python3 tests/token_benchmark.py --json`.
- [x] 1.2 Update `skills/apply-wave/SKILL.md` with the synchronized **Interactive Gate Prompting** policy and apply concrete terminal picker contracts (plus plain-text fallback) to Step 0 interactive explore (dependency-aware batching + direct auto-authoring), Pre-Step 1 Execution Plan stop, Step 2 escalation/descope, Step 4 non-simple Commit Plan gate (with conditional `(Recommended) Approve, commit, and start <next-change>` first when a concrete next unblocked phase/wave exists, omitted on final commit), and broken CLI hard stops; verify existing `apply-wave` anchors and zero `gates_without_no_reprint_rule` via `python3 tests/token_benchmark.py --json`.

## 2. Benchmark Anchors, Unit Tests, and Baseline Assessment

- [x] 2.1 Add Effectiveness-First structural anchors in `tests/token_benchmark.py` for both `apply-wave` and `plan-waves` verifying native interactive question tool preference (`ask_question` / `AskUserQuestion` / `question` / `request_user_input`), plain-text fallback, and conditional Commit Plan chaining / terminal-action framing, plus corresponding positive and negative strip-test cases in `tests/test_token_benchmark.py`; verify with `python3 -m unittest discover -s tests -v`.
- [x] 2.2 Measure actual 4-surface token delta with `python3 tests/token_benchmark.py --check`; if Surface 1 or Surface 4 growth legitimately exceeds the threshold after keeping skill prose compact, refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and verify `python3 tests/token_benchmark.py --check` exits 0.

## 3. Multi-Harness Sync and End-to-End Validation

- [x] 3.1 Synchronize and strictly validate multi-harness plugin artifacts and OpenSpec change state by running `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, `python3 -m unittest discover -s tests -v`, `python3 tests/token_benchmark.py --check`, and `openspec validate native-interactive-gate-prompts --strict`, confirming all commands exit 0.

## Workflow follow-up

- Sync the `wave-execution-autonomy` delta spec to `openspec/specs/wave-execution-autonomy/spec.md` and archive `native-interactive-gate-prompts` once implementation and verification pass.
- Re-run `openspec validate --specs --strict --report findings` and `openspec validate --archived` after archiving.
