---
id: D-004
title: Standardize concise 5-field Step 1 implementer return schema for single and parallel modes
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-4-handoff-and-verifier-slim
created_at: 2026-12-21T09:30:08Z
---

## Choice
Require Step 1 implementers to return Tasks, Files, Checks (cmd -> exit code), Decisions (recorded D-NNN IDs in single mode or bulleted title | choice | why tuples in parallel mode for sequential orchestrator recording), and Blockers

## Why
Keeps implementer returns to ~130-159 est_tokens while preserving parallel decisions.py concurrency hygiene and full orchestrator visibility
