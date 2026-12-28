---
id: D-003
title: Enforce end-user-only User's Manual default across writer, template, and verifier
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-5-subagent-instructions
created_at: 2026-12-27T22:38:30Z
---

## Choice
All 3 touchpoints: Step 2 writer prompt + starter template + Step 3 verifier flags leaked internals as [GAP-k] (overridable via doc_writer/template)

## Why
Prevents internal implementation details (private functions, architecture internals, internal file paths) from leaking into end-user manuals by default while allowing explicit project overrides
