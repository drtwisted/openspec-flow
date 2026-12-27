---
id: D-002
title: Require force and reason to park active items and strict-error on parked dependencies
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-4-flow-restructure-wave-2-plan-roadmap
created_at: 2026-12-27T11:05:10Z
---

## Choice
Refuse parking active milestones (or milestones containing active RE-* epics) and active RE-* epics unless --force and --reason are provided; treat depends_on pointing to a parked item as a validate --strict error and a non-strict warning.

## Why
Prevents accidental stranding of in-flight OpenSpec changes and catches broken dependency chains under strict validation while allowing deliberate forced pauses with explicit rationale.
