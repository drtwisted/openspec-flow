---
id: D-003
title: Tighten Step 0/1 conditional validation prose to stay below +2% warn threshold
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-1-token-efficiency-wave-3-phase-2-validation-churn-trim-and-baseline-refresh
created_at: 2026-12-21T10:06:55Z
---

## Choice
Keep Step 0/1 add --validate and conditional openspec validate wording concise in skills/apply-wave/SKILL.md

## Why
Initial verbose Step 1 phrasing raised surface_3_subagents by +2.70% (exceeding +2% warn); tightening prose kept surface_3 at +0.35% (1448 vs 1443 est_tokens) and status=pass against Wave 2 baseline while preserving all 14 anchors
