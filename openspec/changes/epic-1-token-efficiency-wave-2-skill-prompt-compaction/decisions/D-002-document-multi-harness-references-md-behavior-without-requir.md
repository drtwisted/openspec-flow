---
id: D-002
title: Document multi-harness references/*.md behavior without requiring split
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-2-skill-prompt-compaction
created_at: 2026-12-16T20:22:11Z
---

## Choice
Confirm sync_plugin.py, package_codex.py, and validate_plugin.py preserve skills/<name>/references/*.md, while noting none of the 4 harnesses auto-inject references and keeping Wave 2 single-file

## Why
Grounds the Wave 2 references/ decision in verified plugin packaging behavior across Claude Code, OpenCode, Codex, and Antigravity
