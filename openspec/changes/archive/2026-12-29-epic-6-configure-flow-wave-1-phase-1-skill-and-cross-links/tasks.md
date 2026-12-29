# Tasks

## 1. Author `configure-flow` Skill and OpenAI Harness Metadata

- [x] 1.1 Create `skills/configure-flow/SKILL.md` (~95–115 lines, single-file, mirroring `skills/configure-models/SKILL.md`) covering sibling `flow_config.py` CLI discovery, HARD STOP and recovery flows (missing/broken runtime, invalid YAML `file:line`, missing referenced files via `show --layers`), interactive prompting with `plain-text fallback`, mandatory `--dry-run`/content previews, post-confirmation non-echo, gate precedence, end-user-only manual override guidance (`subagents.doc_writer` / `template_path`), Step 1 status-first dashboard + direct-intent shortcut + 4-action hub, Step 2 preview-and-confirm including Markdown playbook authoring (`openspec/instructions/<role>.md` / `~/.config/openspec-flow/instructions/<role>.md`, strict path-safety boundaries), Step 3 atomic write ordering (write Markdown file before `set ... --append`) + `validate --all --strict` + git discipline (`uncommitted by default`, `Never run git add or git commit`), Quick Command Reference, and Red Flags
- [x] 1.2 Create `skills/configure-flow/agents/openai.yaml` with `display_name`, `short_description`, and `default_prompt` mirroring `skills/configure-models/agents/openai.yaml`

## 2. Add Cross-Links, Plugin Metadata, and End-User Manual Updates

- [x] 2.1 Add a concise pointer to `configure-flow` inside `## Flow Config Policy` in `skills/apply-flow/SKILL.md` without adding runtime steps or weakening any existing `apply-flow` anchors
- [x] 2.2 Update `README.md`, `agent-plugin.json`, and `docs/manual/flow-config.md` to document `configure-flow` alongside the other four skills while maintaining the end-user-only boundary in `docs/manual/flow-config.md`

## 3. Verify Existing Unit Test Suites

- [x] 3.1 Run `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s skills/plan-roadmap/scripts -p 'test_*.py' -v`, and `python3 -m unittest discover -s tests -p 'test_*.py' -v` and confirm all suites exit 0
