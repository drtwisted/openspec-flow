---
id: D-003
title: Use concise repo-relative paths in non-JSON mutation outputs while keeping validate and --json unchanged
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-3-cli-and-validation-trim
created_at: 2026-12-21T09:13:49Z
---

## Choice
Emit repo-relative paths in default text output for add, update, delete, promote (1-line summary), and sync (1-line summary), keeping validate output untouched and preserving full absolute file paths in --json

## Why
Cuts promote (-72.9%) and sync (-44.2%) stdout overhead without breaking any existing --json callers or test_decisions.py assertions, and never truncates validate failure diagnostics per D-005
