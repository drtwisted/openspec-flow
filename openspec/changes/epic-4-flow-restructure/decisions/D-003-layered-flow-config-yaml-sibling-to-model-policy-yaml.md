---
id: D-003
title: Layered flow-config.yaml sibling to model-policy.yaml
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-4-flow-restructure
created_at: 2026-12-27T10:15:36Z
---

## Choice
Store project and global workflow settings (starting with docs capture config under docs:) in layered flow-config.yaml (~/.config/openspec-flow/flow-config.yaml < sparse openspec/flow-config.yaml < explicit session override, defaulting to docs.capture: ask when unconfigured), managed by a sibling flow_config.py CLI and guarded by the same Commit Plan denylist rules as openspec/model-policy.yaml.

## Why
Provides a consistent multi-layer config pattern that works with or without a roadmap, supports future unification of openspec-flow settings under one config, and keeps project policy changes behind explicit Commit Plan approval.

## Alternatives
Embed docs capture setting inside roadmap.yaml; create a single-purpose docs-policy.yaml.
