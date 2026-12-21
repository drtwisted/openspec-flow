---
id: D-003
title: Enforce inline vs. concrete-path context boundary for Step 1 and Step 2 prompts
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-4-handoff-and-verifier-slim
created_at: 2026-12-21T09:30:07Z
---

## Choice
Pass phase name, assigned task IDs, exact disjoint file scopes, active CLI fallback notice, current [GAP-k] list, and non-disk user directives inline; reference proposal.md, design.md, specs/, tasks.md, decisions/, and parent-wave files by concrete path only without copy-pasting prose

## Why
Cuts subagent dispatch prompt overhead by ~95% (5,916 -> 286 est_tokens) with zero file-hunting turns while keeping Surface 3 contract_total_est_tokens <= +2% of baseline and preserving Step 1 item 2. **Dispatch structure
