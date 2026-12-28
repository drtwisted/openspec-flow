---
id: D-004
title: Decompose epic-5 into two dependency-ordered waves
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-5-subagent-instructions
created_at: 2026-12-27T22:38:30Z
---

## Choice
2 waves: Wave 1 (flow_config.py schema/CLI/template) -> Wave 2 (apply-flow dispatch/manual/verifier, benchmarks & sync)

## Why
Keeps schema/CLI/template contracts settled before wiring apply-flow dispatch, Step 2/3 prompts, benchmarks, and multi-harness plugin sync without expanding into an unrequested new skill
