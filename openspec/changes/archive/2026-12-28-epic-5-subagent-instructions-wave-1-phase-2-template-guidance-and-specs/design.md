# Design

## Context

Phase 2 implements the end-user-experience-only starter template guidance settled in parent wave `openspec/changes/epic-5-subagent-instructions-wave-1-flow-config-and-template/design.md` inside `skills/apply-flow/scripts/flow_config.py` and `skills/apply-flow/scripts/test_flow_config.py`.

## Goals / Non-Goals

**Goals:**
- Update `render_manual_template()` in `skills/apply-flow/scripts/flow_config.py` to include an explicit end-user-experience-only audience guidance comment directly below the template header for both `greenfield` and `brownfield` modes.
- Refine `GREENFIELD_SECTION_HINTS` (and the default fallback hint for brownfield headings) in `skills/apply-flow/scripts/flow_config.py` so every section hint stays strictly end-user-facing without referencing internal implementation details.
- Verify the rendered guidance block and section hints via unit and CLI subprocess tests (`detect-docs --json` and `detect-docs --write-template`) in `skills/apply-flow/scripts/test_flow_config.py`.

**Non-Goals:**
- Modifying `subagents:` schema/CLI logic completed in Phase 1.
- Editing `skills/apply-flow/SKILL.md`, `README.md`, or benchmarks (handled in Wave 2).

## Decisions

### 1. Explicit End-User-Only Audience Comment in `render_manual_template()`
Emit the following deterministic header block in both `greenfield` and `brownfield` modes:

```markdown
# <Topic Title>

<!-- User's Manual topic template (<mode>) -->
<!-- Audience: End-user experience only. Document user-facing workflows, commands, configuration, examples, and troubleshooting. Do NOT include internal implementation details (internal modules, class/function names, private helpers, code architecture, or internal file paths) unless explicitly overridden. -->
```

### 2. End-User-Focused Section Hints
Keep `GREENFIELD_SECTION_HINTS` concise and strictly focused on observable user experience:
- `Overview`: Summarize what this feature lets end users accomplish and when to use it (no internal implementation details).
- `Usage`: Document user-facing commands, workflows, and expected outcomes.
- `Configuration`: List user-facing flags, config keys, defaults, and overrides.
- `Examples`: Provide concrete, copy-pasteable end-to-end user examples.
- `Troubleshooting`: Document common user-facing errors, diagnostics, and recovery steps.
- `See Also`: Link related User's Manual topics and end-user reference guides.
And keep the brownfield fallback hint end-user-focused (`Document user-facing <heading> details for this topic (no internal implementation details).`).

## Risks / Trade-offs

- **Existing template tests:** Check existing assertions in `test_flow_config.py` for `detect-docs` so new guidance comments remain additive and compatible with all existing heading/mode assertions.
