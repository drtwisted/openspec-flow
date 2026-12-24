---
id: D-004
title: Key-path grammar and list mutation semantics
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-3-configure-models-wave-1-policy-cli-mutations
created_at: 2026-12-24T07:45:59Z
---

## Choice
Support dotted leaf paths (bands.<band>.prefer|fallback|requires_confirmation, retry_escalation.<field>, exclude_patterns) with replace default plus --append/--remove for list fields, and support both leaf and section-level unset (e.g., bands.<band>, retry_escalation, exclude_patterns)

## Why
Makes single-field tuning, list edits, and whole-band override clearing ergonomic and deterministic without hand-editing YAML.
