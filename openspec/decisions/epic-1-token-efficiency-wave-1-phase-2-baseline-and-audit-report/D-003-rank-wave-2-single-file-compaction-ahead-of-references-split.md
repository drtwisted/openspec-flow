---
id: D-003
title: Rank Wave 2 single-file compaction ahead of references split in token-audit.md
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-1-token-efficiency-wave-1-phase-2-baseline-and-audit-report
created_at: 2026-12-16T20:05:02Z
---

## Choice
Prioritize single-file deduplication and no-reprint gate closure in Wave 2 before selective cold-path references/*.md extraction

## Why
Baseline data shows 13-17% pure intra-file/cross-skill duplication (333 shared shingles, 4.93%/6.89% intra-dup) removable with zero extra file-read round-trips, whereas references/*.md only yields net savings for cold/mutually-exclusive blocks >800 est_tokens
