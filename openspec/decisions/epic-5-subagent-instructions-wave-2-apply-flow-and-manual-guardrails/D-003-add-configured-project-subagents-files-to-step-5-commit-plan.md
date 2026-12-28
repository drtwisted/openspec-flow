---
id: D-003
title: Add configured project subagents.*.files to Step 5 Commit Plan denylist
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails
created_at: 2026-12-28T14:47:12Z
---

## Choice
Exclude project files referenced in openspec/flow-config.yaml subagents.*.files from Step 5 simple auto-commit alongside openspec/flow-config.yaml and template_path

## Why
Modifying project-referenced subagent instruction playbooks changes agent behavior just like AGENTS.md, openspec/flow-config.yaml, and template_path, so it requires explicit Commit Plan approval
