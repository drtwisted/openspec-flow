---
id: D-001
title: Clean rename and generalization of apply-wave to apply-flow
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-4-flow-restructure
created_at: 2026-12-27T10:15:35Z
---

## Choice
Cleanly rename skills/apply-wave/ to skills/apply-flow/ without keeping a deprecated apply-wave alias, generalizing the workflow to execute both wave phases and standalone OpenSpec changes while relocating bundled scripts under skills/apply-flow/scripts/.

## Why
apply-wave is already used as a general apply workflow; apply-flow ties to the plugin brand, stays distinct from plain apply and openspec-apply-change across flat-namespace harnesses, and avoids duplicate skill-discovery token bloat.

## Alternatives
Rename to plain apply; keep a deprecated apply-wave compatibility shim.
