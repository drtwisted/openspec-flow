---
id: D-002
title: Deterministic roadmap storage with RE-prefixed epics and Parking Lot
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-4-flow-restructure
created_at: 2026-12-27T10:15:36Z
---

## Choice
Introduce plan-roadmap backed by zero-dependency roadmap.py managing canonical openspec/roadmap/roadmap.yaml plus auto-rendered openspec/roadmap/ROADMAP.md, using M-* milestone IDs and RE-* roadmap epic IDs (separate from OpenSpec epic-<E>-* changes), supporting planned/active/done/parked milestones (unparking into planned or active) and untouched/active/done/parked RE-* epics with strict interlink and dependency validation.

## Why
Canonical YAML plus deterministic Markdown rendering eliminates parser fragility while enabling reliable park/unpark/move/replan workflows, strict OpenSpec change interlink verification, and zero ID collision between roadmap backlog items (RE-*) and promoted OpenSpec epics (epic-<E>-*).

## Alternatives
Single hand-edited openspec/roadmap.md file; sharing E-* IDs across roadmap and OpenSpec epics.
