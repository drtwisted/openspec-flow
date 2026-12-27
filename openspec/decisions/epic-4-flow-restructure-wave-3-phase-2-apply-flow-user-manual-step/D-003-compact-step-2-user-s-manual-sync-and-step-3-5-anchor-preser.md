---
id: D-003
title: Compact Step 2 User's Manual Sync and Step 3/5 anchor preservation
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-4-flow-restructure-wave-3-phase-2-apply-flow-user-manual-step
created_at: 2026-12-27T13:11:11Z
---

## Choice
Trigger first-run template adoption when openspec/flow-config.yaml or configured template_path is missing, delegate all YAML/discovery logic to flow_config.py, and keep every existing token_benchmark anchor phrasing verbatim modulo Step 2/3/4 -> Step 3/4/5 renumbering.

## Why
Handles both greenfield and brownfield repos with or without a global flow-config.yaml, minimizes Surface 1 token growth, and leaves only the expected Step 4->5 anchor update in plan-waves for Phase 3.
