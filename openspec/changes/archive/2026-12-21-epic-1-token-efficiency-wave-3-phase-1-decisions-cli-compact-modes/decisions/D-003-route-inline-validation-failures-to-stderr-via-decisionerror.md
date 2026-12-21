---
id: D-003
title: Route inline validation failures to stderr via DecisionError
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-1-token-efficiency-wave-3-phase-1-decisions-cli-compact-modes
created_at: 2026-12-21T09:59:09Z
---

## Choice
Raise DecisionError with full violation list on add --validate and summary --validate failures

## Why
Matches promote/sync pre-validation semantics and avoids corrupting redirected summary --markdown or --json stdout on failure
