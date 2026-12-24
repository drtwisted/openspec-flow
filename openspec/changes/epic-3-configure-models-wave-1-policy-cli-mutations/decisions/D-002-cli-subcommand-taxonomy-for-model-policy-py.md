---
id: D-002
title: CLI subcommand taxonomy for model_policy.py
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-3-configure-models-wave-1-policy-cli-mutations
created_at: 2026-12-24T07:45:58Z
---

## Choice
Expose presets, init --preset, set, unset, reset (all mutation commands supporting --dry-run), show --layers, and diff while preserving backward compatibility for init, show, resolve, and validate

## Why
Provides a cohesive, discoverable CLI surface for both humans and the upcoming configure-models skill without breaking existing invocations.
