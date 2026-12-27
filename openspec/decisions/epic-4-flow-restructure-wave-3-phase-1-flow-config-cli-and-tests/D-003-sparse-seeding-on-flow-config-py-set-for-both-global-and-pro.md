---
id: D-003
title: Sparse seeding on flow_config.py set for both global and project scopes
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-4-flow-restructure-wave-3-phase-1-flow-config-cli-and-tests
created_at: 2026-12-27T13:04:16Z
---

## Choice
Initialize missing global or project flow-config.yaml with only version: 1 and the explicitly set docs.<key> on set, rather than materializing all 6 defaults into global.

## Why
Preserves accurate per-field provenance (default vs. global vs. project) in show --layers --json when users configure only a subset of global overrides.
