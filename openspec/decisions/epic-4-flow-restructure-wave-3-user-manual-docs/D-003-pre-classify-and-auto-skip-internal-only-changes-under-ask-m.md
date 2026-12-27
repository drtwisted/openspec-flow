---
id: D-003
title: Pre-classify and auto-skip internal-only changes under ask mode
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-4-flow-restructure-wave-3-user-manual-docs
created_at: 2026-12-27T12:08:37Z
---

## Choice
Under docs.capture: ask with exclude_internal: true, pre-classify the diff and auto-skip internal-only changes (recording an unattended rationale sanity-checked by Step 3 verifier), prompting only on user-facing or ambiguous changes; record explicit session overrides as attended/human.

## Why
Eliminates prompt fatigue on internal refactors, tests, and benchmarks while keeping Step 3 verifier guardrails against missed user-facing documentation.
