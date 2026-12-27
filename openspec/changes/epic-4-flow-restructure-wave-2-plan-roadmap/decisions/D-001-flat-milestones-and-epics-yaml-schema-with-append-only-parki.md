---
id: D-001
title: Flat milestones and epics YAML schema with append-only parking_log
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-4-flow-restructure-wave-2-plan-roadmap
created_at: 2026-12-27T11:05:10Z
---

## Choice
Use flat top-level milestones and epics lists in openspec/roadmap/roadmap.yaml (version: 1) with milestone FK, inline provenance fields (from_milestone, parked_reason, parked_at), and an append-only parking_log list recording park and unpark events.

## Why
Keeps zero-dependency stdlib YAML parsing shallow and reliable, makes atomic move/park/unpark mutations clean, and preserves full Parking Lot history even after items are unparked.
