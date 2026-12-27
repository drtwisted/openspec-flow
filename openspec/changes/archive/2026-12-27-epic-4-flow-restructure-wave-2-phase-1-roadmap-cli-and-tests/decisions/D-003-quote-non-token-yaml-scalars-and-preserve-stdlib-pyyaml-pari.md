---
id: D-003
title: Quote non-token YAML scalars and preserve stdlib/PyYAML parity
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-4-flow-restructure-wave-2-phase-1-roadmap-cli-and-tests
created_at: 2026-12-27T11:20:19Z
---

## Choice
Quote strings in roadmap.yaml unless they match plain safe tokens (^[A-Za-z0-9_-]+$) and are not YAML reserved keywords or integers; support both inline and block lists in the stdlib parser.

## Why
Prevents implicit YAML type coercion (e.g. ISO-8601 timestamps or boolean/null-like strings) while keeping canonical roadmap.yaml clean, human-readable, and deterministic across round-trips.
