# Proposal

## Why

Wave 1 settled the `flow-config.yaml` `subagents.<role>.{instructions,files}` schema, `flow_config.py resolve --json` contract, and end-user-only starter template guidance. `skills/apply-flow/SKILL.md` now needs to resolve `flow_config.py` once up front before Step 1, inject additive role instructions into every spawned subagent (`implementer`, `doc_writer`, `verifier`, and Step 3 fix-retry `implementer`) without weakening mandatory gates, enforce the end-user-experience-only User's Manual boundary across Step 2 writing and Step 3 `Manual:` verification, protect project-referenced `subagents.*.files` in Step 5's Commit Plan denylist, and document these capabilities in `README.md`.

## What Changes

- Update `skills/apply-flow/SKILL.md`:
  - Introduce `FLOW_CONFIG_CLI="python3 <skill-dir>/scripts/flow_config.py"` and its HARD STOP contract before Step 1, resolving `$FLOW_CONFIG_CLI resolve [--override-capture <implicit|ask|off>] --json` once up front to obtain both `docs:` and `subagents.{implementer,doc_writer,verifier}` (failing fast on invalid YAML or missing files; Step 2 reuses the resolved payload unless first-run adoption writes `openspec/flow-config.yaml`).
  - Inject resolved additive role instructions into every spawned subagent role—Step 1 `implementer`, Step 2 `doc_writer`, Step 3 `verifier`, and Step 3 fix-retry `implementer`—passing inline `instructions` concisely and `files` strictly by concrete `resolved_path` (never pasting file contents), omitting the block when empty, and enforcing explicit gate precedence so custom role instructions augment task guidance without weakening mandatory workflow, verification, decision-tracking, or commit gates.
  - Strengthen Step 2 (`User's Manual Sync`) with an explicit end-user-surface vs. internal-implementation-details boundary: permit CLI commands/flags, user-edited config keys/files, public APIs, workflows, examples, and user-facing troubleshooting, and prohibit internal source/module file paths, private function/class/helper names, internal data structures, and code architecture by default unless explicitly overridden by project `template_path` or resolved `doc_writer` instructions.
  - Strengthen Step 3 (`Independent Task-Completion Verification`) `Manual:` audit by passing `template_path` and resolved `doc_writer` override context alongside `manual_dir`, requiring the verifier to emit a structured `[GAP-k]` failure (`VERDICT: FAIL`) whenever unpermitted internal implementation details leak into updated manual pages.
  - Add configured project `subagents.*.files` paths to Step 5's non-simple Commit Plan denylist (and exclude them from the simple auto-commit footprint) alongside `openspec/flow-config.yaml` and `template_path`.
  - Keep single-file compaction tight and preserve all existing Effectiveness-First structural anchors (`flow_config_and_user_manual`, `surface_3_subagents`, `surface_4_gates`).
- Update `README.md` (`apply-flow` summary) to document layered `subagents:` per-role instructions (`all`, `implementer`, `doc_writer`, `verifier`) and default end-user-only User's Manual guardrails.
- Sync delta spec for `wave-execution-autonomy`.

## Capabilities

### New Capabilities

<!-- None; modifies existing wave-execution-autonomy capability. -->

### Modified Capabilities

- `wave-execution-autonomy`: Up-front `flow_config.py` role-instruction resolution and dispatch across Steps 1–3 with path-referenced files and gate precedence, Step 2 end-user-only manual boundary, Step 3 verifier `Manual:` leakage `[GAP-k]` audit with `template_path`/`doc_writer` override recognition, and Step 5 `subagents.*.files` Commit Plan denylist protection.

## Impact

- **Parent Wave:** `openspec/changes/epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails/`
- **Depends on:** None (first phase of Wave 2; Wave 1 archived)
- **Consumed by:** `epic-5-subagent-instructions-wave-2-phase-2-benchmarks-and-plugin-sync`
- **Target files:** `skills/apply-flow/SKILL.md`, `README.md`, `openspec/specs/wave-execution-autonomy/spec.md`
