# Design: Wave 3 Phase 3 — Steps 0–5 Benchmarks, Baseline Refresh & Manifest Sync

## Context

See `proposal.md` — Why, and parent Wave 3 `openspec/changes/epic-4-flow-restructure-wave-3-user-manual-docs/design.md` (decision D5).

Phase 1 delivered `skills/apply-flow/scripts/flow_config.py` + `test_flow_config.py`, and Phase 2 renumbered `skills/apply-flow/SKILL.md` cleanly to Steps 0–5 with Step 2 User's Manual Sync, Step 3 combined independent verification (`Manual:` line), Step 4 Archive & Sync, and Step 5 Commit Plan Gate (`openspec/flow-config.yaml` + `template_path` denylist vs. `manual_dir` allowance), plus synchronized `skills/plan-waves/SKILL.md` and `README.md`. Phase 3 finishes Wave 3 and Epic 4 by updating `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and syncing/strictly validating all four multi-harness plugin manifests.

## Goals / Non-Goals

**Goals:**
- Update `tests/token_benchmark.py` for `apply-flow` Steps 0–5:
  - Update `plan-waves:tier_3_split_step_4_sync` (or rename/update regex cleanly to match `Step 5` split reporting in `plan-waves`).
  - Update Surface 3 section matchers (`Step 1` + `Step 2` + `Step 3`) and Surface 4 interactive gate extractor (`apply-flow:step_5_commit_plan_gate` matching `Step 5:` instead of `Step 4:`) preserving 5/5 interactive gate non-echo coverage.
  - Add Effectiveness-First anchors on `skills/apply-flow/SKILL.md` covering: `flow_config.py` / `flow-config.yaml` layering + hard stop, Step 2 User's Manual Sync + brownfield/greenfield `detect-docs` template adoption + `internal-only` auto-skip, Step 3 combined independent verifier `Manual:` audit line, and Step 5 `openspec/flow-config.yaml` + `template_path` denylist.
- Add strip-test cases in `tests/test_token_benchmark.py` verifying `--check` fails whenever any new `flow_config` / User's Manual / `Manual:` / `openspec/flow-config.yaml` anchor is stripped.
- Refresh `docs/benchmarks/token-baseline.json` and run `sync_plugin.py --root .`, `validate_plugin.py --strict`, `package_codex.py --check`, and all three repository unit test suites cleanly.

**Non-Goals:**
- Editing `skills/apply-flow/SKILL.md`, `skills/plan-waves/SKILL.md`, `skills/configure-models/SKILL.md`, `skills/plan-roadmap/SKILL.md`, `CHANGELOG.md`, or `docs/benchmarks/token-audit.md`.

## Decisions

### D1. Cleanly Align Benchmark Section Matchers & Anchors With Steps 0–5
- **Choice:** Update Surface 3 (`Step 1`, `Step 2`, `Step 3`), Surface 4 (`Step 5:`), and `plan-waves` Tier 3 split-step regex to match Steps 0–5 cleanly, add a dedicated `flow_config_and_user_manual` anchor group in `_APPLY_FLOW_ANCHORS` (checking `flow_config.py`, `flow-config.yaml`, `detect-docs`, `internal-only`, `Manual:` verifier audit, and `openspec/flow-config.yaml` denylist), and verify every new anchor with a strip test in `tests/test_token_benchmark.py`.
- **Rationale:** Ensures none of the new Wave 3 safety gates or Step 2/3/5 invariants can ever be silently stripped in future edits.

## Risks / Trade-offs

- **Synced manifests touch `package.json` / `.claude-plugin/` / `.codex-plugin/` / `.antigravity-plugin/`** -> Mitigation: Expected output of `scripts/sync_plugin.py --root .` (if anything changed); Step 5 Commit Plan Gate handles approval cleanly.
