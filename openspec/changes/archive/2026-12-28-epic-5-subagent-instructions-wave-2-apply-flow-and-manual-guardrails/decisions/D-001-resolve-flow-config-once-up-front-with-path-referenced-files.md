---
id: D-001
title: Resolve flow-config once up front with path-referenced files and gate precedence
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails
created_at: 2026-12-28T14:47:12Z
---

## Choice
Resolve flow_config.py once before Step 1 via resolve --json, pass inline instructions concisely and files by resolved_path only, omit when empty, and enforce explicit gate precedence

## Why
Fails fast on broken YAML or missing files in one subprocess call, reuses docs and subagents payloads across Steps 1-3, preserves path-referenced context boundaries, and prevents custom instructions from weakening mandatory apply-flow gates
