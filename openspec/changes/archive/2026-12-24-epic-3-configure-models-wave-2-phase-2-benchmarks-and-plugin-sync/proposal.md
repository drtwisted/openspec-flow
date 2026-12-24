# Proposal

## Why

After Phase 1 adds `skills/configure-models/` and updates `skills/apply-wave/SKILL.md`, `README.md`, and `agent-plugin.json`, the plugin requires Effectiveness-First structural anchors and strip tests protecting `skills/configure-models/SKILL.md` in `tests/token_benchmark.py` and `tests/test_token_benchmark.py`, a refreshed 3-skill `docs/benchmarks/token-baseline.json`, and synced/validated multi-harness manifests across Claude Code, OpenCode, Codex, and Antigravity.

## What Changes

- Update `tests/token_benchmark.py` to add `_CONFIGURE_MODELS_ANCHORS` (5 Effectiveness-First structural invariants covering sibling `model_policy.py` CLI + hard stop, `--dry-run` preview + interactive prompting/non-echo, strict `verifier` floor + `ceiling` gate, sparse project overrides + reset, and multi-harness abstract fallback + no-auto-commit git discipline) and register `configure-models` in `evaluate_effectiveness_invariants`.
- Update `tests/test_token_benchmark.py` with dedicated strip tests verifying that removing any of the 5 `configure-models` anchors causes `tests/token_benchmark.py --check` to exit non-zero and name the missing anchor.
- Run `python3 scripts/sync_plugin.py --root .` to synchronize all target manifests (`.claude-plugin/plugin.json`, `.antigravity-plugin/plugin.json`, `plugin.json`, `.codex-plugin/plugin.json`, `package.json`, `.opencode/plugins/_generated.js`) with `agent-plugin.json`.
- Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` for the 3-skill layout.
- Verify all suites exit 0 with zero warnings: `python3 tests/token_benchmark.py --check`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, and `python3 -m unittest discover -s tests -p 'test_*.py' -v`.

## Capabilities

### New Capabilities

<!-- None; completes Wave 2 benchmark and packaging slice of `model-routing-configuration`. -->

### Modified Capabilities

- `token-footprint-benchmarking`: Add 5 Effectiveness-First structural anchors and strip tests for `skills/configure-models/SKILL.md` and refresh `docs/benchmarks/token-baseline.json` for the 3-skill plugin layout.

## Impact

- **Parent Wave:** `openspec/changes/epic-3-configure-models-wave-2-configure-models-skill/`
- **Depends on:** `epic-3-configure-models-wave-2-phase-1-skill-and-cross-links`
- **Consumed by:** End users across Antigravity, Claude Code, OpenCode, and Codex
- **Target files:** `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, synced target manifests (`.claude-plugin/plugin.json`, `.antigravity-plugin/plugin.json`, `plugin.json`, `.codex-plugin/plugin.json`, `package.json`, `.opencode/plugins/_generated.js`), and `openspec/specs/token-footprint-benchmarking/spec.md` (via Phase 2 & Wave 2 archive sync).
