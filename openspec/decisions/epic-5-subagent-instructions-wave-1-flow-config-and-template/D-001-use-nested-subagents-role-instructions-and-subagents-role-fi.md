---
id: D-001
title: Use nested subagents.<role>.instructions and subagents.<role>.files YAML schema
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-5-subagent-instructions-wave-1-flow-config-and-template
created_at: 2026-12-28T09:32:59Z
---

## Choice
Nested subagents.<role>.instructions (string list) + subagents.<role>.files (path list)

## Why
Parses natively in flow_config.py's existing zero-dependency 2-space YAML parser without grammar expansion or prefix ambiguity, and maps cleanly to dotted CLI keys
