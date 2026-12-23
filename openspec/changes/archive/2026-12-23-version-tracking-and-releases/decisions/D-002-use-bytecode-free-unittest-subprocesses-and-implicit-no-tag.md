---
id: D-002
title: Use bytecode-free unittest subprocesses and implicit no-tag on no-commit in release.py
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:version-tracking-and-releases
created_at: 2026-12-23T21:22:25Z
---

## Choice
Invoke unittest discovery with python3 -B, treat --no-commit as implying --no-tag, and write CI release notes to RUNNER_TEMP

## Why
Prevents __pycache__ pollution during release gate checks, ensures tags never point to uncommitted version bumps, and prevents release-notes.md from being uploaded as a release asset
