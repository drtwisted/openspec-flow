---
id: D-003
title: Triage Rationalizations and Red Flags to high-signal anti-drift items and fix L190 anchor coupling
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-2-skill-prompt-compaction
created_at: 2026-12-16T20:22:12Z
---

## Choice
Trim apply-wave Rationalizations (15->7-8) and Red Flags (7->5-6) and plan-waves Rationalizations (12->6) and Red Flags (9->5-6), keeping anti-urgency/anti-shortcut rules while fixing plan-waves L299 wording and token_benchmark.py L190 regex so commit_plan_approval_and_no_reprint anchors to the Commit Plan step

## Why
Cuts ~1,460-1,640 est_tokens of verbatim step restatements while retaining real anti-drift enforcement and eliminating fragile reliance on Rationalizations L319
