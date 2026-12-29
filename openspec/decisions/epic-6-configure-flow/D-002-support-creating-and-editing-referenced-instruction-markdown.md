---
id: D-002
title: Support creating and editing referenced instruction Markdown files
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-6-configure-flow
created_at: 2026-12-28T18:06:17Z
---

## Choice
Allow creating/editing referenced Markdown playbook files (subagents.*.files) with preview + explicit confirmation

## Why
flow_config.py validate --strict and resolve require referenced instruction files to exist; supporting previewed creation/editing within safe path boundaries enables end-to-end configuration in one session while leaving project files uncommitted by default.
