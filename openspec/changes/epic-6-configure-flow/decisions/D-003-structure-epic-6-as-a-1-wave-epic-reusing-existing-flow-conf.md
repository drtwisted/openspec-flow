---
id: D-003
title: Structure Epic 6 as a 1-wave epic reusing existing flow_config.py CLI
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-6-configure-flow
created_at: 2026-12-28T18:06:18Z
---

## Choice
1 wave (epic-6-configure-flow-wave-1-configure-flow-skill) reusing existing flow_config.py CLI as-is

## Why
flow_config.py already provides show --layers, resolve --role, init, set (--append/--remove), unset, reset, --dry-run, validate --strict, and detect-docs, eliminating the need for a separate CLI expansion wave.
