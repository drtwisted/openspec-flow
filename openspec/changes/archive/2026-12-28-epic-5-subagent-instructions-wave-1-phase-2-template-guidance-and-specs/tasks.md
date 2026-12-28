# Tasks

## 1. End-User-Only Starter Template Guidance & Tests

- [x] 1.1 Update `render_manual_template()` and `GREENFIELD_SECTION_HINTS` (including brownfield fallback hint) in `skills/apply-flow/scripts/flow_config.py` to embed the explicit end-user-experience-only audience guidance block prohibiting internal implementation details by default across both greenfield and brownfield modes; verify with `python3 skills/apply-flow/scripts/flow_config.py detect-docs --json`
- [x] 1.2 Add unit and CLI subprocess tests in `skills/apply-flow/scripts/test_flow_config.py` asserting that both greenfield and brownfield `detect-docs` JSON previews and `--write-template` outputs include the end-user-only guidance block and end-user-focused section hints; verify `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v` passes cleanly
