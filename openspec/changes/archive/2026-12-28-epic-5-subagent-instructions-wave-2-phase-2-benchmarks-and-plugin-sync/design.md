# Design

## Context

Phase 1 (`epic-5-subagent-instructions-wave-2-phase-1-apply-flow-integration`, archived) integrated Wave 2's up-front `flow_config.py resolve` role-instruction dispatch, path-referenced `resolved_path` handoff with gate precedence, Step 2 end-user-only User's Manual boundary, Step 3 verifier `Manual:` leakage `[GAP-k]` audit with `template_path`/`doc_writer` override recognition, and Step 5 `subagents.*.files` denylist protection into `skills/apply-flow/SKILL.md` and `README.md`.

Currently, `tests/token_benchmark.py` enforces 32 Effectiveness-First anchor groups across the 4 skills (`13` in `apply-flow`, `9` in `plan-waves`, `5` in `configure-models`, `5` in `plan-roadmap`), `docs/benchmarks/token-baseline.json` still holds the pre-Phase-1 Surface 1 footprint, and multi-harness plugin manifests need syncing against the updated `skills/apply-flow/SKILL.md`. See `proposal.md` and parent wave `design.md` (`D-004`) for full motivation.

## Goals / Non-Goals

**Goals:**
- Add the dedicated `subagent_role_instructions_and_manual_guardrails` anchor group to `_APPLY_FLOW_ANCHORS` in `tests/token_benchmark.py`, raising total Effectiveness-First checks from `32` to `33`.
- Lock every Wave 2 Phase 1 invariant against compaction drift with strip-mutation regression tests and a dedicated anchor-pass test in `tests/test_token_benchmark.py`.
- Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` so `--check` passes with exit 0 and zero warnings.
- Sync and strictly validate all multi-harness plugin manifests and Codex packaging, and verify all `unittest` suites pass cleanly.

**Non-Goals:**
- Modifying `skills/apply-flow/SKILL.md`, `skills/apply-flow/scripts/flow_config.py`, or `README.md` (already completed in Wave 1 and Wave 2 Phase 1).
- Altering existing anchor groups (`flow_config_and_user_manual`, etc.) or regression threshold percentages (`warn_pct: 2.0`, `fail_pct: 5.0`).

## Decisions

### Decision 1: Dedicated `subagent_role_instructions_and_manual_guardrails` anchor group (settled in Parent Wave D-004)
- **Choice:** Append a new `subagent_role_instructions_and_manual_guardrails` tuple to `_APPLY_FLOW_ANCHORS` in `tests/token_benchmark.py` with targeted regex patterns verifying:
  1. Up-front `flow_config.py resolve` role-instruction resolution (`subagents.{implementer,doc_writer,verifier}`).
  2. Role-instruction injection across `implementer` (Step 1 and Step 3 fix-retry), `doc_writer`, and `verifier`.
  3. Path-referenced `resolved_path` file passing (never pasting file contents) and explicit `gate precedence` rule preventing weakening of mandatory gates.
  4. Step 2 end-user-only boundary prohibiting internal source/module paths and private symbols by default unless overridden by `template_path` or `subagents.doc_writer` instructions.
  5. Step 3 verifier `Manual:` leakage audit (`override: none | template_path | doc_writer` and leaked internals `[GAP-k]` failure).
  6. Step 5 Commit Plan denylist covering configured project `subagents.*.files` paths.
- **Rationale:** Keeps Wave 2 invariants isolated and immediately identifiable in `--check` failure reports without muddying `flow_config_and_user_manual`.
- **Alternatives considered:** Appending patterns into `flow_config_and_user_manual` (rejected in Parent Wave D-004).

### Decision 2: Strip-mutation coverage for every new pattern plus dedicated pass test
- **Choice:** Update `test_token_benchmark.py` total-check expectations from `32` to `33` (`PASS: All 33 mandatory structural anchors verified.` and `self.assertEqual(inv["total_checks"], 33)`), add strip-mutation entries in `test_stripping_mandatory_anchors_fails_check_even_when_smaller` targeting each pattern in `apply-flow:subagent_role_instructions_and_manual_guardrails`, and add `test_subagent_role_instructions_and_manual_guardrails_anchors_pass` matching the existing test structure.
- **Rationale:** Guarantees that every regex actually matches the live `skills/apply-flow/SKILL.md` text and that stripping any single invariant fails `--check` even when Surface 1 token count shrinks.

### Decision 3: Refresh baseline after anchor tests and sync multi-harness plugin manifests
- **Choice:** Run `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json`, then run `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, `python3 tests/token_benchmark.py --check`, and all three `unittest` discovery suites.
- **Rationale:** Ensures `docs/benchmarks/token-baseline.json` reflects the exact 33-check state and all multi-harness distributions (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`) stay strictly synchronized.

## Risks / Trade-offs

- **Regex fragility in `test_stripping_mandatory_anchors_fails_check_even_when_smaller`** → Ensure each mutation pattern targets a unique substring matched by its corresponding anchor regex and does not accidentally match unrelated lines or leave a second occurrence intact that keeps the anchor passing.
- **Multi-harness manifest diff** → Syncing plugin manifests touches `.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, or `.opencode/`, which correctly triggers Step 5 Commit Plan approval (non-simple footprint).
