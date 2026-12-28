# Proposal

## Why

`flow_config.py detect-docs` generates greenfield and brownfield User's Manual topic templates (`render_manual_template`) without explicitly instructing writers and verifiers to stick to the end-user experience and exclude internal implementation details by default. Phase 2 embeds that default guardrail directly into starter templates and section hints so both newly adopted projects and Step 2/3 `apply-flow` runs share one unambiguous baseline.

## What Changes

- Update `render_manual_template()` in `skills/apply-flow/scripts/flow_config.py` to emit an explicit end-user-experience-only guidance comment block directly below the template header for both `greenfield` and `brownfield` modes, explicitly prohibiting internal implementation details (internal modules, class/function names, private helpers, code architecture, or internal file paths) unless explicitly overridden.
- Refine `GREENFIELD_SECTION_HINTS` in `skills/apply-flow/scripts/flow_config.py` so every section hint emphasizes observable user-facing workflows, commands, configuration, examples, and troubleshooting rather than internal implementation.
- Extend `skills/apply-flow/scripts/test_flow_config.py` to assert the end-user-only guidance block and section hints appear in both greenfield and brownfield `detect-docs` JSON previews and `--write-template` output.

## Capabilities

### New Capabilities

<!-- None -->

### Modified Capabilities

- `flow-config-and-user-manual`: Require `detect-docs` greenfield and brownfield starter templates to embed explicit end-user-experience-only guidance forbidding internal implementation details by default.

## Impact

- **Parent Wave:** `openspec/changes/epic-5-subagent-instructions-wave-1-flow-config-and-template/`
- **Depends on:** `epic-5-subagent-instructions-wave-1-phase-1-subagents-schema-and-cli`
- **Downstream consumers:** `epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails`
- **Target files:** `skills/apply-flow/scripts/flow_config.py`, `skills/apply-flow/scripts/test_flow_config.py`, `openspec/specs/flow-config-and-user-manual/spec.md`
