---
id: D-001
title: Prune provably redundant unchanged-state validations and JSON status/list dumps while preserving safety boundaries
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-3-cli-and-validation-trim
created_at: 2026-12-21T09:13:49Z
---

## Choice
Keep Step 2 independent decisions.py validate --strict, Step 3/Tier decisions.py validate --all --strict, post-mutation openspec validate, and post-archive checks; replace post-add validate calls with add --validate, switch verbose openspec status/list --json to plain openspec status/list, drop per-child status --json loops and duplicate pre-sync/pre-all validates, and run openspec validate --specs --strict --report findings only after spec syncs

## Why
Eliminates 4-6 redundant CLI calls per apply-wave phase, 5-8 calls per plan-waves tier, and ~3-5.5K CLI stdout tokens per tier while preserving 100% of safety invariants and benchmark anchors
