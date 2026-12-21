---
id: D-004
title: Evaluate auto-compact threshold on pre-limit filtered count
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-1-token-efficiency-wave-3-phase-1-decisions-cli-compact-modes
created_at: 2026-12-21T09:59:11Z
---

## Choice
Trigger AUTO_COMPACT_THRESHOLD > 10 from len(filtered) before applying --limit K slicing

## Why
Keeps compact vs full formatting consistent with total matching scope size N regardless of pagination limit
