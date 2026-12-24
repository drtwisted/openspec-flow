# Proposal

## Why

Before layer-attribution/diff reporting or the `configure-models` interactive skill can manipulate user-global and sparse project model-routing policies safely, `skills/apply-wave/scripts/model_policy.py` needs built-in named presets, a canonical full/sparse YAML serializer, and strictly validated `set`, `unset`, and `reset` CLI mutations with `--dry-run` previews and empty sparse-override cleanup.

## What Changes

- Update `skills/apply-wave/scripts/model_policy.py` (Python 3 stdlib only, preserving full backward compatibility with existing `init`, `validate`, `resolve`, and `show` behavior):
  - Add `PRESETS` registry (`economy`, `balanced`, `quality`) upholding the strict `verifier` flagship floor and `ceiling` confirmation gate, plus `presets [--available <csv>] [--allow-orchestrator] [--json]`.
  - Add canonical `render_policy_yaml(data, *, sparse=False, preset_name=None)` outputting strict 2-space YAML guaranteed to round-trip cleanly through `parse_policy_yaml` and `validate_policy_layer`.
  - Extend `init` with `--preset <name>` (default `balanced`) and `--dry-run`.
  - Add `set (--global | --project) <key> <value...> [--append | --remove] [--dry-run]`, `unset (--global | --project) <key> [--dry-run]`, and `reset (--global | --project) [--preset <name>] [--delete] [--dry-run]`.
  - Enforce dotted leaf paths (`bands.<band>.prefer|fallback|requires_confirmation`, `retry_escalation.<field>`, `exclude_patterns`), section-level `unset` (`bands.<band>`, `bands`, `retry_escalation`, `exclude_patterns`), sparse `--project` creation/writes, auto-deletion of empty sparse files after final `unset` or `reset --project`, and strict pre-write layer + merged validation before any atomic file write or deletion.
- Extend `skills/apply-wave/scripts/test_model_policy.py` with comprehensive unit tests covering presets, `init --preset`/`--dry-run`, `set` (scalar, list replace/append/remove, sparse project creation, verifier-floor rejection), `unset` (leaf, section, parent pruning, empty-file auto-delete), and `reset` (`--project`, `--global`, `--preset`, `--delete`, `--dry-run`).

## Capabilities

### New Capabilities

<!-- None; implements Wave 1 slice of `model-policy-cli`. -->

### Modified Capabilities

- `model-policy-cli`: Add built-in named presets (`economy`, `balanced`, `quality`), `presets` command, `init --preset`/`--dry-run`, and strictly validated `set`, `unset`, and `reset` mutations with sparse project override serialization and cleanup.

## Impact

- **Parent Wave:** `openspec/changes/epic-3-configure-models-wave-1-policy-cli-mutations/`
- **Depends on:** None (Phase 1 is unblocked once Wave 1 commits)
- **Consumed by:** `epic-3-configure-models-wave-1-phase-2-attribution-diff-and-specs`
- **Target files:** `skills/apply-wave/scripts/model_policy.py`, `skills/apply-wave/scripts/test_model_policy.py`, and `openspec/specs/model-policy-cli/spec.md` (via Phase 1 archive sync).
