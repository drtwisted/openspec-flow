---
id: D-005
title: Decompose Wave 1 into two atomic phases
mode: unattended
actor: agent
stage: planning
status: active
scope: change:epic-2-model-routing-wave-1-policy-config-and-resolver
created_at: 2026-12-22T17:33:42Z
---

## Choice
Split Wave 1 into phase-1 (schema, strict YAML parser, layered merge, validate) and phase-2 (live-enum/fallback resolver, CLI subcommands, full tests and plugin validation)

## Why
Isolates parsing/validation correctness from live-enum resolution and CLI formatting so each phase is cohesive and independently testable
