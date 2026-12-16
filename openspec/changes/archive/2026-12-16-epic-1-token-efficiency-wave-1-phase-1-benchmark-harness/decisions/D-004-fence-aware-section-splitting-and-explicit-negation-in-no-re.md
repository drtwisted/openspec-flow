---
id: D-004
title: Fence-aware section splitting and explicit negation in no-reprint detector
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-1-token-efficiency-wave-1-phase-1-benchmark-harness
created_at: 2026-12-16T19:47:06Z
---

## Choice
Track Markdown fence state when splitting ## sections and require explicit non-echo/no-reprint negation rather than standalone already-presented phrases

## Why
Prevents Commit Plan template examples inside code blocks from creating spurious sections and prevents false passes when no-reprint rules are removed
