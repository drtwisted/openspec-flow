---
id: D-003
title: Compact plan-roadmap SKILL.md delegating mechanics to roadmap.py
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-4-flow-restructure-wave-2-phase-2-skill-and-plan-waves-integration
created_at: 2026-12-27T11:26:11Z
---

## Choice
Author concise single-file skills/plan-roadmap/SKILL.md (~118 lines) + agents/openai.yaml mirroring configure-models style, delegating YAML/Markdown/validation to roadmap.py and strategic decisions to decisions.py --general.

## Why
Keeps Surface 1 token overhead minimal while making every Tier 0 safety gate, hard stop, active-item --force --reason guard, and non-echo rule explicit.
