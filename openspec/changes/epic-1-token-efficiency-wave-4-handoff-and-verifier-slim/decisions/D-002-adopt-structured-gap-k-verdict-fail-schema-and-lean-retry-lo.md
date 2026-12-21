---
id: D-002
title: Adopt structured [GAP-k] VERDICT: FAIL schema and lean retry-loop context hygiene
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-4-handoff-and-verifier-slim
created_at: 2026-12-21T09:30:07Z
---

## Choice
Drop redundant PASS-row tables on VERDICT: FAIL, emit pipe-delimited [GAP-k] items (task/req | file:line | expected vs observed | minimal fix hint | verify cmd), pass only attempt count + current [GAP-k] items + file paths to fix subagents, and keep fresh independent full-suite re-verification mandatory

## Why
Maximizes first-pass fix accuracy (preventing extra retries and escalation) while cutting FAIL payload size by 3.3% (333 -> 322) and eliminating bloated multi-attempt log accumulation
