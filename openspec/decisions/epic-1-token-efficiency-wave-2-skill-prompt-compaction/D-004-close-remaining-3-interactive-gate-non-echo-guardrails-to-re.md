---
id: D-004
title: Close remaining 3 interactive gate non-echo guardrails to reach 5/5 coverage
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-2-skill-prompt-compaction
created_at: 2026-12-16T20:22:12Z
---

## Choice
Add concise post-alignment/post-confirmation no-reprint guardrails to apply-wave Step 0 Explore-First Gate, apply-wave Pre-Step 1 Execution Plan Gate, and plan-waves Tier 1/2 Explore-First Gate (updating test_token_benchmark.py L189 from 3 to 0)

## Why
Eliminates cross-turn option-table and plan re-echoing across all 5 interactive stop/approval gates while preserving brief delta notes when the user requests adjustments
