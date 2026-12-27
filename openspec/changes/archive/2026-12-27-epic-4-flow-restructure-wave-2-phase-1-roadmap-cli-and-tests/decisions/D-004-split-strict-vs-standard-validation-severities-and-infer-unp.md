---
id: D-004
title: Split strict vs standard validation severities and infer unpark status
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-4-flow-restructure-wave-2-phase-1-roadmap-cli-and-tests
created_at: 2026-12-27T11:20:20Z
---

## Choice
Emit warnings in standard validate and errors in validate --strict for parked dependencies, broken live OpenSpec interlinks, and stale/missing ROADMAP.md; restore force-parked linked epics to active (promoting planned target milestones) and unlinked epics to untouched on epic unpark.

## Why
Keeps non-strict workflows and pre-write in-memory validation ergonomic when OpenSpec changes are scaffolded in separate steps, while enforcing all invariants under validate --strict and preserving active/change status consistency.
