---
id: D-003
title: Partial-layer validation and flush block-list support in YAML parser
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-2-model-routing-wave-1-phase-1-schema-parser-and-merge
created_at: 2026-12-22T17:39:45Z
---

## Choice
Reject empty policy files and empty mapping blocks in validate_policy_layer while keeping version optional in partial override layers, and accept both +2-indented and flush block lists under empty list keys

## Why
Allows concise 4-line project overrides without duplicating version while catching accidental blank files/sections and supporting standard YAML list indentation styles
