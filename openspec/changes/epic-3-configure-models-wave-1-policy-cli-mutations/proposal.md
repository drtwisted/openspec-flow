# Proposal

## Why

`skills/apply-wave/scripts/model_policy.py` currently supports only read/validate/resolve commands and a fixed full-default `init`, forcing users to hand-edit raw YAML whenever they want to switch cost/quality profiles, tune individual band fields, manage sparse project overrides in `openspec/model-policy.yaml`, or check which layer (`default`, `global`, `project`) supplies each setting. Extending `model_policy.py` in Wave 1 with zero-dependency structured mutation, preset, sparse-override, dry-run, and layer-attribution commands ensures Wave 2's `configure-models` skill stays token-efficient and operates on a deterministic, strictly validated CLI contract.

## What Changes

- Extend `skills/apply-wave/scripts/model_policy.py` in place (Python 3 stdlib only, 100% backward-compatible with existing `init`, `show`, `resolve`, and `validate` commands and outputs):
  - Add a built-in named preset catalog (`economy`, `balanced`, `quality`) honoring strict `verifier` flagship-floor and `ceiling` confirmation invariants, with CLI commands to list/inspect and apply presets to `--global` or `--project` (plus `--dry-run` preview).
  - Add structured per-field mutation and reset commands (`set`, `unset`, `reset`) supporting sparse project overrides in `openspec/model-policy.yaml` (writing only explicitly overridden fields + `version: 1`, pruning empty containers, and cleanly removing overrides on unset/reset) with pre-write strict schema + verifier-floor validation and atomic file writes.
  - Add layer-attribution and diff inspection (`default` vs. `global` vs. `project` provenance per field and top-level setting) alongside live-enum vs. abstract-tier fallback dry-run simulation.
- Add comprehensive `unittest` coverage in `skills/apply-wave/scripts/test_model_policy.py` covering presets, sparse project overrides, per-field `set`/`unset`/`reset`, verifier-floor rejection on invalid mutations, `--dry-run` non-mutation guarantees, layer attribution, and backward compatibility of all existing CLI commands.
- Update `openspec/specs/model-policy-cli/spec.md` with normative requirements and scenarios for the new CLI surface.
- **Handoff Output:** Tier 2 investigation will decompose this wave into atomic proposal-only phase handoffs named `epic-3-configure-models-wave-1-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

<!-- None; builds on `model-routing-configuration` and extends `model-policy-cli`. -->

### Modified Capabilities

- `model-policy-cli`: Add named presets (`economy`, `balanced`, `quality`), structured per-field `set`/`unset`/`reset` mutations with sparse project override serialization and pre-write strict validation, `--dry-run` previews, and layer-attribution/diff inspection.

## Impact

- **Parent Epic:** `openspec/changes/epic-3-configure-models/`
- **Depends on:** None (Wave 1 is unblocked once Tier 1 commits)
- **Consumed by:** `epic-3-configure-models-wave-2-configure-models-skill`
- **Downstream code targets (executed in Tier 3 phases):** `skills/apply-wave/scripts/model_policy.py`, `skills/apply-wave/scripts/test_model_policy.py`, `openspec/specs/model-policy-cli/spec.md`, and plugin validation/packaging checks (`scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, `scripts/package_codex.py --check`).
- **Open Questions to Investigate (in Tier 2 `openspec-explore`):**
  1. What exact band preference chains, fallbacks, confirmation gates, and retry thresholds should define the `economy`, `balanced`, and `quality` presets while strictly upholding the `verifier` flagship floor?
  2. What exact CLI subcommands, flags, and JSON schemas should expose presets (`presets`, `init --preset`, `preset`), mutations (`set`, `unset`, `reset`), dry-run previews (`--dry-run`), and layer attribution/diff (`show --layers` vs. `diff`)?
  3. When `unset` removes the last override key in `openspec/model-policy.yaml` (or `reset --project` runs), should the project override file be deleted cleanly to restore pure global inheritance, and how should `reset --global` behave?
  4. What exact key-path syntax (`bands.<band>.<field>`, `retry_escalation.<field>`, `exclude_patterns`) and list-edit operations (replace vs. append/remove) should `set` and `unset` support?
