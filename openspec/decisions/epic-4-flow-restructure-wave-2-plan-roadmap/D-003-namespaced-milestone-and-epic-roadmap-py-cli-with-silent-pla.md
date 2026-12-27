---
id: D-003
title: Namespaced milestone and epic roadmap.py CLI with silent plan-waves no-op
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-4-flow-restructure-wave-2-plan-roadmap
created_at: 2026-12-27T11:05:10Z
---

## Choice
Expose namespaced milestone (add, update, status, park, unpark) and epic (add, update, move, park, unpark, link, complete) subcommands alongside init, show, parking-lot (with --history), render, and validate --strict; make plan-waves roadmap hooks silently no-op when openspec/roadmap/roadmap.yaml is absent.

## Why
Provides clear, symmetric CLI ergonomics aligned with decisions.py and model_policy.py while keeping plan-waves zero-friction for repositories without a roadmap.
