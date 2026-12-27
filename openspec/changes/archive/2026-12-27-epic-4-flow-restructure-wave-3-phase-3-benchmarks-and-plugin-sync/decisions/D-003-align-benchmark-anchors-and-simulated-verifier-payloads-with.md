---
id: D-003
title: Align benchmark anchors and simulated verifier payloads with Steps 0-5
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-4-flow-restructure-wave-3-phase-3-benchmarks-and-plugin-sync
created_at: 2026-12-27T13:42:54Z
---

## Choice
Add apply-flow:flow_config_and_user_manual anchor group (32 total), rename plan-waves split anchor to tier_3_split_step_5_sync, track Step 1+2+3 contracts and Manual: audit line in Surface 3, and rename Surface 4 gate to apply-flow:step_5_commit_plan_gate while keeping existing _APPLY_FLOW_ANCHORS IDs intact

## Why
Minimizes churn on historical baseline anchor names while enforcing every new Wave 3 flow-config/User's Manual invariant with dedicated strip tests and accurate Steps 0-5 Surface 3/4 measurements
