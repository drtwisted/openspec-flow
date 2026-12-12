---
id: D-002
title: Use schema-independent multi-scope Markdown decision storage
mode: attended
actor: joint
stage: planning
status: active
scope: change:autonomous-wave-execution-and-decision-tracking
created_at: 2026-12-12T07:37:51Z
tags: storage, openspec
---

## Choice
Store one flat-frontmatter Markdown file per decision (D-NNN-<slug>.md) plus atomic INDEX.md across openspec/changes/<change>/decisions/, openspec/decisions/<change>/, _sessions/<id>/, and _general/

## Why
Mirrors OpenSpec change-to-durable lifecycle while staying 100% insulated from OpenSpec schema internals, avoiding merge conflicts, and supporting outside-of-change sessions and post-archive Step 4 commits

## Alternatives
Single repo-wide decision file or custom OpenSpec schema artifact

## Impact
decisions.py handles root discovery, scope fallback, session promotion, pre-sync strict validation, and idempotent archive syncing
