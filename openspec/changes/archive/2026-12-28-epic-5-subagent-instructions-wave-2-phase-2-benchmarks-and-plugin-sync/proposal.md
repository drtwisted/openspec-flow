# Proposal

## Why

After Phase 1 wires `flow_config.py` role-instruction dispatch, end-user-only User's Manual guardrails, Step 3 leakage auditing, and Step 5 `subagents.*.files` denylist protection into `skills/apply-flow/SKILL.md`, the benchmark harness must lock those invariants against future compaction drift, recalibrate `docs/benchmarks/token-baseline.json`, and synchronize/validate all multi-harness plugin manifests and Codex packaging.

## What Changes

- Update `tests/token_benchmark.py`:
  - Add a dedicated `subagent_role_instructions_and_manual_guardrails` Effectiveness-First anchor group to `_APPLY_FLOW_ANCHORS` (raising total anchor checks across all 4 skills from `32` to `33`), verifying up-front `flow_config.py resolve` role-instruction dispatch across `implementer`, `doc_writer`, and `verifier`, path-referenced `resolved_path` file passing with gate precedence, Step 2 end-user-only manual defaults, Step 3 verifier `Manual:` leakage `[GAP-k]` audit with `template_path`/`doc_writer` override awareness, and Step 5 `subagents.*.files` Commit Plan denylist protection.
- Update `tests/test_token_benchmark.py`:
  - Update total anchor count assertions from `32` to `33`.
  - Add strip-mutation regression tests covering every new pattern in `apply-flow:subagent_role_instructions_and_manual_guardrails` and add a dedicated passing-anchor test method verifying `--check` fails whenever any pattern is stripped even if file size decreases.
- Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and confirm `python3 tests/token_benchmark.py --check` exits 0 with zero warnings.
- Run multi-harness plugin sync, strict validation, Codex packaging check, and full `unittest` suites:
  - `python3 scripts/sync_plugin.py --root .`
  - `python3 scripts/validate_plugin.py --root . --strict`
  - `python3 scripts/package_codex.py --root . --check`
  - `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`
  - `python3 -m unittest discover -s skills/plan-roadmap/scripts -p 'test_*.py' -v`
  - `python3 -m unittest discover -s tests -p 'test_*.py' -v`
- Sync delta spec for `token-footprint-benchmarking`.

## Capabilities

### New Capabilities

<!-- None; modifies existing token-footprint-benchmarking capability. -->

### Modified Capabilities

- `token-footprint-benchmarking`: Add the dedicated `subagent_role_instructions_and_manual_guardrails` anchor group (33 total checks), strip-mutation tests, refreshed `docs/benchmarks/token-baseline.json`, and verified multi-harness manifest sync/packaging parity.

## Impact

- **Parent Wave:** `openspec/changes/epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails/`
- **Depends on:** `epic-5-subagent-instructions-wave-2-phase-1-apply-flow-integration`
- **Consumed by:** CI/release checks and all multi-harness distributions (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`)
- **Target files:** `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, `openspec/specs/token-footprint-benchmarking/spec.md`, and synced plugin manifests (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`, `agent-plugin.json` if touched by sync)
