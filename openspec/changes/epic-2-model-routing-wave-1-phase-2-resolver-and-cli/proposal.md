# Proposal

## Why

With Phase 1's strict YAML schema, layered per-field merge, and `init`/`validate` tooling in place, Wave 1 needs the deterministic live-enum + abstract-tier resolution engine and human/JSON `show` and `resolve` CLI subcommands so Wave 2 can wire `apply-wave` first-run onboarding and Pre-Step 1 dispatch directly to `model_policy.py`.

## What Changes

- Extend `skills/apply-wave/scripts/model_policy.py` with:
  - Deterministic resolution engine matching ordered `prefer` chains against `--available <csv>`, enforcing `exclude_patterns` (excluding `Orchestrator (*)` unless `--allow-orchestrator` is passed), falling back cleanly to each band's abstract tier (`flash_lite`, `flash`, `pro`, `inherit`), and reporting `requires_confirmation` and retry `next_band`.
  - `resolve --band <name> [--available <csv>] [--allow-orchestrator] [--json]` subcommand.
  - `show [--available <csv>] [--allow-orchestrator] [--json]` subcommand rendering `configured` state, active layer source(s), editable file path(s), and resolved routing table for all 6 bands.
- Expand `skills/apply-wave/scripts/test_model_policy.py` with unit and subprocess CLI tests covering exact-model selection, `Helium -> Hydrogen -> fallback` degradation, `Orchestrator (*)` exclusion/override, retry `next_band` chain, unconfigured vs configured `show` output, and `--json` contracts.
- Run full script test suite and multi-harness plugin packaging/validation checks (`scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, `scripts/package_codex.py --check`).

## Capabilities

### New Capabilities

- `model-policy-cli` *(Phase 2 slice: deterministic live-enum/fallback resolver, `resolve`, `show`, and multi-harness packaging verification)*

### Modified Capabilities

<!-- None -->

## Impact

- **Parent Wave:** `openspec/changes/epic-2-model-routing-wave-1-policy-config-and-resolver/`
- **Depends on:** `epic-2-model-routing-wave-1-phase-1-schema-parser-and-merge`
- **Consumed by:** `epic-2-model-routing-wave-2-skill-integration-and-onboarding`
- **Target files:** `skills/apply-wave/scripts/model_policy.py`, `skills/apply-wave/scripts/test_model_policy.py`
