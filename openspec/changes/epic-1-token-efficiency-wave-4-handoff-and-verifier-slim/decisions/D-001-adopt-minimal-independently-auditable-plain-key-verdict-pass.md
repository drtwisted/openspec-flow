---
id: D-001
title: Adopt minimal independently auditable plain-key VERDICT: PASS verifier schema
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-4-handoff-and-verifier-slim
created_at: 2026-12-21T09:30:07Z
---

## Choice
Require plain Key: lines enumerating explicit task IDs, requirement counts, workspace cleanliness, decisions.py validate --strict exit code + completeness, freshly executed checks with exit codes, Gaps: None, and VERDICT: PASS without multi-column Markdown tables or raw stdout

## Why
Cuts simulated PASS tokens by 45.5% (255 -> 139) and realistic 5-task/10-task PASS reports by ~72% (~10x lower per-task slope) while keeping every verification invariant explicitly auditable
