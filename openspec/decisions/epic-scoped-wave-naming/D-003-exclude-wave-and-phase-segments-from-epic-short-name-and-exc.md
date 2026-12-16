---
id: D-003
title: Exclude wave- and phase- segments from epic short-name and exclude phase dirs during parent lookup
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-scoped-wave-naming
created_at: 2026-12-16T18:22:13Z
---

## Choice
Forbid wave- and phase- segments in epic <short-name> in plan-waves and explicitly exclude *-phase-* directories when matching <wave-prefix>-<wave-slug> in apply-wave Step 0

## Why
Prevents delimiter collisions on -wave-<W>- / -phase-<P>- and prevents apply-wave Step 0 from matching sibling phase directories as the parent wave
