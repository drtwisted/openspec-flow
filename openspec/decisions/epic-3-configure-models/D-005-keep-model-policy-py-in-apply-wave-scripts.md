---
id: D-005
title: Keep model_policy.py in apply-wave/scripts
mode: unattended
actor: agent
stage: planning
status: active
scope: change:epic-3-configure-models
created_at: 2026-12-24T07:35:37Z
---

## Choice
Extend skills/apply-wave/scripts/model_policy.py in place and invoke it from skills/configure-models/SKILL.md via sibling skill discovery

## Why
Matches the established plan-waves -> apply-wave/scripts/decisions.py sibling convention and preserves full backward compatibility for existing CLI paths and specs.
