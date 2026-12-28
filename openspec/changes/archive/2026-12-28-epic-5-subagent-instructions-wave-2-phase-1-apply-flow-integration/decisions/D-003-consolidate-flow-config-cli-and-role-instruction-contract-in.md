---
id: D-003
title: Consolidate FLOW_CONFIG_CLI and role-instruction contract in top-level Flow Config Policy section
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-5-subagent-instructions-wave-2-phase-1-apply-flow-integration
created_at: 2026-12-28T15:02:11Z
---

## Choice
Add a concise ## Flow Config Policy section between ## Model Tier Policy and ## OpenSpec Sub-Skill & Availability Policy, then reference it from Steps 1-3

## Why
Groups FLOW_CONFIG_CLI, up-front resolve --json, HARD STOP, and the role-instruction injection contract once with zero duplication while avoiding bloat inside Surface 3 Step 1-3 and Surface 4 pre_step_1_execution_plan_gate slices
