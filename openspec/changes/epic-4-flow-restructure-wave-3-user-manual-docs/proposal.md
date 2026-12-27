# Proposal

## Why

OpenSpec already maintains normative developer specifications under `openspec/specs/`, but projects using `openspec-flow` have no built-in workflow mechanism to keep human-facing User's Manual documentation synchronized as changes ship. Adding a layered `flow-config.yaml` configuration system (sibling to `model-policy.yaml`) and a portable Step 2 User's Manual synchronization stage inside `apply-flow`—with greenfield/brownfield first-run template adoption, internal-only skip filtering, and unified Step 3 independent verification—ensures user-facing documentation stays accurate beside developer specs across all four harnesses.

## What Changes

- Introduce layered `flow-config.yaml` (`built-in default: docs.capture = ask` < `~/.config/openspec-flow/flow-config.yaml` < sparse `openspec/flow-config.yaml` < explicit session override) managed by zero-dependency Python 3 CLI `skills/apply-flow/scripts/flow_config.py` (with unit tests in `skills/apply-flow/scripts/test_flow_config.py`):
  - Namespaced top-level sections starting with `docs:` (`capture: implicit | ask | off`, `manual_dir`, `template_path`, `exclude_internal`, `writer_band`) to preserve a clean forward consolidation seam for future settings.
  - Structured read/write/validate commands (`show`, `resolve`, `init`, `set`, `unset`, `reset`, `validate --all --strict`) mirroring `model_policy.py` conventions, atomic writes, and `--dry-run` previews.
- Integrate User's Manual capture into `skills/apply-flow/SKILL.md` (cleanly numbered Steps 0-5):
  - **Step 2 (User's Manual Sync, between implementation and verification):** Resolve effective `docs.capture` mode (`implicit` / `ask` / `off`) with session override support; run first-run greenfield starter scaffolding or brownfield existing-docs layout discovery -> propose & confirm template via native picker -> persist `openspec/flow-config.yaml` + project template; classify changes as `user-facing` vs. `internal-only` (skipping internals with a recorded rationale); dispatch a policy-routed doc-writer subagent to update affected per-topic pages under `manual_dir` following the project template.
  - **Step 3 (Combined Independent Verifier):** Extend the single independent higher-tier verifier contract with a mandatory `Manual:` audit line verifying User's Manual accuracy against the real diff/CLI/specs and sanity-checking `internal-only` skips before issuing `VERDICT: PASS`.
  - **Step 5 (Commit Plan Gate):** Add `openspec/flow-config.yaml` and the configured project doc template to the auto-commit HARD STOP denylist (matching `openspec/model-policy.yaml`), while permitting routine topic pages inside `manual_dir` in simple auto-commits.
- Update `README.md`, `skills/plan-waves/SKILL.md` Tier 3 summary, `tests/token_benchmark.py` anchors/baseline, synced multi-harness manifests, and OpenSpec specs.
- **Handoff Output:** Tier 2 investigation will decompose this wave into atomic proposal-only phase handoffs named `epic-4-flow-restructure-wave-3-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

- `flow-config-and-user-manual`: Layered `flow-config.yaml` schema and zero-dependency `flow_config.py` CLI (`default: ask < global < sparse project < session override`), greenfield/brownfield first-run User's Manual template adoption, per-topic manual synchronization, and internal-only filtering.

### Modified Capabilities

- `wave-execution-autonomy`: Add `apply-flow` Step 2 (User's Manual Sync), Step 3 combined verifier `Manual:` audit & `internal-only` sanity check, Step 5 commit-footprint boundaries for `openspec/flow-config.yaml`/template vs. `manual_dir`, and synchronized `plan-waves` Tier 3 summary.
- `token-footprint-benchmarking`: Add Effectiveness-First structural anchors and baseline coverage for `flow-config.yaml`, Step 2 User's Manual capture, and Step 3 combined verification.

## Impact

- **Parent Epic:** `openspec/changes/epic-4-flow-restructure/`
- **Depends on:** `epic-4-flow-restructure-wave-1-apply-flow` (for settled `skills/apply-flow/` and `skills/apply-flow/scripts/` layout)
- **Consumed by:** All standalone and wave-phase changes executed via `apply-flow`
- **Downstream code targets (executed in Tier 3 phases):** `skills/apply-flow/scripts/flow_config.py`, `skills/apply-flow/scripts/test_flow_config.py`, `skills/apply-flow/SKILL.md`, `skills/plan-waves/SKILL.md`, `README.md`, `.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`, `openspec/specs/`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`.
- **Open Questions to Investigate (in Tier 2 `openspec-explore`):**
  1. What exact `flow-config.yaml` schema fields and defaults should `docs:` define (`capture: ask`, `manual_dir: docs/manual`, `template_path: openspec/docs-template.md`, `index_file: INDEX.md`, `exclude_internal: true`, `writer_band: routine`)?
  2. What exact brownfield discovery heuristics (e.g., scanning `docs/`, `README.md`, `wiki/`, static-site configs) and starter greenfield template structure should first-run adoption use so proposals fit cleanly into one native picker confirmation?
  3. Under `docs.capture: ask`, should Step 2 still pre-classify `internal-only` changes (offering skip as recommended, or auto-skipping) before prompting the user, and how should explicit session overrides be recorded in `decisions.py`?
  4. Should `apply-flow` renumber Steps 0-4 to Steps 0-5 cleanly (updating all anchors/specs) or keep Step 1.5, and should `flow_config.py` share a small internal YAML helper with `model_policy.py` or stay fully self-contained?
