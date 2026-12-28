# Design

## Context

Wave 1 (`epic-5-subagent-instructions-wave-1-flow-config-and-template`, archived) extended `skills/apply-flow/scripts/flow_config.py` with optional layered `subagents.<role>.{instructions, files}` for canonical roles (`all`, `implementer`, `doc_writer`, `verifier`), additive resolution (`global all -> project all -> global <role> -> project <role>`), strict layer-aware path safety and existence validation, `resolve [--override-capture ...] [--role <role>] --json`, and end-user-only starter template guidance in `render_manual_template()`.

`skills/apply-flow/SKILL.md` currently introduces `$FLOW_CONFIG_CLI` inside Step 2 (calling `resolve` only for `docs:`), dispatches Step 1 `implementer`, Step 2 `doc_writer`, and Step 3 `verifier` without injecting role instructions, and does not yet enforce the end-user-experience-only User's Manual boundary in Step 2 writing or Step 3 `Manual:` auditing. See `proposal.md` for full motivation.

## Goals / Non-Goals

**Goals:**
- Resolve `flow_config.py` once up front before Step 1 so broken YAML or missing instruction files fail fast and Steps 1–3 reuse one resolved payload (`docs:` + `subagents.{implementer,doc_writer,verifier}`).
- Inject additive role instructions cleanly into Step 1 `implementer`, Step 2 `doc_writer`, Step 3 `verifier`, and Step 3 fix-retry `implementer` while preserving path-referenced context boundaries and mandatory workflow gate precedence.
- Enforce an unambiguous end-user-surface vs. internal-implementation-details boundary across Step 2 `doc_writer` and Step 3 independent `verifier`, with explicit override recognition from `template_path` or resolved `doc_writer` instructions.
- Protect project files referenced in `subagents.*.files` under Step 5's non-simple Commit Plan denylist alongside `openspec/flow-config.yaml` and `template_path`.
- Guard all new invariants with a dedicated `subagent_role_instructions_and_manual_guardrails` anchor group in `tests/token_benchmark.py` (33 total checks), strip-mutation tests in `tests/test_token_benchmark.py`, a refreshed `docs/benchmarks/token-baseline.json`, updated `README.md`, and synced multi-harness plugin manifests.

**Non-Goals:**
- Modifying `flow_config.py` schema or CLI behavior (already settled and tested in Wave 1).
- Adding a standalone `configure-flow` interactive skill (deferred in Epic 5).
- Splitting `skills/apply-flow/SKILL.md` into `references/*.md` files (single-file compaction contract remains in force).

## Decisions

### Decision 1: Resolve `flow_config.py` once up front before Step 1 with path-referenced files and gate precedence (D-001)
- **Choice:** Define `FLOW_CONFIG_CLI="python3 <skill-dir>/scripts/flow_config.py"` and its HARD STOP contract before Step 1, and run `$FLOW_CONFIG_CLI resolve [--override-capture <implicit|ask|off>] --json` once before Step 1 dispatch (reusing the returned `docs:` and `subagents.{implementer,doc_writer,verifier}` across Steps 1–3; Step 2 only re-validates if first-run adoption writes `openspec/flow-config.yaml`). When dispatching any subagent (`implementer`, `doc_writer`, `verifier`, or Step 3 fix-retry `implementer`):
  - Omit the role-instruction block completely when both `instructions` and `files` are empty (zero boilerplate / zero extra prompts).
  - Pass inline `instructions` concisely in the dispatch prompt and pass `files` strictly as concrete `resolved_path` references (never pasting file contents into prompts).
  - Include explicit **gate precedence**: custom role instructions augment task guidance and **MUST NOT** weaken mandatory `apply-flow` verification, decision-tracking, or commit gates.
- **Rationale:** Fails fast on broken YAML or missing files in a single subprocess call rather than discovering a broken `verifier` file after Step 1 has already edited code, avoids 2–3 extra CLI round-trips per phase, and preserves single-file skill compaction and Surface 3 path-referenced handoff hygiene.
- **Alternatives considered:**
  - *Resolve per step via `resolve --role <role> --json`*: Rejected because it multiplies CLI round-trips per phase and delays missing-file failures until later steps.

### Decision 2: Clear surface-vs-internals User's Manual boundary with Step 3 verifier override awareness (D-002)
- **Choice:** Define an explicit, concise boundary in Step 2 and Step 3 of `skills/apply-flow/SKILL.md`:
  - **End-user surface (allowed):** User-facing CLI commands/flags, user-edited config keys/files, public APIs, workflows, copy-pasteable examples, and user-facing troubleshooting/recovery.
  - **Internal implementation details (prohibited by default):** Internal source/module file paths, private function/class/helper names, internal data structures, and internal code architecture.
  - **Override recognition:** Permitted **only** when explicitly allowed/requested by the project's `template_path` OR resolved `doc_writer` instructions (`subagents.doc_writer` / `subagents.all` targeting docs). Step 3 verifier receives `template_path` plus resolved `doc_writer` override context (`override: none | template_path | doc_writer` or concrete `doc_writer` instruction summary/paths) alongside `manual_dir`, and emits a structured `[GAP-k]` failure (`VERDICT: FAIL`) under `Manual:` whenever unpermitted internal implementation details appear.
- **Rationale:** Prevents both false positives (flagging documented CLI flags or `openspec/flow-config.yaml` config keys) and false negatives (missing leaked helper functions/module paths), while making `doc_writer` overrides actually verifiable in Step 3.
- **Alternatives considered:**
  - *Check `template_path` only in Step 3*: Rejected because a project overriding the default via `subagents.doc_writer` instructions would suffer false-positive verifier failures.

### Decision 3: Add configured project `subagents.*.files` to Step 5 Commit Plan denylist (D-003)
- **Choice:** Exclude any repo-relative project files referenced in `openspec/flow-config.yaml` (`subagents.*.files`) from Step 5's simple auto-commit footprint and add them to Step 5's non-simple Commit Plan denylist alongside `openspec/flow-config.yaml` and `template_path`.
- **Rationale:** Project-referenced instruction playbooks directly alter subagent behavior—equivalent in impact to `AGENTS.md`, `openspec/flow-config.yaml`, and `template_path`—and therefore require explicit human Commit Plan approval whenever created or edited.
- **Alternatives considered:**
  - *Keep denylist limited to `openspec/flow-config.yaml` and `template_path`*: Rejected because edits to an already-referenced `openspec/instructions/verifier.md` could otherwise slip into unattended auto-commits.

### Decision 4: Dedicated Effectiveness-First anchor group (33 checks) and two-phase Wave 2 decomposition (D-004)
- **Choice:**
  - Add a dedicated `subagent_role_instructions_and_manual_guardrails` anchor group to `_APPLY_FLOW_ANCHORS` in `tests/token_benchmark.py` (raising total invariant checks from 32 to 33), covering:
    1. Up-front `flow_config.py resolve` role-instruction dispatch across `implementer`, `doc_writer`, and `verifier` (plus fix-retry `implementer`).
    2. Path-referenced `resolved_path` file passing (never pasting contents) and explicit gate-precedence rule.
    3. Step 2 end-user-experience-only default prohibiting internal implementation details unless overridden by `template_path` or `doc_writer` instructions.
    4. Step 3 verifier `Manual:` leakage `[GAP-k]` / `VERDICT: FAIL` audit with `template_path` and `doc_writer` override recognition.
    5. Step 5 Commit Plan denylist covering configured project `subagents.*.files`.
  - Add corresponding strip-mutation cases and dedicated assertion test in `tests/test_token_benchmark.py` (updating `total_checks` from `32` to `33`), refresh `docs/benchmarks/token-baseline.json`, and run multi-harness sync/validation/packaging checks.
  - **Atomic Phase Decomposition** (carrying `<wave-prefix>` = `epic-5-subagent-instructions-wave-2` verbatim):
    1. **`epic-5-subagent-instructions-wave-2-phase-1-apply-flow-integration`**: Integrate up-front `flow_config.py` role-instruction dispatch, gate precedence, Step 2 end-user-only User's Manual guardrails, Step 3 verifier `Manual:` leakage `[GAP-k]` audit & override awareness, and Step 5 `subagents.*.files` denylist in `skills/apply-flow/SKILL.md`; update `README.md` to document layered `subagents:` role instructions and end-user-only manual guardrails; sync `wave-execution-autonomy` spec delta.
    2. **`epic-5-subagent-instructions-wave-2-phase-2-benchmarks-and-plugin-sync`**: Add `subagent_role_instructions_and_manual_guardrails` anchors in `tests/token_benchmark.py`, add strip-mutation and anchor tests in `tests/test_token_benchmark.py`, refresh `docs/benchmarks/token-baseline.json`, sync `token-footprint-benchmarking` spec delta, and run `scripts/sync_plugin.py --root .`, `scripts/validate_plugin.py --root . --strict`, `scripts/package_codex.py --root . --check`, and all `unittest` suites.
- **Rationale:** Isolates Wave 2 invariants under a clear anchor name and separates prompt/doc authoring (Phase 1) from benchmark calibration, regression tests, and multi-harness manifest sync (Phase 2).
- **Alternatives considered:**
  - *Append regexes into `flow_config_and_user_manual` (32 checks)*: Rejected because a dedicated group makes Wave 2 invariant regressions immediately obvious in `--check` output and keeps `flow_config_and_user_manual` focused on Wave 3 (`epic-4`) Step 2 docs plumbing.

## Risks / Trade-offs

- **Surface 1 token increase in `skills/apply-flow/SKILL.md`:** Adding role-instruction dispatch, end-user-only manual rules, Step 3 leakage auditing, and Step 5 denylist updates will grow `apply-flow/SKILL.md` slightly, potentially triggering the `+2%`/`+5%` check gate until Phase 2 refreshes `docs/benchmarks/token-baseline.json`. *Mitigation:* Consolidate `$FLOW_CONFIG_CLI` definition once before Step 1 (eliminating duplicate prose), keep new directives tight and non-repetitive, and refresh `docs/benchmarks/token-baseline.json` deliberately in Phase 2 after verifying all 33 anchors pass.
- **Cross-anchor compatibility in `tests/token_benchmark.py`:** Moving the `$FLOW_CONFIG_CLI` introduction from Step 2 to before Step 1 must preserve every existing regex in `flow_config_and_user_manual` (including `flow_config.py hard stop`, `Step 2: User's Manual Sync`, `Manual: PASS`, `openspec/flow-config.yaml`, `template_path`) and `surface_4_gates` / `surface_3_subagents` section-splitting checks. *Mitigation:* Phase 1 verifies `python3 -m unittest discover -s tests -v` (or checks anchor preservation) before finishing, and Phase 2 updates baseline & adds the new anchor group cleanly.

## Open Questions

None. All Wave 2 open questions are settled above and recorded in `decisions/D-001` through `D-004`.
