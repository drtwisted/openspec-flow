# Spec Delta

## ADDED Requirements

### Requirement: Native Interactive Gate Prompting with Plain-Text Fallback
Both `apply-wave` and `plan-waves` SHALL prefer the harness's native interactive question tool (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) at mandatory human gates and hard stops, falling back to plain text when unavailable or headless. Each gate SHALL render context above the picker in the same turn, present concrete terminal actions (`(Recommended)` first, unnumbered, no manual `"Other"`), record `attended` decisions via `decisions.py`, and preserve Non-Echo rules.

#### Scenario: Interactive harness renders plan above terminal action picker
- **WHEN** `plan-waves` (Tier 1/2 Explore-First fast-path or Commit Plan gate) or `apply-wave` (Step 0 explore, Pre-Step 1 Execution Plan stop, Step 2 escalation/descope, Step 4 non-simple Commit Plan, or broken CLI hard stop) pauses for human input in a harness that exposes a native interactive question tool
- **THEN** the workflow renders the full summary, Execution Plan, trade-offs, or Commit Plan (plus unattended digest in Step 4) in the response message body and invokes the native question tool in the same turn with 2–4 unnumbered concrete terminal actions (never bare Yes/No or two-turn adjustment options; first prefixed `(Recommended)`; no manual `"Other"` option or `"select all that apply"` wording; question text hinting at built-in `Other` for single-turn adjustments), records the user's selection or `Other` adjustment as an `attended` decision via `decisions.py`, and proceeds without reprinting already-presented plans or digests

#### Scenario: Headless or tool-less environment falls back to plain text
- **WHEN** an interactive gate or hard stop is reached in an environment where no native interactive question tool is exposed or execution is non-interactive
- **THEN** the workflow presents the same rendered context and concrete terminal action choices as a concise plain-text prompt, waits for explicit user input, records the resulting `attended` decision via `decisions.py`, and preserves all safety gates and Non-Echo guardrails

### Requirement: Dependency-Aware Explore Q&A Batching and Direct Post-Resolution Authoring
During interactive Explore-First gates in `plan-waves` (Tier 1/2) and `apply-wave` (Step 0), open questions SHALL use dependency-aware batching via the native interactive question tool (blocking questions first, up to 3–4 independent questions per batch, multi-select for scope checklists where supported) and SHALL proceed directly to recording attended decisions and authoring OpenSpec artifacts once all open questions are resolved cleanly.

#### Scenario: Independent open questions batch into a single picker call and auto-author on clean resolution
- **WHEN** a wave or phase has 2–4 mutually independent open questions during the Explore-First Gate
- **THEN** the workflow renders its grounded findings, trade-offs, and recommendations in the message body, batches those independent questions into a single native picker call (with `(Recommended)` prefixed on each question's default option), records each answered choice via `decisions.py` (`mode: attended`), and proceeds directly to authoring OpenSpec artifacts without an extra "ready to author" confirmation turn unless an answer opens new unsettled trade-offs

#### Scenario: Dependent open questions resolve blocking decisions before follow-ups
- **WHEN** one open question blocks or invalidates downstream open questions
- **THEN** the workflow asks only the blocking question(s) first before presenting dependent follow-up options, and pauses for additional explore only while substantive trade-offs remain unsettled

### Requirement: Conditional Commit Plan Chaining to Next Unblocked Wave or Phase
At Commit Plan approval gates in `plan-waves` (Tier 1/2) and non-simple `apply-wave` Step 4, the native picker SHALL conditionally offer `(Recommended) Approve, commit, and start <next-change>` as option 1 whenever a concrete next unblocked wave or phase exists, and SHALL omit it on final commits. Selecting the chaining option SHALL execute the approved local commits and enter the next tier or phase with all normal safety gates intact.

#### Scenario: Commit Plan with concrete next unblocked wave or phase offers 1-click chaining first
- **WHEN** a Commit Plan gate pauses for approval and a concrete next unblocked wave (`plan-waves` Tier 2) or phase (`apply-wave` Step 0) exists
- **THEN** the native picker presents `(Recommended) Approve, commit, and start <next-change>` first, followed by `Approve and commit locally` and `Leave changes uncommitted for now`; if the user selects the chaining option, the workflow records the `attended` commit decision, executes the approved local commits, reports concise SHAs/status without reprinting the Commit Plan, and immediately starts `<next-change>` with all normal gates intact

#### Scenario: Final commit of a wave or epic omits the chaining option
- **WHEN** a Commit Plan gate pauses for approval and no concrete next unblocked wave or phase remains
- **THEN** the native picker omits the chaining option and presents `(Recommended) Approve and commit locally` followed by `Leave changes uncommitted for now`
