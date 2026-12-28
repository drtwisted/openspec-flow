# Proposal

## Why

`skills/apply-flow/scripts/flow_config.py` currently manages only the 6-field `docs:` section of `flow-config.yaml`, leaving no structured, validated way to configure optional additional instructions for spawned subagent roles (`all`, `implementer`, `doc_writer`, `verifier`). In addition, its `detect-docs` starter template generator (`render_manual_template`) does not yet state that User's Manual topic pages should cover the end-user experience only and exclude internal implementation details by default. Wave 1 settles the `flow-config.yaml` schema, zero-dependency CLI/validation/layering contract, starter template defaults, and unit tests before Wave 2 wires them into `apply-flow`.

## What Changes

- Extend layered `flow-config.yaml` (`version: 1`; built-in defaults < `~/.config/openspec-flow/flow-config.yaml` < sparse `openspec/flow-config.yaml`) in `skills/apply-flow/scripts/flow_config.py` with an optional canonical subagent role-instructions section (`all`, `implementer`, `doc_writer`, `verifier`).
- Support both inline instruction text and optional file references per role, with deterministic additive layer composition (`global all` -> `project all` -> `global <role>` -> `project <role>`), strict schema/role/path validation (`file:line` diagnostics), and zero external dependencies (Python 3 stdlib only).
- Extend `flow_config.py` CLI inspection, resolution, and mutation commands (`show`, `resolve`, `set`, `unset`, `reset`, `validate`) to handle role instructions cleanly alongside existing `docs:` keys without breaking backward compatibility for existing `flow-config.yaml` files.
- Update `flow_config.py detect-docs` starter template rendering (`render_manual_template`) so both greenfield and brownfield templates explicitly emphasize end-user-experience-only documentation and forbid internal implementation details by default.
- Add comprehensive unit test coverage in `skills/apply-flow/scripts/test_flow_config.py`.
- **Handoff Output:** Decompose into atomic proposal-only Tier 3 phases named `epic-5-subagent-instructions-wave-1-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

<!-- None; extends existing flow-config-and-user-manual capability and fulfills epic-5 subagent-role-instructions contracts. -->

### Modified Capabilities

- `flow-config-and-user-manual`: Extend the layered `flow-config.yaml` schema, `flow_config.py` CLI/validation/resolution surface, and `detect-docs` starter template with canonical per-role subagent instructions (`all`, `implementer`, `doc_writer`, `verifier`; inline + file refs; additive global->project merge) and default end-user-only User's Manual template guidance.

## Impact

- **Parent Epic:** `openspec/changes/epic-5-subagent-instructions/`
- **Depends on:** None (first wave of `epic-5-subagent-instructions`)
- **Consumed by:** `epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails`
- **Target files (downstream phases):** `skills/apply-flow/scripts/flow_config.py`, `skills/apply-flow/scripts/test_flow_config.py`, `openspec/specs/flow-config-and-user-manual/spec.md`

### Open Questions to Investigate

1. **YAML schema shape for role instructions:** What exact top-level key and per-role structure fits `flow_config.py`'s strict 2-space stdlib YAML parser best (e.g., `subagents.<role>.instructions` list of strings + `subagents.<role>.files` list of paths, vs. typed entries)?
2. **Global vs. project file-reference path validation & existence checks:** How should `flow_config.py` validate and resolve file paths in global (`~/.config/openspec-flow/flow-config.yaml`, e.g., relative to global config dir or `~/...`) vs. project (`openspec/flow-config.yaml`, strictly repo-relative without `..` traversal), and should missing referenced files fail `validate --strict` or warn?
3. **CLI surface for reading & mutating role instructions:** Should `flow_config.py resolve` accept `--role <implementer|doc_writer|verifier>` (or return all roles by default), and how should `set`/`unset` handle list mutations (e.g., `--append` / `--remove` mirroring `model_policy.py`)?
4. **End-user-only starter template wording:** What exact guidance block and per-section hints should `render_manual_template()` emit for greenfield and brownfield templates so doc writers and verifiers have a clear, concise default standard?
