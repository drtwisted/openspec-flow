---
id: D-001
title: Stay single-file for apply-wave and plan-waves skills in Wave 2
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-2-skill-prompt-compaction
created_at: 2026-12-16T20:22:11Z
---

## Choice
Compact skills/apply-wave/SKILL.md and skills/plan-waves/SKILL.md in place without extracting references/*.md files

## Why
Single-file deduplication removes ~23-29% (~4.7-5.8K est_tokens) with zero added file-read round-trips, avoids runtime <skill-dir> resolution fragility across all 4 harnesses, and keeps all structural safety anchors inline per Effectiveness-First Guardrail D-005
