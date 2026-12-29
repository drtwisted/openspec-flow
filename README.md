# OpenSpec Flow

Autonomous OpenSpec product roadmap, epic/wave planning, and decision-tracked change and phase execution skills, packaged as a portable multi-harness agent plugin.

- **Targets:** `claude-code`, `opencode` (V1/V2), `codex`, `antigravity`
- **Capabilities:** `skills`

## Included Skills

- **`plan-roadmap`** ([skills/plan-roadmap/SKILL.md](skills/plan-roadmap/SKILL.md)): Tier 0 product roadmap planning and conversational replanning backed by canonical `openspec/roadmap/roadmap.yaml`, deterministically rendered `ROADMAP.md`, Parking Lot history (`--force --reason` active-item guards), and bundled zero-dependency Python 3 CLI (`python3 skills/plan-roadmap/scripts/roadmap.py`).
- **`plan-waves`** ([skills/plan-waves/SKILL.md](skills/plan-waves/SKILL.md)): 3-tier just-in-time OpenSpec cascade for organizing epics into waves and waves into atomic phase handoffs behind an Explore-First Gate (with optional silent-no-op `roadmap.py` link/complete hooks).
- **`apply-flow`** ([skills/apply-flow/SKILL.md](skills/apply-flow/SKILL.md)): Autonomous standalone OpenSpec change and wave phase execution (Steps 0–5) with objective auto-proceed/hard-stop gates, policy-driven subagent model routing (`python3 skills/apply-flow/scripts/model_policy.py`, layered `~/.config/openspec-flow/model-policy.yaml` + optional `openspec/model-policy.yaml`), up-front flow config (`python3 skills/apply-flow/scripts/flow_config.py`, layered `~/.config/openspec-flow/flow-config.yaml` + optional sparse `openspec/flow-config.yaml`) supporting additive `subagents:` per-role instructions (`all`, `implementer`, `doc_writer`, `verifier`, path-referenced files, and gate precedence) and Step 2 User's Manual capture (brownfield/greenfield template detection, `internal-only` auto-skip, policy-routed `writer_band` subagent, and default end-user-only manual guardrails), combined independent verification (`Manual:` accuracy and internal-detail leakage audit), spec/decision syncing, and bundled zero-dependency Python 3 decision CLI (`python3 skills/apply-flow/scripts/decisions.py`).
- **`configure-models`** ([skills/configure-models/SKILL.md](skills/configure-models/SKILL.md)): Interactive wizard for setting up, inspecting, simulating, fine-tuning, and resetting global (`~/.config/openspec-flow/model-policy.yaml`) and sparse per-project (`openspec/model-policy.yaml`) model-routing policies with `--dry-run` previews, named presets (`economy`, `balanced`, `quality`), strict `verifier` floor guardrails, and multi-harness live-enum vs. abstract-tier guidance.
- **`configure-flow`** ([skills/configure-flow/SKILL.md](skills/configure-flow/SKILL.md)): Interactive wizard for inspecting, configuring, validating, and resetting global (`~/.config/openspec-flow/flow-config.yaml`) and sparse per-project (`openspec/flow-config.yaml`) `docs:` settings, `detect-docs` starter templates, and additive `subagents:` role instructions and Markdown playbook files (`all`, `implementer`, `doc_writer`, `verifier`) with mandatory `--dry-run` / content previews, path-safety checks, gate-precedence guidance, and uncommitted-by-default git discipline.

## Prerequisites

- **OpenSpec CLI (`openspec`)** installed and initialized in your target repository. Standard `openspec-*` skills are recommended; if they are unavailable, `apply-flow` automatically falls back to the `openspec` CLI.
- **Python 3** (`python3`, stdlib only) for the bundled `roadmap.py`, `decisions.py`, `model_policy.py`, and `flow_config.py` CLIs.

## Installation

### Antigravity CLI (`agy`)

Install directly from GitHub:

```bash
agy plugin install https://github.com/drtwisted/openspec-flow.git
```

Or install from a local clone:

```bash
git clone https://github.com/drtwisted/openspec-flow.git
agy plugin install ./openspec-flow
```

### Claude Code

Load directly from a local clone for the current session:

```bash
git clone https://github.com/drtwisted/openspec-flow.git
claude --plugin-dir ./openspec-flow
```

Alternatively, register this repository (`.claude-plugin/plugin.json` + `skills/`) via a Claude Code marketplace (`claude plugin marketplace` / `claude plugin install`), or copy `skills/plan-roadmap`, `skills/plan-waves`, `skills/apply-flow`, `skills/configure-models`, and `skills/configure-flow` into `~/.claude/skills/` (or `.claude/skills/` in a workspace).

### OpenCode (V1 / V2)

Add the plugin to your `opencode.json` (`"plugin"` for V1, `"plugins"` for V2):

```json
{
  "plugin": ["openspec-flow@git+https://github.com/drtwisted/openspec-flow.git"]
}
```

Or point to a local clone directory containing `index.js`.

### Codex

Build a clean rootless Codex archive (`dist/openspec-flow-codex.zip`, or pass `--format tar.gz`):

```bash
git clone https://github.com/drtwisted/openspec-flow.git
cd openspec-flow
python3 scripts/package_codex.py --root . --format zip
```

Install the generated archive from `dist/`, or copy `skills/plan-roadmap`, `skills/plan-waves`, `skills/apply-flow`, `skills/configure-models`, and `skills/configure-flow` into `~/.codex/skills/` (or `.codex/skills/`).

### Manual / Other Harnesses

For other Agent Skills-compatible tools, copy or symlink `skills/plan-roadmap`, `skills/plan-waves`, `skills/apply-flow`, `skills/configure-models`, and `skills/configure-flow` into your harness's skills directory (for example, `.agents/skills/`). Keep all five folders side-by-side so `plan-roadmap` and `plan-waves` can invoke `apply-flow`'s bundled `scripts/decisions.py`, `plan-waves` can invoke `plan-roadmap`'s bundled `scripts/roadmap.py`, and `apply-flow`, `configure-models`, and `configure-flow` can invoke `apply-flow`'s bundled `scripts/model_policy.py` and `scripts/flow_config.py`.

## Maintenance

Edit `agent-plugin.json` or shared files under `skills/`, then sync, validate, and verify packaging:

```bash
python3 scripts/sync_plugin.py --root .
python3 scripts/validate_plugin.py --root . --strict
python3 scripts/package_codex.py --root . --check
python3 -m unittest discover -s skills/plan-roadmap/scripts -p 'test_*.py' -v
python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Releasing

Preview a release without modifying files, commits, or tags:

```bash
python3 scripts/release.py 0.1.0 --dry-run
```

Cut a local release (`patch`, `minor`, `major`, or an explicit SemVer `X.Y.Z`) to update `agent-plugin.json`, sync all target manifests, run strict validation, Codex packaging checks, and all unit tests, prepend Conventional Commit notes to `CHANGELOG.md`, commit `chore(release): v<version>`, and create an annotated `v<version>` tag:

```bash
python3 scripts/release.py patch
git push origin main --follow-tags
```

Pushing a `v*.*.*` tag triggers `.github/workflows/release.yml` to re-verify manifest parity, validation, and unit tests in CI and publish a GitHub Release with `openspec-flow-codex-v<version>.zip`, `openspec-flow-codex-v<version>.tar.gz`, and `SHA256SUMS.txt`.
