---
id: D-004
title: Anchor plan-waves Commit Plan approval line and preserve Phase 1 gate parity
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-1-token-efficiency-wave-2-phase-1-skill-prompt-compaction
created_at: 2026-12-21T09:39:46Z
---

## Choice
Reword Commit Plan approval rule to start with 'Never run `git commit` (or `git add`) until the user explicitly approves' and keep Step 0, Pre-Step 1, and Explore-First Gate free of no-reprint phrasing

## Why
Satisfies commit_plan_approval_and_no_reprint directly inside the Commit Plan section while keeping Wave 1 test_token_benchmark.py gates_without_no_reprint_rule == 3 green ahead of Phase 2
