---
id: D-004
title: Add composable add --validate, summary --validate, and --active-only helpers; reject JSON-stdin batch add
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-3-cli-and-validation-trim
created_at: 2026-12-21T09:13:50Z
---

## Choice
Implement in-process strict post-write validation via add --validate (~1.9ms), pre-render strict validation via summary --validate, and --active-only shorthand on list/summary; defer batch JSON-stdin multi-decision add

## Why
Eliminates 3-4 separate validation subprocess round-trips per lifecycle with ~33 LOC of composable opt-in flags while avoiding YAGNI complexity or delayed gate recording
