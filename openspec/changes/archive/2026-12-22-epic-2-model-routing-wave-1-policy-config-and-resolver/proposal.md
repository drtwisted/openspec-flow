# Proposal

## Why

Before `apply-wave` and `plan-waves` can replace their hardcoded static `Model Tier Policy` table with signal-grounded, user-editable subagent model routing, the repository needs a deterministic, zero-dependency Python 3 stdlib schema, layered YAML loader, and live-enum resolver (`skills/apply-wave/scripts/model_policy.py`) backed by unit tests. Separating this foundation into Wave 1 ensures Wave 2 integrates against a verified CLI contract rather than fragile prompt-only YAML parsing.

## What Changes

- Define the layered human-editable YAML policy format supporting user-global defaults (`~/.config/openspec-flow/model-policy.yaml`) and optional project-level overrides (`openspec/model-policy.yaml`).
- Seed the balanced Approach 1 default preference chain (`mechanical`, `routine`, `complex` / coupled high-risk, `verifier` strict floor, `ceiling` confirmation boundary, and leaf-subagent exclusion of `Orchestrator (*)` variants).
- Build a zero-dependency Python 3 stdlib CLI (`skills/apply-wave/scripts/model_policy.py`) supporting `init`, `show`, `resolve`, and `validate --strict`, with deterministic live-enum matching and automatic abstract-tier fallback (`flash_lite`, `flash`, `pro`, `inherit`).
- Add comprehensive `unittest` coverage (`skills/apply-wave/scripts/test_model_policy.py`) verifying YAML parsing, layered merging, live-enum degradation, fallback tiers, validation diagnostics, and isolated config-path overrides.
- **Handoff Output:** Tier 2 investigation will decompose this wave into atomic proposal-only phase handoffs named `epic-2-model-routing-wave-1-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

- `model-policy-cli`: Layered YAML schema, stdlib parser/validator, deterministic live-enum + abstract-tier resolution engine, and CLI contract for `skills/apply-wave/scripts/model_policy.py`.

### Modified Capabilities

<!-- None; cross-cutting requirements live in parent epic `subagent-model-routing`. -->

## Impact

- **Parent Epic:** `openspec/changes/epic-2-model-routing/`
- **Depends on:** None (Wave 1 is unblocked once Tier 1 commits)
- **Consumed by:** `epic-2-model-routing-wave-2-skill-integration-and-onboarding`
- **Downstream code targets (executed in Tier 3 phases):** `skills/apply-wave/scripts/model_policy.py`, `skills/apply-wave/scripts/test_model_policy.py`, and plugin packaging verification (`scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, `scripts/package_codex.py --check`).
- **Open Questions to Investigate (in Tier 2 `openspec-explore`):**
  1. Should `complex` split into two explicit bands (`complex` -> `Neon (Medium)` and `complex_high` -> `Neon (High)`) or stay a single `complex` band with `standard`/`high_risk` variants?
  2. When `openspec/model-policy.yaml` partially overrides `~/.config/openspec-flow/model-policy.yaml`, should merging happen per-field inside a band (e.g., overriding only `prefer` while inheriting `fallback`) or per-band replacement?
  3. What exact CLI flags, exit codes, and compact/JSON output shapes should `model_policy.py` (`init`, `show`, `resolve`, `validate --strict`) expose—including `XDG_CONFIG_HOME` / `OPENSPEC_FLOW_CONFIG` env overrides and `--available` / `--swarm` live-model inputs?
  4. What strict YAML subset rules and helpful error diagnostics should `validate --strict` enforce so hand-edited configs fail clearly without requiring PyYAML?
