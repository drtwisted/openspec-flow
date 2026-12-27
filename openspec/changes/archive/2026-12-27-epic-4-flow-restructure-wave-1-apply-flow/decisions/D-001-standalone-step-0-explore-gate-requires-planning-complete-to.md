---
id: D-001
title: Standalone Step 0 Explore Gate requires planning complete to auto-proceed
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-4-flow-restructure-wave-1-apply-flow
created_at: 2026-12-27T10:22:32Z
---

## Choice
For standalone OpenSpec changes with no parent wave, apply-flow Step 0 auto-proceeds only when isPlanningComplete is true and always HARD STOPs into interactive openspec-explore when isPlanningComplete is false.

## Why
Without a parent wave design.md and specs/ settling upstream contracts, an incomplete standalone change must pass through interactive exploration before authoring planning artifacts.
