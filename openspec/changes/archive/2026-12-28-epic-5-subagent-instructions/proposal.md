# Proposal

## Why

Teams using `apply-flow` often need to pass persistent, role-specific guardrails or conventions to spawned subagents (such as `implementer`, `doc_writer`, `verifier`, or a shared `all` role) without repeating ad-hoc directives in every session or mixing prompt text into `model-policy.yaml`. At the same time, Step 2 User's Manual synchronization currently lacks an explicit default guardrail preventing internal implementation details (code architecture, private helpers, internal file paths, refactoring internals) from leaking into end-user manuals. Extending the existing layered `flow-config.yaml` with per-role additional instructions and enforcing an end-user-experience-only default across Step 2, starter templates, and Step 3 verification solves both gaps cleanly across all supported harnesses.

## What Changes

Organize this initiative as a 3-tier, just-in-time OpenSpec cascade (`epic-5-subagent-instructions` -> 2 Waves -> atomic Phases):

- **In-Scope:**
  - **Wave 1 (`epic-5-subagent-instructions-wave-1-flow-config-and-template`):** Extend `flow-config.yaml` (`version: 1`) and the zero-dependency Python 3 `skills/apply-flow/scripts/flow_config.py` CLI to support optional additional instructions for canonical subagent roles (`all`, `implementer`, `doc_writer`, `verifier`) via inline text and/or safe relative file references, where sparse project overrides (`openspec/flow-config.yaml`) append after user-global defaults (`~/.config/openspec-flow/flow-config.yaml`). Update `flow_config.py detect-docs` starter template rendering (`render_manual_template`) to embed explicit end-user-experience-only guidance forbidding internal implementation details by default, and cover all new schema, layering, path-validation, CLI mutation/resolution, and template contracts with unit tests.
  - **Wave 2 (`epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails`):** Integrate role-instruction resolution into `skills/apply-flow/SKILL.md` for every spawned subagent role (Step 1 `implementer`, Step 2 `doc_writer`, Step 3 `verifier`, and Step 3 fix-retry `implementer`, each receiving `all` + role-specific instructions while respecting path-referenced context boundaries). Emphasize in Step 2 that the User's Manual MUST document end-user experience only and MUST NOT contain internal implementation details by default (unless explicitly overridden by project `template_path` or `doc_writer` instructions), extend Step 3's independent `Manual:` audit to flag leaked implementation details as `[GAP-k]`, and update `README.md`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and synced multi-harness plugin manifests.
- **Deferred (with Explicit Extension Seams):**
  - Dedicated interactive `configure-flow` skill alongside `configure-models` (Wave 1's clean `flow_config.py` CLI surface provides the exact backend a future skill can wrap).
  - Open/custom arbitrary role names beyond the canonical set (`all`, `implementer`, `doc_writer`, `verifier`) — canonical role validation can be relaxed or extended cleanly if future workflow roles are added.
  - Per-role merge-mode overrides (e.g., opting a project role into replacing instead of appending global instructions) — append-by-default is the baseline contract; Wave 1 can settle whether an explicit reset/replace escape hatch is needed without changing the core layering model.
- **Dropped:**
  - Storing prompt instructions inside `model-policy.yaml` (mixes capability-band model routing with role-based prompt guidance, where `implementer` spans multiple bands).
  - Creating a third standalone layered config file (e.g., `openspec/subagent-instructions.yaml`) and separate CLI surface when `flow-config.yaml` already owns workflow behavior and Step 5 denylist git discipline.
  - Adding third-party Python dependencies (such as PyYAML) to `flow_config.py`.
- **Deferred Technical Decisions (delegated to specific waves):**
  - Exact YAML key structure under `flow-config.yaml` (e.g., `subagents.<role>` list/object shape, inline vs. file-ref representation, path-safety rules for global vs. project file refs, exact `flow_config.py` subcommands/flags/JSON output for `resolve`/`show`/`set`/`unset`) and exact starter-template wording -> **Wave 1**.
  - Exact `apply-flow` Step 1/2/3 dispatch wiring, inline vs. path-referenced injection bounds for role instructions, Step 3 `Manual:` implementation-detail leakage audit phrasing, Step 5 denylist handling for referenced instruction files, `token_benchmark.py` Effectiveness-First anchors, and baseline refresh -> **Wave 2**.

### 3-Tier Wave-to-Phase Cascade Summary

1. **Tier 1 (this epic):** `epic-5-subagent-instructions` establishes cross-cutting role-instruction layering, end-user-only User's Manual guardrails, scope partitions, and scaffolds 2 proposal-only Wave handoffs.
2. **Tier 2 (`plan-waves`):** Each Wave (`epic-5-subagent-instructions-wave-<W>-<wave-slug>`) is investigated just-in-time against the live codebase and decomposed into atomic `epic-5-subagent-instructions-wave-<W>-phase-<P>-<phase-slug>` proposal-only handoffs.
3. **Tier 3 (`apply-flow`):** Each Phase is planned just-in-time (`isPlanningComplete: false`), implemented, independently verified, archived, and committed.

## Capabilities

### New Capabilities

- `subagent-role-instructions`: Cross-cutting contract for layered per-role subagent additional instructions in `flow-config.yaml` (`all`, `implementer`, `doc_writer`, `verifier`, inline + file refs, project appending to global), default end-user-experience-only User's Manual enforcement across writer/template/verifier, and the `epic-5-subagent-instructions` 2-wave cascade.

### Modified Capabilities

<!-- Downstream Waves 1-2 will introduce concrete delta specs on existing capabilities (`flow-config-and-user-manual`, `wave-execution-autonomy`, `token-footprint-benchmarking`) once each wave settles its detailed contracts. -->

## Impact

- **Planning artifacts (Tier 1):** `openspec/changes/epic-5-subagent-instructions/` and 2 proposal-only wave handoffs (`epic-5-subagent-instructions-wave-1-flow-config-and-template`, `epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails`).
- **Downstream implementation targets (Waves 1-2):** `skills/apply-flow/scripts/flow_config.py`, `skills/apply-flow/scripts/test_flow_config.py`, `skills/apply-flow/SKILL.md`, `README.md`, `openspec/specs/`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and synced multi-harness plugin manifests.
