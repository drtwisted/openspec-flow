---
id: D-005
title: Decompose Wave 3 into 2 atomic phases with Phase 1 cleanly decoupled from SKILL.md
mode: attended
actor: joint
stage: planning
status: active
scope: change:epic-1-token-efficiency-wave-3-cli-and-validation-trim
created_at: 2026-12-21T09:13:50Z
---

## Choice
Split Wave 3 into epic-1-token-efficiency-wave-3-phase-1-decisions-cli-compact-modes (decisions.py + test_decisions.py + openspec-decision-tracking spec, zero SKILL.md edits) and epic-1-token-efficiency-wave-3-phase-2-validation-churn-trim-and-baseline-refresh (SKILL.md validation trims + wave-execution-autonomy spec + baseline/audit refresh)

## Why
Decouples zero-conflict CLI enhancements (parallelizable with Wave 2) from SKILL.md and token-baseline.json updates that coordinate cleanly after Wave 2
