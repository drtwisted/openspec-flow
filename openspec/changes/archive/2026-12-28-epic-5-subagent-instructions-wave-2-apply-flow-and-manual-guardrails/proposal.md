# Proposal

## Why

Once Wave 1 settles the `flow-config.yaml` role-instruction schema, `flow_config.py` CLI contract, and end-user-only starter template, `skills/apply-flow/SKILL.md` must wire those capabilities into live subagent dispatch (Steps 1–3) and enforce the end-user-experience-only User's Manual default during both Step 2 writing and Step 3 independent verification. Updating documentation, `tests/token_benchmark.py` Effectiveness-First anchors, baseline metrics, and synced multi-harness manifests ensures the behavior stays enforceable and portable across Claude Code, OpenCode, Codex, and Antigravity.

## What Changes

- Wire `flow_config.py` role-instruction resolution into `skills/apply-flow/SKILL.md` across every spawned subagent role: Step 1 `implementer`, Step 2 `doc_writer`, Step 3 `verifier`, and Step 3 fix-retry `implementer` (each receiving additive `all` + role-specific inline instructions and/or concrete file paths without violating path-referenced context boundaries or weakening mandatory workflow gates).
- Strengthen `apply-flow` Step 2 (`User's Manual Sync`) to explicitly require documenting the end-user experience only and prohibiting internal implementation details (internal modules, private functions/classes, code architecture, internal file paths) by default unless explicitly overridden by project `template_path` or `doc_writer` instructions.
- Extend `apply-flow` Step 3 (`Independent Task-Completion Verification`) `Manual:` audit so leaked internal implementation details trigger a structured `[GAP-k]` failure (`VERDICT: FAIL`) unless explicitly permitted by project `template_path` or `doc_writer` instructions.
- Review and align Step 5 Commit Plan denylist rules if project-referenced instruction files require explicit approval alongside `openspec/flow-config.yaml` and `template_path`.
- Update `README.md`, `tests/token_benchmark.py` Effectiveness-First anchors, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and run multi-harness plugin sync, strict validation, and Codex packaging checks (`scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, `scripts/package_codex.py --check`).
- **Handoff Output:** Decompose into atomic proposal-only Tier 3 phases named `epic-5-subagent-instructions-wave-2-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

<!-- None; updates existing wave-execution-autonomy and token-footprint-benchmarking capabilities and fulfills epic-5 subagent-role-instructions contracts. -->

### Modified Capabilities

- `wave-execution-autonomy`: Add `apply-flow` Steps 1–3 role-instruction injection (`all` + role-specific via `flow_config.py`), Step 2 end-user-only User's Manual default, Step 3 verifier `Manual:` implementation-detail leakage audit, and Step 5 git-discipline alignment.
- `token-footprint-benchmarking`: Add Effectiveness-First anchors verifying role-instruction dispatch and end-user-only User's Manual guardrails in `apply-flow`, and refresh the calibrated token baseline.

## Impact

- **Parent Epic:** `openspec/changes/epic-5-subagent-instructions/`
- **Depends on:** `epic-5-subagent-instructions-wave-1-flow-config-and-template`
- **Consumed by:** All `apply-flow` users across Antigravity, Claude Code, OpenCode, and Codex
- **Target files (downstream phases):** `skills/apply-flow/SKILL.md`, `README.md`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, `openspec/specs/{wave-execution-autonomy,token-footprint-benchmarking}/spec.md`, and synced plugin manifests (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`).

### Open Questions to Investigate

1. **Role-instruction dispatch ergonomics in `apply-flow`:** Should `apply-flow` resolve role instructions once up front (e.g., via `flow_config.py resolve --json`) or per step (`--role <role>`), and how should inline entries vs. file references be formatted in subagent prompts while preserving single-file skill compaction and gate precedence?
2. **Step 3 verifier `Manual:` leakage criteria & override recognition:** What concise, unambiguous boundary distinguishes disallowed internal implementation details (internal modules, function/class names, private helpers, architecture internals) from legitimate end-user surface (CLI flags, public config keys, documented APIs/workflows), and how does the verifier recognize an explicit `doc_writer` / `template_path` override?
3. **Step 5 Commit Plan denylist for instruction files:** Should project files referenced by `flow-config.yaml` role instructions be added to Step 5's non-simple Commit Plan denylist alongside `openspec/flow-config.yaml` and `template_path`?
4. **Benchmark anchors & token budget:** Which exact `tests/token_benchmark.py` Effectiveness-First regex anchors and `test_token_benchmark.py` mutation tests should guard these new invariants, and what is the refreshed Surface 1 baseline?
