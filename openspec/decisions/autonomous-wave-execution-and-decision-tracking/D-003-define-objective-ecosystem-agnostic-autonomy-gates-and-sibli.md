---
id: D-003
title: Define objective ecosystem-agnostic autonomy gates and sibling skill sync
mode: attended
actor: joint
stage: planning
status: active
scope: change:autonomous-wave-execution-and-decision-tracking
created_at: 2026-12-12T07:37:52Z
tags: autonomy, workflow
---

## Choice
Allow unattended progression on settled Step 0 planning, unambiguous Pre-Step 1 Hybrid dispatch, unreadable openspec-* skill CLI fallback, and simple local-only Step 4 commits while hard-stopping on ambiguity, broken CLI, or non-simple paths (manifests/lockfiles, CI, packaging, agent/repo config, non-archive deletions, dirty trees)

## Why
Eliminates repetitive routine pauses without sacrificing guardrails against scope drift, risky infra/config mutations, or silent assumptions, while keeping planning-epic-waves synchronized

## Alternatives
Unconditional human confirmation at every gate or unrestricted autonomous commits

## Impact
Every gate decision is audited via decisions.py validate --strict in Step 2 and surfaced in Step 4 unattended digests
