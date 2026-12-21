---
id: D-002
title: Adopt hybrid auto-compact (N > 10) summary and deduplicated single-scope list formatting in decisions.py
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-3-cli-and-validation-trim
created_at: 2026-12-21T09:13:49Z
---

## Choice
Render summary --markdown as a tight 1-line bullet retaining full choice and rationale for N <= 10, auto-switch to compact 1-line bullets (ID, stage, title, choice + --full hint) when N > 10, add --compact/--full/--limit flags, and deduplicate single-scope list headers into compact pipe rows with --compact/--limit

## Why
Cuts Surface 2 synthetic decisions.py output by ~49% (9,241 -> ~4,709 est_tokens) while preserving Step 4 human readability for typical phases (N <= 10), strict byte monotonicity for N=5/20/50 tests, and 100% backward-compatible --json output
