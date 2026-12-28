---
id: D-002
title: Enforce layer-appropriate file path safety and strict missing-file checks
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-5-subagent-instructions-wave-1-flow-config-and-template
created_at: 2026-12-28T09:33:00Z
---

## Choice
Project: repo-relative; Global: relative to global config dir or ~/... (no ..); missing files fail validate --strict & resolve

## Why
Prevents path traversal in both scopes while allowing ergonomic global instruction files under ~/.config/openspec-flow or home, and catches broken or deleted playbooks immediately
