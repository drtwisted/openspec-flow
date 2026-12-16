---
id: D-001
title: Use exact byte/line counts plus calibrated regex stdlib token estimator
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-1-baseline-and-benchmarks
created_at: 2026-12-16T19:37:16Z
---

## Choice
Track exact bytes, chars, and lines as primary metrics alongside a deterministic Markdown/code-aware regex est_tokens heuristic (splitting identifiers/punctuation and chunking tokens >6 chars at ceil(len/4))

## Why
Preserves 100% deterministic zero-dependency measurement while tracking punctuation-heavy Markdown, CLI flags, YAML, and long OpenSpec paths more accurately than plain chars/4
