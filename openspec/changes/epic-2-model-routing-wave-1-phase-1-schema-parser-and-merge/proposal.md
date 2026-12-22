# Proposal

## Why

Wave 1 needs a rock-solid, zero-dependency Python 3 stdlib foundation for parsing, validating, initializing, and layering `model-policy.yaml` before building live-enum resolution and `show`/`resolve` formatting on top. Implementing the schema, strict YAML subset parser, per-field merge engine, and `init`/`validate` subcommands first gives Phase 2 a verified, unit-tested data layer.

## What Changes

- Create `skills/apply-wave/scripts/model_policy.py` implementing:
  - Built-in 6-band default policy (`mechanical`, `routine`, `complex`, `complex_high`, `verifier`, `ceiling`), `exclude_patterns`, `retry_escalation`, and commented YAML template serializer.
  - Strict stdlib YAML subset parser with `file:line` diagnostics rejecting tabs, anchors/aliases, duplicate/unknown keys, invalid types, invalid regexes, and invalid `verifier` floor downgrades.
  - Layered config discovery (`OPENSPEC_FLOW_POLICY_PATH` / `XDG_CONFIG_HOME` / `~/.config/openspec-flow/model-policy.yaml` + optional `openspec/model-policy.yaml`) and per-field band merge.
  - CLI subcommands `init [--global|--project] [--force]` and `validate [--path <file>|--all] [--strict]` with `--openspec-dir` and `--json`.
- Create `skills/apply-wave/scripts/test_model_policy.py` with thorough `unittest` coverage for parsing, error diagnostics, per-field merging, verifier-floor enforcement, env-var path isolation, and `init`/`validate` CLI invocations.

## Capabilities

### New Capabilities

- `model-policy-cli` *(Phase 1 slice: schema, strict stdlib YAML parser, layered per-field merge, `init`, and `validate --strict`)*

### Modified Capabilities

<!-- None -->

## Impact

- **Parent Wave:** `openspec/changes/epic-2-model-routing-wave-1-policy-config-and-resolver/`
- **Depends on:** None
- **Consumed by:** `epic-2-model-routing-wave-1-phase-2-resolver-and-cli`
- **Target files:** `skills/apply-wave/scripts/model_policy.py`, `skills/apply-wave/scripts/test_model_policy.py`
