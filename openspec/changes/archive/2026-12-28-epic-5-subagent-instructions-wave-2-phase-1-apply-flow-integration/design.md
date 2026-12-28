# Design

## Context

This Phase implements the prompt and documentation updates settled by parent Wave 2 (`openspec/changes/epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails/design.md`, Decisions D-001 through D-003). `skills/apply-flow/scripts/flow_config.py` already supports `subagents.<role>.{instructions,files}` and `resolve [--override-capture ...] [--role <role>] --json` (landed in Wave 1). See `proposal.md` for motivation.

## Goals / Non-Goals

**Goals:**
- Update `skills/apply-flow/SKILL.md` cleanly as a single-file skill while preserving all 32 existing Effectiveness-First structural anchors and Surface 3/4 section structure.
- Wire up-front `flow_config.py resolve --json` role-instruction resolution and dispatch across Step 1 `implementer`, Step 2 `doc_writer`, Step 3 `verifier`, and Step 3 fix-retry `implementer`, with path-referenced `resolved_path` files and explicit gate precedence.
- Enforce the end-user-surface vs. internal-implementation-details boundary across Step 2 writing and Step 3 `Manual:` verification, recognizing explicit overrides in `template_path` or resolved `doc_writer` instructions.
- Protect project files referenced in `subagents.*.files` in Step 5's non-simple Commit Plan denylist.
- Document layered `subagents:` role instructions and end-user-only manual guardrails concisely in `README.md`.

**Non-Goals:**
- Adding new `tests/token_benchmark.py` anchors, refreshing `docs/benchmarks/token-baseline.json`, or syncing multi-harness plugin manifests (owned by Phase 2).
- Modifying `skills/apply-flow/scripts/flow_config.py` or `skills/apply-flow/scripts/model_policy.py`.

## Decisions

### Decision 1: Consolidate `FLOW_CONFIG_CLI` and up-front `resolve --json` before Step 1
- **Choice:** Introduce `FLOW_CONFIG_CLI="python3 <skill-dir>/scripts/flow_config.py"` (layered `~/.config/openspec-flow/flow-config.yaml` `<` sparse `openspec/flow-config.yaml`, with the existing HARD STOP trigger on unrunnable CLI / invalid YAML / missing referenced files) in a concise rule right before Step 1 dispatch (or inside Step 1 Pre-Step 1 setup), running `$FLOW_CONFIG_CLI resolve [--override-capture <implicit|ask|off>] --json` once before Step 1 so Steps 1, 2, and 3 share the resolved `docs:` and `subagents.{implementer,doc_writer,verifier}` payload.
- **Rationale:** Matches Wave 2 D-001, eliminates duplicate `flow_config.py` definitions, and preserves all existing `flow_config_and_user_manual` regexes in `tests/token_benchmark.py`.
- **Alternatives considered:** Keeping `FLOW_CONFIG_CLI` defined only inside Step 2 and calling `resolve --role` per step (rejected in Wave 2 D-001).

### Decision 2: Concise, anchor-safe wording across Steps 1, 2, 3, and 5
- **Choice:**
  - **Overview diagram:** Mention `flow_config.py` role instructions and end-user-only `Manual:` guardrails concisely without bloating line count.
  - **Step 1 & Step 3 retries:** Pass resolved `subagents.implementer` (`all` + `implementer`) inline `instructions` concisely and `files` strictly by concrete `resolved_path` (never pasting contents; omit when empty), explicitly stating custom role instructions augment task guidance and MUST NOT weaken mandatory verification, decision-tracking, or commit gates.
  - **Step 2:** Reuse the up-front resolved `docs:` payload (only updating after first-run template adoption), pass resolved `subagents.doc_writer` (`instructions` inline, `files` by `resolved_path`, gate precedence), and require end-user experience only: permit CLI commands/flags, user-edited config keys/files, public APIs, workflows, examples, and user-facing troubleshooting, while prohibiting internal source/module file paths, private function/class/helper names, internal data structures, and code architecture unless explicitly overridden by `template_path` or resolved `doc_writer` instructions.
  - **Step 3:** Pass resolved `subagents.verifier` (`instructions` inline, `files` by `resolved_path`, gate precedence) plus `template_path` and resolved `doc_writer` override context alongside `manual_dir`; audit `Manual:` for implementation-detail leakage and emit `[GAP-k]` (`VERDICT: FAIL`) whenever unpermitted internals leak.
  - **Step 5, Rationalizations, Red Flags:** Add configured project `subagents.*.files` paths alongside `openspec/flow-config.yaml` and `template_path` in the auto-commit exclusions, denylist, Rationalizations, and Red Flags.
- **Rationale:** Satisfies every Wave 2 requirement cleanly while keeping Surface 1 token growth minimal for Phase 2 baseline recalibration.

## Risks / Trade-offs

- **Existing benchmark test regressions during Phase 1:** `tests/test_token_benchmark.py` verifies all 32 existing anchors, Surface 3 section headings (`Step 1:`, `Step 2:`, `Step 3:`), and 5/5 Surface 4 gate non-echo rules. *Mitigation:* Keep existing `## Step 1:`, `## Step 2: User's Manual Sync (\`flow_config.py\`)`, `## Step 3:`, and `## Step 5:` headings and existing anchor phrases intact, and run `python3 -m unittest discover -s tests -p 'test_*.py' -v` to confirm 0 failures before Step 3 verification.
