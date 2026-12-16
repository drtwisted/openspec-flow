---
id: D-006
title: Decompose Wave 2 into 2 atomic phases
mode: attended
actor: joint
stage: planning
status: active
scope: change:epic-1-token-efficiency-wave-2-skill-prompt-compaction
created_at: 2026-12-16T20:22:12Z
---

## Choice
Split Wave 2 into epic-1-token-efficiency-wave-2-phase-1-skill-prompt-compaction (single-file deduplication of both skills keeping sibling sync atomic) and epic-1-token-efficiency-wave-2-phase-2-gate-non-echo-and-baseline-refresh (close 3 uncovered gate no-reprint rules, harden benchmark anchors/tests, update wave-execution-autonomy spec, and refresh baseline/audit)

## Why
Keeps sibling skill synchronization atomic and preserves green Wave 1 test_token_benchmark.py assertions through Phase 1 before closing remaining gate non-echo rules and refreshing the baseline in Phase 2
