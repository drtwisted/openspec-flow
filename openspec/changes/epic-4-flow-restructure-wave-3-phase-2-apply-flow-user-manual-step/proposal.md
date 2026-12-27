# Proposal

## Why

Once `skills/apply-flow/scripts/flow_config.py` and its unit tests are verified, `skills/apply-flow/SKILL.md` needs clean Steps 0–5 numbering integrating Step 2 (User's Manual Sync with brownfield/greenfield template adoption, `internal-only` auto-skip, and policy-routed `writer_band` subagent), Step 3 (combined independent verifier `Manual:` audit), Step 4 (archive & sync), and Step 5 (Commit Plan Gate denylisting `openspec/flow-config.yaml` and `template_path` while permitting routine `manual_dir` topic pages), alongside synchronized `skills/plan-waves/SKILL.md` and `README.md`.

## What Changes

- Update `skills/apply-flow/SKILL.md` cleanly to Steps 0–5 per Wave 3 design decisions D1–D4:
  - **Step 2 (User's Manual Sync):** Resolve effective `docs:` via `flow_config.py resolve [--override-capture ...]`; auto-skip `internal-only` changes when `exclude_internal: true` (even under `ask`) with a recorded `unattended` rationale; prompt under `ask` only for user-facing or ambiguous changes; run one-turn brownfield/greenfield template adoption via `flow_config.py detect-docs` + native picker on first run; dispatch `writer_band` subagent to update affected topic pages + `index_file` under `manual_dir`.
  - **Step 3 (Combined Independent Verifier):** Extend `VERDICT: PASS` / `FAIL` contract with mandatory `Manual:` line auditing manual accuracy against real diff/tests and sanity-checking `internal-only` skips (plus `$FLOW_CONFIG_CLI validate --all --strict` when a flow-config YAML changed).
  - **Step 4 (Sync Specs, Archive & Update Parent Wave)** and **Step 5 (Commit Plan Gate):** Denylist `openspec/flow-config.yaml` and configured `template_path` while allowing routine topic pages inside `manual_dir` in simple auto-commits.
- Update `skills/plan-waves/SKILL.md` Tier 3 workflow summary to reflect Steps 0–5 (including Step 2 User's Manual Sync, Step 3 combined verifier, and split Step 5 commit reporting) and update `README.md` to document `flow_config.py` / `flow-config.yaml` and User's Manual capture.
- Keep `skills/configure-models/SKILL.md` model-only and verify all unit test suites (`skills/apply-flow/scripts`, `skills/plan-roadmap/scripts`, `tests/test_release.py`) pass cleanly.

## Capabilities

### New Capabilities

<!-- None -->

### Modified Capabilities

- `wave-execution-autonomy`: Integrate `apply-flow` Steps 0–5 (Step 2 User's Manual Sync, Step 3 combined verifier `Manual:` audit, Step 5 `flow-config.yaml`/template denylist vs. `manual_dir` allowance) and synchronize `plan-waves` Tier 3 summary.

## Impact

- **Parent Wave:** `openspec/changes/epic-4-flow-restructure-wave-3-user-manual-docs/`
- **Depends on:** `epic-4-flow-restructure-wave-3-phase-1-flow-config-cli-and-tests`
- **Consumed by:** `epic-4-flow-restructure-wave-3-phase-3-benchmarks-and-plugin-sync`
- **Concrete targets:** `skills/apply-flow/SKILL.md`, `skills/plan-waves/SKILL.md`, `README.md`.
