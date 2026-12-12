# OpenSpec Flow

Autonomous OpenSpec epic/wave planning and decision-tracked phase execution skills, packaged as a portable multi-harness agent plugin.

- **Targets:** `claude-code`, `opencode` (V1/V2), `codex`, `antigravity`
- **Capabilities:** `skills`

## Included Skills

- **`planning-epic-waves`** ([skills/planning-epic-waves/SKILL.md](skills/planning-epic-waves/SKILL.md)): 3-tier just-in-time OpenSpec cascade for organizing epics into waves and waves into atomic phase handoffs behind an Explore-First Gate.
- **`executing-wave-phases`** ([skills/executing-wave-phases/SKILL.md](skills/executing-wave-phases/SKILL.md)): Autonomous wave phase execution with objective auto-proceed/hard-stop gates, independent verification, spec/decision syncing, and bundled zero-dependency Python 3 decision CLI (`python3 skills/executing-wave-phases/scripts/decisions.py`).

## Maintenance

Edit `agent-plugin.json` or shared files under `skills/`, then sync, validate, and verify packaging:

```bash
python3 scripts/sync_plugin.py --root .
python3 scripts/validate_plugin.py --root . --strict
python3 scripts/package_codex.py --root . --check
python3 -m unittest discover -s skills/executing-wave-phases/scripts -p 'test_*.py' -v
```
