---
id: D-003
title: Extend flow_config.py resolve and set/unset for subagent instructions
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-5-subagent-instructions-wave-1-flow-config-and-template
created_at: 2026-12-28T09:33:00Z
---

## Choice
Extend resolve with optional --role <role> (default returns docs + all roles) and set with --append/--remove mirroring model_policy.py

## Why
Maintains CLI parity with model_policy.py while letting apply-flow resolve either all roles at once or one target role cleanly
