---
id: D-002
title: Per-field layered merge semantics
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-2-model-routing-wave-1-policy-config-and-resolver
created_at: 2026-12-22T17:33:41Z
---

## Choice
Merge built-in defaults < global (~/.config/openspec-flow/model-policy.yaml) < project (openspec/model-policy.yaml) per field within bands

## Why
Allows concise project overrides such as changing one prefer list or requires_confirmation flag without duplicating entire band blocks
