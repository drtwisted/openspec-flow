---
id: D-004
title: Strict stdlib YAML subset with line-numbered diagnostics
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-2-model-routing-wave-1-policy-config-and-resolver
created_at: 2026-12-22T17:33:41Z
---

## Choice
Enforce strict YAML subset rejecting unknown/duplicate keys, tabs, anchors, and verifier-floor violations with file:line errors

## Why
Prevents silent typos in hand-edited policy files without introducing third-party YAML dependencies
