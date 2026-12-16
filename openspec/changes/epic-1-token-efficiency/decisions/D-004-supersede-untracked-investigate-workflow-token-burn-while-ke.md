---
id: D-004
title: Supersede untracked investigate-workflow-token-burn while keeping it untouched
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-1-token-efficiency
created_at: 2026-12-16T19:03:52Z
---

## Choice
Treat epic-1-token-efficiency as superseding openspec/changes/investigate-workflow-token-burn/ while leaving the pre-existing untracked directory untouched and excluded from Tier 1 commits

## Why
Preserves dirty-tree isolation required by plan-waves without deleting or staging pre-existing untracked user files

## Alternatives
Delete or commit investigate-workflow-token-burn alongside epic-1
