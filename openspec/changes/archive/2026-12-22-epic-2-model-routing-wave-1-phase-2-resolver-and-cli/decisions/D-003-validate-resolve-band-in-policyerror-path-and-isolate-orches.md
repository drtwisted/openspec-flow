---
id: D-003
title: Validate resolve --band in PolicyError path and isolate orchestrator exclude matching
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-2-model-routing-wave-1-phase-2-resolver-and-cli
created_at: 2026-12-22T17:55:32Z
---

## Choice
Validate --band in resolve_band() via PolicyError and detect orchestrator exclude regexes against 'Orchestrator' rather than sample tier strings

## Why
Ensures invalid --band emits structured JSON error output with exit 1 under --json and prevents non-orchestrator exclusions like 'Neon' from being bypassed by --allow-orchestrator
