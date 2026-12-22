---
id: D-002
title: Step 4 denylist protection for project openspec/model-policy.yaml
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-2-model-routing-wave-2-skill-integration-and-onboarding
created_at: 2026-12-22T18:33:48Z
---

## Choice
Treat creating or editing openspec/model-policy.yaml as a Step 4 Simple Footprint denylist item requiring explicit Commit Plan approval

## Why
Repo-level model routing policy behaves like agent/repo configuration and deserves explicit review before committing, while user-global config sits outside git
