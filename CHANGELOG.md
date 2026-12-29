# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.4.0] - 2026-12-29

### Added

- **configure-flow:** add interactive configure-flow skill and apply-flow cross-link (5ceca48)
- **apply-flow:** inject flow-config role instructions and manual guardrails (9042823)
- **flow-config:** add end-user-only audience guidance to detect-docs templates (4eae38e)
- **flow-config:** add canonical subagent role instructions schema and CLI (29d2f8e)

### Documentation

- **openspec:** sync wave-execution-autonomy capability to main specs (f0f3bc8)
- **openspec:** sync token-footprint-benchmarking capability to main specs (94934e7)
- **openspec:** sync wave-execution-autonomy capability to main specs (d2e5186)
- **manual:** document configure-flow skill in README and User's Manual (48cabf7)
- **openspec:** sync interactive-flow-configuration capability to main specs (75d5f6b)
- **openspec:** plan epic-6-configure-flow-wave-1-configure-flow-skill (6a1d011)
- **openspec:** plan epic-6-configure-flow (d2ca9bf)
- **openspec:** sync wave-execution-autonomy capability to main specs (68749ec)
- **openspec:** sync token-footprint-benchmarking capability to main specs (1e70d67)
- **openspec:** sync wave-execution-autonomy capability to main specs (1b40539)
- **manual:** document apply-flow role instructions and end-user guardrails (3f4e145)
- **openspec:** sync subagent-role-instructions capability to main specs (90aee23)
- **openspec:** plan epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails (3f9e209)
- **openspec:** sync flow-config-and-user-manual capability to main specs (24567fe)
- **manual:** document end-user-only starter templates in flow-config guide (d9cb0e6)
- **openspec:** sync flow-config-and-user-manual capability to main specs (2acef9f)
- **manual:** adopt greenfield User's Manual layout and document flow-config (543cfda)
- **openspec:** plan epic-5-subagent-instructions-wave-1-flow-config-and-template (3f3b600)
- **openspec:** plan epic-5-subagent-instructions (f671ac6)

## [0.3.0] - 2026-12-27

### Breaking Changes

- **apply-flow:** rename apply-wave to apply-flow and support standalone changes (cda5779)

### Added

- **apply-flow:** integrate Steps 0-5 User's Manual sync and combined verification (0a02f29)
- **apply-flow:** implement zero-dependency flow_config.py CLI (3d9269b)
- **plan-roadmap:** add plan-roadmap skill and optional plan-waves roadmap hooks (8fcad61)
- **plan-roadmap:** implement zero-dependency roadmap.py CLI (88f4880)

### Documentation

- **openspec:** sync Wave 3 phase decomposition to wave-execution-autonomy spec (8855048)
- **openspec:** sync Steps 0-5 benchmark invariants to token-footprint-benchmarking spec (7aa57ed)
- **openspec:** sync Steps 0-5 User's Manual workflow to wave-execution-autonomy spec (46f3fcb)
- **openspec:** sync flow-config-and-user-manual capability to main specs (f561ce7)
- **openspec:** sync flow-lifecycle-architecture capability to main specs (0d839fe)
- **openspec:** plan epic-4-flow-restructure-wave-3-user-manual-docs (29a5e9e)
- **openspec:** sync Wave 2 phase decomposition to wave-execution-autonomy spec (c0fe493)
- **openspec:** sync plan-roadmap benchmark invariants to token-footprint-benchmarking spec (b69bb6c)
- **openspec:** sync plan-roadmap skill and plan-waves hooks to main specs (ac63eda)
- **openspec:** sync roadmap-planning-and-cli capability to main specs (e7db915)
- **openspec:** plan epic-4-flow-restructure-wave-2-plan-roadmap (803e1aa)
- **openspec:** sync Wave 1 phase decomposition to wave-execution-autonomy spec (1ba05ca)
- **openspec:** sync token-footprint-benchmarking capability to main specs (53c4d1f)
- **openspec:** sync apply-flow rename and standalone lifecycle to main specs (25e9616)
- **openspec:** plan epic-4-flow-restructure (74f7858)

## [0.2.1] - 2026-12-24

### Added

- **configure-models:** add configure-models skill and apply-wave cross-link (033c01a)
- **model-policy:** add per-field layer provenance, show --layers, and diff simulation (870a08c)
- **model-policy:** add built-in presets, sparse YAML renderer, and set/unset/reset CLI (18e5fc5)

### Documentation

- **openspec:** sync token-footprint-benchmarking capability to main specs (8cbd10e)
- **openspec:** sync wave-execution-autonomy capability to main specs (fd0dc1c)
- **plugin:** document configure-models in README and agent-plugin.json (52aa486)
- **openspec:** sync model-routing-configuration capability to main specs (3082503)
- **openspec:** plan epic-3-configure-models-wave-2-configure-models-skill (70b6ae3)
- **openspec:** sync model-policy-cli capability to main specs (974f242)
- **openspec:** sync model-policy-cli capability to main specs (b03ae8c)
- **openspec:** plan epic-3-configure-models-wave-1-policy-cli-mutations (6f92627)
- **openspec:** plan epic-3-configure-models (42c04d0)

## [0.2.0] - 2026-12-23

### Added

- **release:** add stdlib release CLI, changelog init, and releasing docs (3965c49)
- **skills:** integrate model_policy.py routing, first-run onboarding, and smart escalation (ca9a2ae)
- **model-policy:** add live-enum/fallback resolver and resolve/show CLI subcommands (4322341)
- **model-policy:** implement schema, stdlib YAML parser, layered merge, and init/validate CLI (1a65fc4)
- **skills:** add native interactive gate prompting with plain-text fallback (9acfda5)
- **apply-wave:** streamline Step 1/2 handoffs, 5-field returns, and asymmetric verifier contracts (c411783)
- **decisions:** add hybrid auto-compact output, repo-relative text, and inline --validate (51ee54d)
- **skills:** add post-alignment non-echo guardrails to all interactive gates (6badab6)
- **benchmarks:** add stdlib 4-surface token benchmark harness (e91c85a)
- **skills:** enforce epic-scoped 3-tier wave and phase naming (dfb36ab)
- **skills:** add Codex openai.yaml metadata and fix script invocation hygiene (1bfc0cd)
- **plugin:** scaffold multi-harness plugin manifests and sync tooling (19b09da)
- **skills:** add autonomous decision-tracked wave workflow skills (8e0b038)
- **decisions:** add portable zero-dependency OpenSpec decision CLI (c67b392)

### Changed

- **skills:** prune unchanged-state validations and JSON status/list dumps (a639a2d)
- **skills:** compact apply-wave and plan-waves prompts in place (c3f70cf)
- **skills:** rename skills to plan-waves and apply-wave (12fbcff)

### Documentation

- **openspec:** sync plugin-release-automation capability to main specs (58cfbe5)
- **openspec:** sync token-footprint-benchmarking model-routing invariants to main specs (e2f8806)
- **benchmarks:** refresh token baseline after Wave 2 model-routing integration (21ebf19)
- **openspec:** sync wave-execution-autonomy model-routing updates to main specs (e751374)
- **readme:** document bundled model_policy.py CLI and layered policy YAML (9489464)
- **openspec:** sync subagent-model-routing capability to main specs (93e97ba)
- **openspec:** plan epic-2-model-routing-wave-2-skill-integration-and-onboarding (5e30571)
- **openspec:** sync model-policy-cli resolver and show/resolve requirements to main specs (f99e384)
- **openspec:** sync model-policy-cli capability to main specs (6bf5545)
- **openspec:** plan epic-2-model-routing-wave-1-policy-config-and-resolver (bbc9c17)
- **openspec:** plan epic-2-model-routing (3956899)
- **openspec:** sync wave-execution-autonomy capability to main specs (0486d5e)
- **openspec:** sync token-footprint-benchmarking capability to main specs (c90f920)
- **benchmarks:** refresh final Wave 4 baseline and append full-epic Wave 1 -> Wave 4 audit (d367ac7)
- **openspec:** sync wave-execution-autonomy capability to main specs (26f30b7)
- **openspec:** sync wave-execution-autonomy capability to main specs (4f8df65)
- **benchmarks:** refresh Wave 3 token baseline and append audit results (6ab43ec)
- **openspec:** sync openspec-decision-tracking capability to main specs (78cbbb4)
- **openspec:** sync wave-execution-autonomy capability to main specs (038086e)
- **benchmarks:** refresh Wave 2 token baseline and append audit results (e71be0b)
- **openspec:** sync wave-execution-autonomy capability to main specs (93e36f0)
- **openspec:** sync workflow-token-efficiency capability to main specs (1a4f725)
- **openspec:** plan epic-1-token-efficiency-wave-4-handoff-and-verifier-slim (afab030)
- **openspec:** plan epic-1-token-efficiency-wave-3-cli-and-validation-trim (4a35440)
- **openspec:** plan epic-1-token-efficiency-wave-2-skill-prompt-compaction (5b010c7)
- **openspec:** sync token-footprint-benchmarking capability to main specs (dbdd743)
- **benchmarks:** commit Wave 1 token baseline and 4-surface audit report (1d6bd63)
- **openspec:** sync token-footprint-benchmarking capability to main specs (9ec0088)
- **openspec:** plan epic-1-token-efficiency-wave-1-baseline-and-benchmarks (42c2e4e)
- **openspec:** plan epic-1-token-efficiency (ce0e3c5)
- **openspec:** sync wave-naming-convention and wave-execution-autonomy specs (72be6bd)
- **openspec:** sync wave-execution-autonomy capability to main specs (f27c0c6)
- **skills:** eliminate duplicate Step 4 post-approval commit output (6e80e85)
- **readme:** add prerequisites and multi-harness installation instructions (705a21d)
- update README and main spec for plan-waves and apply-wave names (f630762)
- **readme:** document OpenSpec Flow skills and plugin maintenance (39bf74b)
- **openspec:** sync openspec-decision-tracking and wave-execution-autonomy specs (ed97b55)
