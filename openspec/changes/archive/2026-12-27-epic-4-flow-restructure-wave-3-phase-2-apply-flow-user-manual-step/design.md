# Design: Wave 3 Phase 2 — `apply-flow` Steps 0–5 & User's Manual Sync

## Context

See `proposal.md` — Why, and parent Wave 3 `openspec/changes/epic-4-flow-restructure-wave-3-user-manual-docs/design.md` (decisions D1–D5).

Phase 1 delivered and verified `skills/apply-flow/scripts/flow_config.py` and `test_flow_config.py`. Phase 2 updates `skills/apply-flow/SKILL.md` cleanly to Steps 0–5, synchronizes `skills/plan-waves/SKILL.md`'s Tier 3 summary, and documents `flow-config.yaml` / `flow_config.py` and User's Manual capture in `README.md`. Phase 3 will immediately follow to update `tests/token_benchmark.py` anchors/Surface 3-4 matchers, refresh `docs/benchmarks/token-baseline.json`, and sync multi-harness plugin manifests.

## Goals / Non-Goals

**Goals:**
- Cleanly renumber `skills/apply-flow/SKILL.md` to Steps 0–5 while keeping it compact, single-file, and preserving every existing safety gate and non-echo guardrail:
  - Step 0: Resolve Change & Complete Missing Planning Artifacts (update internal step cross-references from Steps 2/4 to Steps 3/5).
  - Step 1: Resolve Execution Plan & Delegate `openspec apply`.
  - **Step 2: User's Manual Sync (`flow_config.py`)**: resolve effective `docs:` via `FLOW_CONFIG_CLI="python3 <skill-dir>/scripts/flow_config.py"` (`resolve [--override-capture implicit|ask|off] --json`; HARD STOP if `flow_config.py` fails or YAML is invalid); if `capture == off`, skip cleanly; otherwise pre-classify `user-facing` vs. `internal-only` from the diff and specs — when `exclude_internal: true` and `internal-only`, auto-skip and record an `unattended`/`agent` (`stage: implementation`) decision; under `ask` for `user-facing` or ambiguous changes, confirm via native picker (plain-text fallback; post-confirmation non-echo); on first active run without a saved project template (`openspec/flow-config.yaml` / `template_path`), run `$FLOW_CONFIG_CLI detect-docs --json` and confirm inferred brownfield layout or greenfield `docs/manual/` + `INDEX.md` + 6-section starter template in one native picker turn (`set --project` + `detect-docs --write-template`); dispatch a policy-routed doc-writer `self` subagent (`writer_band`) to update affected per-topic pages + `index_file` under `manual_dir` (never `git commit`).
  - **Step 3: Independent Task-Completion Verification (Hard Gate)** (formerly Step 2): extend the single higher-tier verifier (`verifier` floor) with mandatory `Manual:` line in `VERDICT: PASS` / `FAIL` (`Manual: PASS (<updated files>)` or `Manual: SKIP verified (internal-only|off)` or `[GAP-k]` on missing/inaccurate docs) and run `$FLOW_CONFIG_CLI validate --all --strict` ONLY if a flow-config YAML changed in this change.
  - **Step 4: Sync Specs, Archive Change & Update Parent Wave** (formerly Step 3).
  - **Step 5: Commit Plan Gate** (formerly Step 4): add `openspec/flow-config.yaml` and the configured `template_path` (e.g. `openspec/docs-template.md`) to the non-simple auto-commit HARD STOP denylist while explicitly allowing routine topic pages inside `manual_dir` in simple auto-commits.
- Update `skills/plan-waves/SKILL.md` Tier 3 workflow box to show Steps 0–5 concisely (including Step 2 User's Manual Sync, Step 3 combined verifier, Step 4 archive/sync, Step 5 split commit reporting) without weakening any `plan-waves` anchor.
- Update `README.md` to document `flow_config.py`, `flow-config.yaml`, and `apply-flow`'s User's Manual capture.

**Non-Goals:**
- Modifying `skills/configure-models/SKILL.md` (stays model-only per D4).
- Modifying `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, or synced plugin manifests (deferred to Phase 3).

## Decisions

### D1. Compact Step 2 Prose Delegating All Config/Discovery Mechanics to `flow_config.py`
- **Choice:** Add concise, structured Step 2 bullets (~18–22 lines) in `skills/apply-flow/SKILL.md` invoking `$FLOW_CONFIG_CLI resolve`, `detect-docs`, `set --project`, and `validate --all --strict`, and update all internal step cross-references (`Step 2` -> `Step 3`, `Step 3` -> `Step 4`, `Step 4` -> `Step 5`) consistently across Overview, Model Tier Policy, Steps 0–5, Rationalizations, and Red Flags.
- **Rationale:** Keeps Surface 1 token growth tight while making every new Step 2/3/5 invariant explicit and unambiguous for Phase 3's benchmark anchors.

## Risks / Trade-offs

- **Incomplete internal step renumbering (stray `Step 2` referring to verifier or `Step 4` referring to Commit Gate)** -> Mitigation: Audit every `Step [0-5]` occurrence in `skills/apply-flow/SKILL.md` and `skills/plan-waves/SKILL.md` during Step 1 and verify independently in Step 2!
