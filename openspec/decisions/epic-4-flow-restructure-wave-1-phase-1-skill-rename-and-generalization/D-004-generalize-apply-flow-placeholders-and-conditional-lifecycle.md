---
id: D-004
title: Generalize apply-flow placeholders and conditional lifecycle clauses
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-4-flow-restructure-wave-1-phase-1-skill-rename-and-generalization
created_at: 2026-12-27T10:40:52Z
---

## Choice
Rename <phase> placeholders to <change> in skills/apply-flow/SKILL.md and express parent-wave lookup, settled-parent auto-proceed, Step 3 ticking/archiving, and Step 4 chaining as explicit wave-phase-only clauses while keeping standalone isPlanningComplete:false hard-stopped in openspec-explore.

## Why
Preserves every Effectiveness-First structural anchor and all 5/5 interactive gate non-echo rules with minimal byte delta while eliminating phase-only wording on standalone OpenSpec changes.
