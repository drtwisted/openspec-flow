---
id: D-004
title: Support optional repeatable --transcript input for JSONL and text/Markdown logs
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-1-baseline-and-benchmarks
created_at: 2026-12-16T19:37:17Z
---

## Choice
Accept optional repeatable --transcript <path> arguments parsing turn counts, openspec/decisions.py CLI call counts, and est_tokens into an optional transcripts report section while remaining 100% deterministic repo-local when omitted

## Why
Enables optional real-session validation without making private external transcripts a prerequisite for deterministic runs
