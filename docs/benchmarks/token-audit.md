# Token Footprint Audit & Optimization Roadmap (`epic-1-token-efficiency`)

**Baseline Snapshot:** [`docs/benchmarks/token-baseline.json`](token-baseline.json) (`schema_version: "1.0"`)  
**Benchmark Harness:** [`tests/token_benchmark.py`](../../tests/token_benchmark.py)  
**Regression Thresholds:** `+2.0%` warn / `+5.0%` fail (`est_tokens` per tracked surface)  
**Effectiveness-First Invariants:** **PASS (12/12)** (`0` missing anchors)

---

## 1. Executive Summary

This report documents the pre-optimization 4-surface token-burn baseline for `openspec-flow` and establishes an evidence-backed prioritization roadmap for **Waves 2–4** of `epic-1-token-efficiency`.

### Overall 4-Surface Baseline Totals

| Surface | Scope Measured | Bytes | Chars | Lines | Est Tokens | Notes |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| **Surface 1: Skill Prompts** (`surface_1_skills`) | `skills/apply-wave/SKILL.md` + `skills/plan-waves/SKILL.md` | 62,829 | 62,658 | 637 | 20,337 | Full skill prompt footprint loaded at skill activation; `0` `references/*.md` files currently |
| **Surface 2: CLI & Validation** (`surface_2_cli`) | Synthetic `decisions.py` `summary --markdown` + `list` (`N=5, 20, 50`) | 28,528 | — | — | 9,241 | Plus **45** static lifecycle validation/status/list refs across both skills |
| **Surface 3: Subagent Payloads** (`surface_3_subagents`) | `apply-wave` Step 1 + Step 2 static contract sections | 6,428 | — | 50 | 1,913 | Subset of Surface 1 (`19.29%` of `apply-wave`); simulated PASS=`255`, FAIL=`333` est_tokens |
| **Surface 4: Interactive Gates** (`surface_4_gates`) | 5 interactive stop/approval gates across both skills | 15,736 | — | 177 | 4,849 | Subset of Surface 1; **2** gates enforce no-reprint (`3,005` est_tokens), **3** lack it (`1,844` est_tokens) |

> **Note on Overlap:** Surface 3 (`1,913` est_tokens) and Surface 4 (`4,849` est_tokens) measure targeted slices embedded inside Surface 1 (`20,337` est_tokens) rather than separate files.

### Reproducibility & Effectiveness-First Guardrail

Every figure in this audit is deterministically reproducible without external dependencies or private transcripts:

```bash
python3 tests/token_benchmark.py --check
```

To regenerate the committed baseline deliberately after an authorized optimization wave, run:

```bash
python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json
```

Optional real-session telemetry can also be appended locally via repeatable `--transcript <path>` flags (JSONL or Markdown/text).

Under the **Effectiveness-First Guardrail** (`epic-1-token-efficiency` `D-005`), workflow effectiveness, gate compliance, agent comprehension, and first-pass verification accuracy outrank raw token minimization. Cutting tokens in a way that induces extra clarifying turns, skipped safety gates, or failed Step 2 audits increases net end-to-end token burn. Accordingly, `tests/token_benchmark.py --check` enforces **12 mandatory structural anchors** (6 in `apply-wave`, 6 in `plan-waves`) on every run alongside the `+2.0%` warn / `+5.0%` fail surface checks.

---

## 2. Surface 1: Skill Prompt Footprint & Duplication

### 2.1 Per-Skill Totals & Duplication Ratios

| File | Bytes | Chars | Lines | Words | Est Tokens | Total 6-Shingles | Unique 6-Shingles | Intra-File Dup Ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `skills/apply-wave/SKILL.md` | 31,592 | 31,495 | 304 | 4,087 | 9,917 | 4,337 | 4,212 | `0.049343` (4.93%) |
| `skills/plan-waves/SKILL.md` | 31,237 | 31,163 | 333 | 3,848 | 10,420 | 4,123 | 3,968 | `0.068882` (6.89%) |
| **Total / Aggregate** | **62,829** | **62,658** | **637** | **7,935** | **20,337** | **8,460** | **8,180** | — |

- **Cross-skill 6-word shingle overlap:** `0.042437` (**4.24%**, `333` shared shingles out of `7,847` union shingles).
- `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` are nearly identical in byte footprint (`31,592` vs. `31,237` bytes), while `plan-waves` carries `+503` more `est_tokens` (`10,420` vs. `9,917`) and higher intra-file duplication (`6.89%` vs. `4.93%`) due to repeated tier/naming patterns, ASCII workflow box punctuation, and inline CLI flags.

### 2.2 `skills/apply-wave/SKILL.md` Section Breakdown (All 12 `##` Sections)

| Section (`##` Heading) | Lines | Words | Chars | Bytes | Est Tokens | % of Skill Est Tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `(preamble)` | 11 | 41 | 347 | 347 | 120 | 1.21% |
| `Overview` | 15 | 301 | 2,281 | 2,287 | 767 | 7.73% |
| `Model Tier Policy` | 11 | 188 | 1,293 | 1,294 | 463 | 4.67% |
| `OpenSpec Sub-Skill & Availability Policy` | 11 | 214 | 1,712 | 1,712 | 539 | 5.44% |
| `Decision Tracking Policy (Mandatory Across All Steps)` | 17 | 226 | 2,043 | 2,049 | 693 | 6.99% |
| `Step 0: Resolve Phase & Complete Missing Planning Artifacts` | 39 | 519 | 4,217 | 4,219 | 1,319 | 13.30% |
| `Step 1: Resolve Execution Plan & Delegate \`openspec apply\`` | 31 | 508 | 3,793 | 3,796 | 1,122 | 11.31% |
| `Step 2: Independent Task-Completion Verification (Hard Gate)` | 19 | 347 | 2,626 | 2,632 | 791 | 7.98% |
| `Step 3: Sync Specs, Archive Phase & Update Parent Wave` | 30 | 168 | 1,428 | 1,428 | 469 | 4.73% |
| `Step 4: Commit Plan Gate (Simple Auto-Commit vs. Mandatory Approval)` | 91 | 866 | 7,030 | 7,097 | 2,230 | 22.49% |
| `Rationalizations to Reject` | 20 | 533 | 3,404 | 3,408 | 1,011 | 10.19% |
| `Red Flags — STOP Immediately` | 9 | 176 | 1,321 | 1,323 | 393 | 3.96% |
| **Total** | **304** | **4,087** | **31,495** | **31,592** | **9,917** | **100.00%** |

### 2.3 `skills/plan-waves/SKILL.md` Section Breakdown (All 12 `##` Sections)

| Section (`##` Heading) | Lines | Words | Chars | Bytes | Est Tokens | % of Skill Est Tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `(preamble)` | 12 | 61 | 431 | 431 | 128 | 1.23% |
| `Workflow Loop` | 79 | 657 | 5,824 | 5,832 | 1,822 | 17.49% |
| `Naming Contract` | 30 | 221 | 1,974 | 1,976 | 782 | 7.50% |
| `Explore-First Gate (Mandatory Before Every Plan)` | 11 | 250 | 1,846 | 1,850 | 561 | 5.38% |
| `OpenSpec Sub-Skill & Availability Policy` | 9 | 172 | 1,389 | 1,389 | 450 | 4.32% |
| `Decision Tracking Policy (Shared Utility)` | 12 | 160 | 1,326 | 1,326 | 427 | 4.10% |
| `Choosing the Entry Point` | 10 | 65 | 506 | 508 | 204 | 1.96% |
| `Tier 1: Organize an Epic into Waves` | 46 | 546 | 4,400 | 4,402 | 1,513 | 14.52% |
| `Tier 2: Investigate a Wave & Decompose into Phases` | 47 | 612 | 5,042 | 5,046 | 1,755 | 16.84% |
| `Validation, Commit Plan & Handoff (Both Tiers)` | 49 | 463 | 3,893 | 3,935 | 1,317 | 12.64% |
| `Rationalizations to Reject` | 17 | 473 | 3,299 | 3,307 | 1,067 | 10.24% |
| `Red Flags — STOP Immediately` | 11 | 168 | 1,233 | 1,235 | 394 | 3.78% |
| **Total** | **333** | **3,848** | **31,163** | **31,237** | **10,420** | **100.00%** |

### 2.4 Intra-File & Cross-Skill Duplication Hotspots

1. **Cross-Skill Policy & Template Duplication (`333` shared 6-word shingles):**
   - **`OpenSpec Sub-Skill & Availability Policy`** (`539` est_tokens in `apply-wave`, `450` in `plan-waves`; **`105` shared shingles**): Nearly identical wording for sub-skill preference, unreadable `SKILL.md` auto-fallback, and broken `openspec` CLI hard stop.
   - **`Decision Tracking Policy`** (`693` est_tokens in `apply-wave`, `427` in `plan-waves`; **`57` shared shingles**): Both files repeat `$DECISIONS_CLI` discovery paths, hard-stop rules, and `--mode`/`--actor` contracts.
   - **`Workflow Loop` vs. `Overview`** (`1,822` est_tokens in `plan-waves`, `767` in `apply-wave`; **`66`–`73` shared shingles**): `plan-waves`'s `Workflow Loop` embeds a detailed 27-line Tier 3 (`apply-wave`) Steps 0–4 box inside its own overview diagram, duplicating `apply-wave` verbatim even though `plan-waves` stops at Tier 1/2 handoff (`Use apply-wave instead`).
   - **Commit Plan Templates & Approval Rules** (`37`–`38` shared shingles): Both `Step 4` (`2,230` est_tokens) and `Validation, Commit Plan & Handoff` (`1,317` est_tokens) repeat the full `## 📦 Commit Plan` markdown fence, emoji legend, `git push`/tag warnings, and post-approval confirmation rules.
2. **Intra-File Redundancy (`214` repeated shingle occurrences in `apply-wave`; `284` in `plan-waves`):**
   - **Triple-Restated Rules:** In both skills, core invariants appear in (a) the top ASCII `Overview` / `Workflow Loop` (`767` / `1,822` est_tokens), (b) the step/tier prose, (c) `Rationalizations to Reject` (`1,011` / `1,067` est_tokens), and (d) `Red Flags — STOP Immediately` (`393` / `394` est_tokens). Together, `Rationalizations` + `Red Flags` consume **`1,404` est_tokens (14.16%)** of `apply-wave` and **`1,461` est_tokens (14.02%)** of `plan-waves`.
   - **Repeated CLI Invocation Templates:** `decisions.py validate --change <phase> --strict` appears **7+ times** in `apply-wave` shingles, alongside repeated full multi-line `$DECISIONS_CLI add` heredoc/flag blocks in Step 0, Step 1, and Step 4.
   - **Naming Rule Echoes in `plan-waves`:** `Naming Contract` (`782` est_tokens) is re-explained in `Workflow Loop`, `Tier 1` (`1,513` est_tokens), `Tier 2` (`1,755` est_tokens), `Rationalizations`, and `Red Flags`.

### 2.5 Evaluating Single-File Compaction vs. `references/*.md` Progressive Disclosure (Wave 2 Decision Data)

Under `epic-1-token-efficiency` `D-002`, Wave 2 must decide whether single-file compaction suffices or whether extracting cold-path sections into `skills/<name>/references/*.md` yields net savings without adding tool-call round-trips. The baseline numbers highlight clear quantitative boundaries:

| Candidate Category | Section(s) | Current Est Tokens | % of Skill | Frequency / Invocation Pattern | Compaction vs. `references/*.md` Assessment |
| --- | --- | ---: | ---: | --- | --- |
| **Pure Redundancy (Remove/Tighten Inline)** | `plan-waves` Tier 3 box inside `Workflow Loop` (~32% of 79 lines), `apply-wave` `Overview` prose repetition, overlapping `Rationalizations` + `Red Flags` rows, repeated `$DECISIONS_CLI` flag examples | ~2,600–3,500 est_tokens combined across both skills | ~13–17% of Surface 1 | Loaded on **100%** of runs | **Single-file compaction wins cleanly:** zero extra file-read tool calls, zero harness compatibility risk, preserves all 12 Effectiveness-First anchors |
| **Cold-Path / Conditional in `apply-wave`** | `Step 4` Commit Plan template + denylist examples (`2,230` est_tokens), `OpenSpec Sub-Skill` fallback prose (`539` est_tokens), `Step 0` missing-planning branch (`1,319` est_tokens) | Up to `4,088` est_tokens (`2,230` in Step 4 alone) | 41.22% of `apply-wave` | `Step 4` runs once at end; `Step 0` Explore branch is skipped when `isPlanningComplete: true`; CLI fallback is rare | **Selective `references/*.md` viable only for large cold templates** (e.g., `references/commit-plan-template.md` or CLI fallback guide), **never** for gate triggers/denylist rules (must stay inline so agent sees hard stops before acting) |
| **Mutually Exclusive Tiers in `plan-waves`** | `Tier 1` (`1,513` est_tokens) vs. `Tier 2` (`1,755` est_tokens); Commit Plan template inside `Validation, Commit Plan & Handoff` (`1,317` est_tokens) | `3,268` est_tokens (`Tier 1` + `Tier 2`); `1,317` (`Validation...`) | 44.00% of `plan-waves` | Every `plan-waves` call executes **either** Tier 1 **or** Tier 2, never both in one invocation | **Strongest `references/*.md` candidate** *if* Tier 1/Tier 2 prose remains >1,200 est_tokens each after inline deduplication: moving Tier-specific templates (`tier-1-epic.md` / `tier-2-wave.md`) saves ~1,500 est_tokens per run at the cost of 1 deterministic file read, while keeping `Explore-First Gate`, `Naming Contract`, and `Choosing the Entry Point` inline |

**Recommendation for Wave 2:** Execute **single-file deduplication and prose compaction first** (highest ROI, zero tool-call overhead), then re-measure with `tests/token_benchmark.py`. Only extract `references/*.md` if a cold/mutually-exclusive block remains large enough (`> ~800` est_tokens) that skipping it on non-matching runs outweighs the overhead of 1 extra `read_file` turn—and **never** move hard-stop gates, `decisions.py` contracts, or Step 4 denylist triggers out of `SKILL.md`.

---

## 3. Surface 2: CLI Output Scaling & Lifecycle Validation Churn

### 3.1 `decisions.py` `summary --markdown` and `list` Scaling (`N = 5, 20, 50`)

Measured via deterministic temporary-workspace runs of `skills/apply-wave/scripts/decisions.py` (`surface_2_cli.synthetic_decisions`):

| `N` Decisions | `summary --markdown` Bytes | `summary --markdown` Lines | `summary --markdown` Est Tokens | `list` Bytes | `list` Lines | `list` Est Tokens | Combined Bytes | Combined Est Tokens |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **5** | 1,333 | 19 | 450 | 697 | 7 | 219 | 2,030 | 669 |
| **20** | 5,155 | 64 | 1,736 | 2,479 | 22 | 740 | 7,634 | 2,476 |
| **50** | 12,810 | 154 | 4,311 | 6,054 | 52 | 1,785 | 18,864 | 6,096 |
| **Sum (N=5,20,50)** | **19,298** | **237** | **6,497** | **9,230** | **81** | **2,744** | **28,528** | **9,241** |

#### Scaling Observations for Wave 3

- **Linear unbounded growth:**
  - `summary --markdown` grows by `3,861` est_tokens from `N=5` to `N=50` (**`85.80` est_tokens / `255.04` bytes per added decision**).
  - `list` grows by `1,566` est_tokens from `N=5` to `N=50` (**`34.80` est_tokens / `119.04` bytes per added decision**).
- **Context saturation risk:** At `N=50`, a single `decisions.py summary --change <phase> --mode unattended --markdown` call (`4,311` est_tokens, `154` lines) emits nearly **half** the token footprint of the entire `apply-wave/SKILL.md` prompt (`9,917` est_tokens)—and in Step 4 of `apply-wave`, `summary --markdown` is emitted inside the final response (plus earlier during the HARD STOP Commit Plan).
- **Wave 3 target:** Introduce compact/budgeted output modes (e.g., `--compact` / `--max-items` / grouped bullet formatting) that preserve every decision ID, title, mode/stage, and auditability link while cutting per-decision formatting overhead.

### 3.2 Static Lifecycle Validation & Status Command Invocation Counts

Counted across `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` (`surface_2_cli.static_lifecycle_commands`):

| Command Pattern | `apply-wave` Refs | `plan-waves` Refs | Total Refs |
| --- | ---: | ---: | ---: |
| `decisions.py validate` | 12 | 7 | **19** |
| `openspec validate` | 8 | 8 | **16** |
| `openspec list` | 1 | 5 | **6** |
| `openspec status` | 1 | 3 | **4** |
| **Total Static Lifecycle Refs** | **22** | **23** | **45** |

#### Redundant Unchanged-State Validation Loops Identified for Wave 3

1. **`apply-wave` validation cadence (`22` refs across Steps 0–4):**
   - Step 0 validates `openspec validate <phase> --strict` + `decisions.py validate --change <phase> --strict`.
   - Step 1 runs `decisions.py add` (`dispatch`) and instructs Step 1 implementers to run **both** `openspec validate <phase> --strict` and `decisions.py validate --change <phase> --strict`.
   - Step 2 verifier runs `decisions.py validate --change <phase> --strict` independently.
   - Step 3 runs `openspec validate <parent-wave> --strict` (if final phase), `openspec validate --specs --strict`, `openspec validate --archived`, `openspec list --json`, and `decisions.py validate --all --strict`.
   - Step 4 runs `decisions.py validate --change <phase> --strict` again after adding the `commit` decision (both in the auto-commit and user-approved branches).
   - **Pruning opportunity:** When zero spec/change artifacts changed between Step 1 completion and Step 2/3, or when `decisions.py add` itself already writes schema-validated JSON atomically, redundant unchanged-state re-validations can be consolidated without weakening Step 2 independent verification or final `--all --strict` checks.
2. **`plan-waves` validation cadence (`23` refs across Tiers 1–2):**
   - `Validation, Commit Plan & Handoff` mandates 6 consecutive CLI checks (`openspec validate <completed> --strict`, `openspec status --change <completed> --json`, `openspec list --json`, `openspec validate --specs --strict`, `$DECISIONS_CLI validate --change <completed> --strict`, `$DECISIONS_CLI validate --all --strict`), then re-runs `$DECISIONS_CLI validate --change <completed> --strict` after user Commit Plan approval, while Tier 2 step 5 also runs `openspec validate <epic> --strict` and `$DECISIONS_CLI validate --change <epic> --strict` when finalizing an epic.

---

## 4. Surface 3: Step 1 Dispatch & Step 2 Verifier Payloads

### 4.1 Static Contract Block Sizes (`apply-wave/SKILL.md`)

| Contract Section | Lines | Words | Chars | Bytes | Est Tokens | % of `apply-wave` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Step 1: Resolve Execution Plan & Delegate \`openspec apply\`` | 31 | 508 | 3,793 | 3,796 | 1,122 | 11.31% |
| `Step 2: Independent Task-Completion Verification (Hard Gate)` | 19 | 347 | 2,626 | 2,632 | 791 | 7.98% |
| **Contract Total** | **50** | **855** | **6,419** | **6,428** | **1,913** | **19.29%** |

### 4.2 Simulated Step 2 PASS vs. FAIL Verifier Payloads

| Verifier Payload Fixture | Bytes | Chars | Lines | Words | Est Tokens | Delta vs. FAIL |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **Simulated `VERDICT: PASS`** (`5` tasks) | 779 | 779 | 20 | 131 | **255** | `-78` est_tokens (`-23.42%`) |
| **Simulated `VERDICT: FAIL`** (`5` tasks, `2` gaps) | 1,006 | 1,006 | 22 | 158 | **333** | baseline |

#### Asymmetry & Handoff Findings for Wave 4

1. **Bloated `VERDICT: PASS` symmetry:** Currently, Step 2 requires the verifier to emit a full per-task Markdown table, decision audit narrative, command list, and `Gaps: None` even when every task passes. For a 5-task phase, `PASS` (`255` est_tokens) is **76.58%** as large as `FAIL` (`333` est_tokens), and grows linearly with task count (`N` table rows) and requirement count.
   - **Wave 4 opportunity:** Define an asymmetric Step 2 response contract:
     - On **`VERDICT: PASS`**: require a compact, auditable summary (e.g., passed task IDs / requirement count, `decisions.py validate` exit code + count, executed check exit codes, `Gaps: None`, `VERDICT: PASS`) — cutting passing verifier output by ~50–65% with zero loss of auditability.
     - On **`VERDICT: FAIL`**: keep full per-gap file/line evidence, exact failing command output, and retry context so lower-tier (or escalated higher-tier) fix subagents resolve gaps in one pass without re-discovering failures.
2. **Step 1 dispatch & retry-loop hygiene:** Ensure Step 1 and Step 2 prompts pass concise file paths (`openspec/changes/<phase>/{proposal,design,tasks}.md`, `specs/`, `decisions/`) rather than inlining artifact contents, and on Step 2 `VERDICT: FAIL` retries pass only the verified gap list + changed-file pointers rather than replaying prior full transcripts.

---

## 5. Surface 4: Interactive Stop/Approval Gate Echo Audit

Measured across all 5 interactive stop/approval gates (`surface_4_gates`):

| Gate Identifier | Source Skill File | Found | Explicit No-Reprint Rule | Lines | Words | Bytes | Est Tokens |
| --- | --- | :---: | :---: | ---: | ---: | ---: | ---: |
| `apply-wave:step_0_explore_first_gate` | `skills/apply-wave/SKILL.md` | yes | **no** | 23 | 316 | 2,461 | 704 |
| `apply-wave:pre_step_1_execution_plan_gate` | `skills/apply-wave/SKILL.md` | yes | **no** | 21 | 275 | 2,047 | 579 |
| `apply-wave:step_4_commit_plan_gate` | `skills/apply-wave/SKILL.md` | yes | **yes** | 91 | 866 | 7,097 | 2,230 |
| `plan-waves:tier_1_2_explore_first_gate` | `skills/plan-waves/SKILL.md` | yes | **no** | 11 | 250 | 1,850 | 561 |
| `plan-waves:tier_1_2_commit_plan_gate` | `skills/plan-waves/SKILL.md` | yes | **yes** | 31 | 264 | 2,281 | 775 |
| **Total (5 Gates)** | — | **5/5** | **2 yes / 3 no** | **177** | **1,971** | **15,736** | **4,849** |

### Echo-Guardrail Coverage Gaps

- **Covered (`2/5` gates · `3,005` est_tokens):**
  - `apply-wave:step_4_commit_plan_gate` (`2,230` est_tokens) explicitly branches post-approval output (`do not re-run $DECISIONS_CLI summary and do not reprint the already-presented Commit Plan or unattended decisions digest`).
  - `plan-waves:tier_1_2_commit_plan_gate` (`775` est_tokens) enforces `Post-approval output guardrail: ... do not reprint the already-approved Commit Plan`.
- **Uncovered (`3/5` gates · `1,844` est_tokens / `6,358` bytes):**
  1. `apply-wave:step_0_explore_first_gate` (`704` est_tokens): When stopping for interactive `openspec-explore`, no rule prohibits re-printing already-aligned explore options/trade-off tables when summarizing the resulting plan.
  2. `apply-wave:pre_step_1_execution_plan_gate` (`579` est_tokens): When stopping to confirm an Execution Plan (overlapping tracks or tier overrides), no rule prohibits re-echoing the full Execution Plan table after the user replies `approve`.
  3. `plan-waves:tier_1_2_explore_first_gate` (`561` est_tokens): Neither the `openspec-explore` branch nor the fast-path confirmation branch includes a post-confirmation no-reprint rule, leading models to re-emit the fast-path description or option matrix on the next turn.

Adding crisp post-confirmation no-reprint rules to all 3 uncovered gates in Wave 2 brings coverage to **5/5 (100%)** at negligible prompt cost (~60–90 est_tokens total) while eliminating redundant multi-hundred-token echoes across interactive turns.

---

## 6. Prioritized Optimization Roadmap (Waves 2–4)

Ranked by net token-efficiency impact relative to implementation scope and **Effectiveness-First Guardrail** safety:

| Rank | Target Wave | Optimization Item | Surface(s) | Quantified Baseline Footprint | Expected Savings (Est.) | Effectiveness-First Guardrail Risk & Mitigation |
| :---: | --- | --- | --- | --- | --- | --- |
| **1** | **Wave 2** | **Single-file deduplication & prose compaction of `apply-wave` and `plan-waves`** (remove `plan-waves` `Workflow Loop` Tier 3 box duplication, tighten `Overview`, consolidate overlapping `Rationalizations`/`Red Flags` prose, parameterize repeated `$DECISIONS_CLI` snippets) | Surface 1 | `20,337` est_tokens (`62,829` bytes; `4.93%` / `6.89%` intra-dup; `333` cross-skill shared shingles) | **~3,500–5,500 est_tokens** (~17–27% of Surface 1) per skill load, with **0 extra tool calls** | **Risk:** Over-compressing hard-stop conditions or CLI flags causes drift.<br>**Mitigation:** `tests/token_benchmark.py --check` enforces all 12 structural anchors; preserve verbatim trigger lists, `$DECISIONS_CLI` subcommands, and denylist bullets. |
| **2** | **Wave 3** | **Compact/budgeted `decisions.py summary` & `list` output modes** (`--compact` / grouped summaries / bounded digest flags for Step 4 & planning recaps) | Surface 2 | `669` (`N=5`), `2,476` (`N=20`), `6,096` (`N=50`) est_tokens (`9,241` total; `summary` scales at `85.8` est_tokens/decision) | **~40–60% reduction** on `N>=20` digests (~`1,700–2,600` est_tokens saved per `N=50` `summary`) | **Risk:** Losing decision traceability or breaking `decisions.py` tests.<br>**Mitigation:** Keep default/legacy `--markdown` schema backward-compatible behind flags or opt-in compact default for unattended digests, preserving ID (`D-NNN`), title, mode, stage, and `test_decisions.py` suite. |
| **3** | **Wave 3** | **Prune redundant unchanged-state `validate` / `status` / `list` loops** across `apply-wave` and `plan-waves` (skip re-running identical strict checks when zero spec/decision files mutated since prior pass) | Surface 2 | `45` static lifecycle command refs (`19` `decisions.py validate`, `16` `openspec validate`, `6` `openspec list`, `4` `openspec status`) | **~30–45% fewer** validation/status CLI round-trips per phase lifecycle (4–8 fewer tool turns/outputs) | **Risk:** Creating validation blind spots after edits.<br>**Mitigation:** Never prune post-mutation checks, Step 2 independent `decisions.py validate --strict`, or Step 3 final `--all --strict` / `--specs --strict`. |
| **4** | **Wave 4** | **Asymmetric Step 2 `VERDICT: PASS` vs. `FAIL` verifier contract + concise Step 1 path-based dispatch & retry context** | Surface 3 | `1,913` est_tokens static contracts (`1,122` Step 1 + `791` Step 2); `255` PASS vs. `333` FAIL simulated tokens | **~50–65% reduction** on passing Step 2 verifier outputs + **~250–450 est_tokens** on Step 1/2 contract prose | **Risk:** Passing verifier omits proof of independent execution.<br>**Mitigation:** Require task-ID coverage summary, exact commands & exit codes, `decisions.py validate` status, and `VERDICT: PASS`; retain full diagnostics on `VERDICT: FAIL`. |
| **5** | **Wave 2** | **Close the 3 uncovered interactive gate echo gaps** (`step_0_explore_first_gate`, `pre_step_1_execution_plan_gate`, `tier_1_2_explore_first_gate`) with explicit post-approval no-reprint rules | Surface 4 | `1,844` est_tokens across the `3` uncovered gates (`4,849` total across all `5` gates) | **~300–700 est_tokens per interactive stop** by eliminating cross-turn table/summary reprints | **Risk:** Agent becomes overly terse and omits requested adjustment deltas.<br>**Mitigation:** Mirror Step 4's proven rule: confirm concisely and print a delta note only when the user adjusted the plan. |
| **6** | **Wave 2** | **Conditional `references/*.md` extraction for cold-path templates / mutually exclusive Tier 1 vs. Tier 2 prose** (evaluated *after* Rank 1 single-file compaction) | Surface 1 | `2,230` (`Step 4`), `1,513` (`Tier 1`), `1,755` (`Tier 2`), `1,317` (`Validation...`) est_tokens | **~1,200–2,200 est_tokens** skipped on non-matching branches (net gain only if >1 `read_file` turn cost) | **Risk:** Extra `read_file` round-trips or missed gates across 4 harnesses.<br>**Mitigation:** Only extract pure cold templates/tier guides (`>800` est_tokens) if post-compaction benchmarks show net win; keep all gates/denylists inline and verify via `validate_plugin.py --strict` + `package_codex.py --check`. |

---

## 7. Wave 2 Results (Single-File Compaction & 5/5 Gate Non-Echo)

Wave 2 (`epic-1-token-efficiency-wave-2-skill-prompt-compaction`, Phases 1 & 2) compacted both skills in place (staying single-file with `0` `references/*.md` extractions per `D-001` / `D-005`), closed all 3 uncovered interactive gate non-echo guardrails (`2/5 -> 5/5`), hardened `tests/token_benchmark.py` to enforce **14/14** structural anchors and **5/5** gate non-echo rules inside `--check`, and refreshed [`docs/benchmarks/token-baseline.json`](token-baseline.json).

> **Note:** Sections 1–6 above remain preserved verbatim as the historical Wave 1 baseline record.

### 7.1 Wave 1 -> Wave 2 4-Surface Summary

| Surface | Wave 1 Est Tokens | Wave 2 Est Tokens | Delta Est Tokens | Delta % | Notes |
| --- | ---: | ---: | ---: | ---: | --- |
| **Surface 1: Skill Prompts** (`surface_1_skills`) | 20,337 | 14,971 | -5,366 | -26.39% | `62,829 -> 43,665` B (`-30.50%`); `637 -> 428` lines (`-32.81%`); `0` `references/*.md` |
| **Surface 2: CLI & Validation** (`surface_2_cli`) | 9,241 | 9,241 | +0 | +0.00% | `decisions.py` outputs deferred to Wave 3; static lifecycle refs `45 -> 40` (`-11.11%`) |
| **Surface 3: Subagent Payloads** (`surface_3_subagents`) | 1,913 | 1,443 | -470 | -24.57% | `6,428 -> 4,566` B (`-28.97%`); `50 -> 29` lines; sim PASS=`255`, FAIL=`333` |
| **Surface 4: Interactive Gates** (`surface_4_gates`) | 4,849 | 3,857 | -992 | -20.46% | `15,736 -> 11,577` B (`-26.43%`); `177 -> 104` lines; **5/5** gates enforce no-reprint |

### 7.2 Per-Skill Footprint, Duplication & Cross-Skill Overlap

| Skill File | Wave 1 Bytes / Lines / Est Tokens | Wave 2 Bytes / Lines / Est Tokens | Delta Est Tokens (%) | Wave 1 -> Wave 2 Intra-Dup |
| --- | ---: | ---: | ---: | ---: |
| `skills/apply-wave/SKILL.md` | 31,592 B / 304 L / 9,917 | 22,540 B / 192 L / 7,514 | -2,403 (-24.23%) | `4.93%` (`4,337` / `4,212`) -> `5.53%` (`3,038` / `2,940`) |
| `skills/plan-waves/SKILL.md` | 31,237 B / 333 L / 10,420 | 21,125 B / 236 L / 7,457 | -2,963 (-28.44%) | `6.89%` (`4,123` / `3,968`) -> `5.22%` (`2,702` / `2,626`) |
| **Surface 1 Total** | **62,829 B / 637 L / 20,337** | **43,665 B / 428 L / 14,971** | **-5,366 (-26.39%)** | **Cross-skill overlap:** `4.24%` (`333`/`7,847`) -> `3.79%` (`203`/`5,363`, `-39.04%` shared) |

### 7.3 Interactive Gate Non-Echo Coverage (`2/5 -> 5/5`)

| Gate Identifier | Source File | Wave 1 No-Reprint / Est Tokens | Wave 2 No-Reprint / Est Tokens | Delta Est Tokens (%) |
| --- | --- | ---: | ---: | ---: |
| `apply-wave:step_0_explore_first_gate` | `skills/apply-wave/SKILL.md` | **no** / 704 | **yes** / 526 | -178 (-25.28%) |
| `apply-wave:pre_step_1_execution_plan_gate` | `skills/apply-wave/SKILL.md` | **no** / 579 | **yes** / 446 | -133 (-22.97%) |
| `apply-wave:step_4_commit_plan_gate` | `skills/apply-wave/SKILL.md` | **yes** / 2,230 | **yes** / 1,749 | -481 (-21.57%) |
| `plan-waves:tier_1_2_explore_first_gate` | `skills/plan-waves/SKILL.md` | **no** / 561 | **yes** / 444 | -117 (-20.86%) |
| `plan-waves:tier_1_2_commit_plan_gate` | `skills/plan-waves/SKILL.md` | **yes** / 775 | **yes** / 692 | -83 (-10.71%) |
| **Total (5 Gates)** | — | **2/5** (`3` uncovered) / **4,849** | **5/5** (`0` uncovered) / **3,857** | **-992 (-20.46%)** |

### 7.4 Hardened Effectiveness-First Invariants (**14/14 PASS**)

- **Expanded Anchor Coverage (`12 -> 14`):** Added `apply-wave:pre_step_1_overlap_and_tier_stop` (overlapping files / ambiguous ordering, tier overrides, and Pre-Step 1 confirmation stop) and `plan-waves:tier_3_split_step_4_sync` (synchronized Tier 3 summary with auto-commit vs. approve + SHAs / no reprint).
- **Hardened Commit Plan Approval Anchor:** Broadened `plan-waves:commit_plan_approval_and_no_reprint` regex to match both `Never run \`git commit\`` and `Never run \`git add\` or \`git commit\`` phrasings.
- **5/5 Gate Non-Echo Enforcement:** `evaluate_check` in [`tests/token_benchmark.py`](../../tests/token_benchmark.py) now fails `--check` whenever `gates_without_no_reprint_rule > 0` (reporting each offending gate name), verified by negative mutation tests in [`tests/test_token_benchmark.py`](../../tests/test_token_benchmark.py).

---

## 8. Wave 3 Results (Compact CLI & Validation Churn Trim)

Wave 3 (`epic-1-token-efficiency-wave-3-cli-and-validation-trim`, Phases 1 & 2) introduced hybrid auto-compact (`N > 10`) Markdown summaries, deduplicated `list` output, repo-relative mutation lines, and inline `add --validate` / `summary --validate` in `decisions.py` (Phase 1), then pruned unchanged-state validation calls and verbose `openspec status/list --json` dumps across `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` (Phase 2) while preserving all **14/14** structural anchors, **5/5** gate non-echo rules (`0` uncovered), and all mandatory safety boundaries.

> **Note:** Sections 1–7 above remain preserved verbatim as the historical Wave 1 and Wave 2 records.

### 8.1 Wave 2 -> Wave 3 4-Surface Summary (and Wave 1 -> Wave 3 Cumulative)

| Surface | Wave 1 Est Tokens | Wave 2 Est Tokens | Wave 3 Est Tokens | Wave 2 -> Wave 3 Delta | Wave 1 -> Wave 3 Cumulative | Notes |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **Surface 1: Skill Prompts** (`surface_1_skills`) | 20,337 | 14,971 | 14,906 | -65 (-0.43%) | -5,431 (-26.71%) | `43,665 -> 43,477` B; `428 -> 425` L; `apply-wave` `7,514 -> 7,531` (`+17`), `plan-waves` `7,457 -> 7,375` (`-82`) |
| **Surface 2: CLI & Validation** (`surface_2_cli`) | 9,241 | 9,241 | 4,705 | -4,536 (-49.09%) | -4,536 (-49.09%) | `28,528 -> 16,316` B (`-42.81%`); static lifecycle refs `40 -> 33` (`-17.50%`) |
| **Surface 3: Subagent Payloads** (`surface_3_subagents`) | 1,913 | 1,443 | 1,448 | +5 (+0.35%) | -465 (-24.31%) | `4,566 -> 4,565` B (`29` L); Step 1 `863 -> 868`, Step 2 `580 -> 580`; sim PASS=`255`, FAIL=`333` |
| **Surface 4: Interactive Gates** (`surface_4_gates`) | 4,849 | 3,857 | 3,834 | -23 (-0.60%) | -1,015 (-20.93%) | `11,577 -> 11,496` B (`104` L); **5/5** gates enforce no-reprint (`0` uncovered) |

### 8.2 Synthetic `decisions.py` CLI Output Breakdown (`N = 5, 20, 50`)

| `N` Decisions | Wave 2 `summary` (`B / L / tok`) | Wave 3 `summary` (`B / L / tok`) | `summary` Delta | Wave 2 `list` (`B / L / tok`) | Wave 3 `list` (`B / L / tok`) | `list` Delta | Combined Delta |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **5** | 1,333 / 19 / 450 | 1,108 / 9 / 335 | -115 (-25.56%) | 697 / 7 / 219 | 450 / 6 / 137 | -82 (-37.44%) | -197 (-29.45%) |
| **20** | 5,155 / 64 / 1,736 | 2,576 / 24 / 721 | -1,015 (-58.47%) | 2,479 / 22 / 740 | 1,693 / 21 / 508 | -232 (-31.35%) | -1,247 (-50.36%) |
| **50** | 12,810 / 154 / 4,311 | 6,301 / 54 / 1,751 | -2,560 (-59.38%) | 6,054 / 52 / 1,785 | 4,188 / 51 / 1,253 | -532 (-29.80%) | -3,092 (-50.72%) |
| **Sum** | **19,298 / 237 / 6,497** | **9,985 / 87 / 2,807** | **-3,690 (-56.80%)** | **9,230 / 81 / 2,744** | **6,331 / 78 / 1,898** | **-846 (-30.83%)** | **-4,536 (-49.09%)** |

### 8.3 Static Lifecycle Command Ref Reductions (`Wave 1 -> Wave 2 -> Wave 3`)

| Command Pattern | Wave 1 (`apply` / `plan` / Total) | Wave 2 (`apply` / `plan` / Total) | Wave 3 (`apply` / `plan` / Total) | Wave 2 -> Wave 3 Delta | Wave 1 -> Wave 3 Cumulative |
| --- | ---: | ---: | ---: | ---: | ---: |
| `decisions.py validate` | 12 / 7 / **19** | 10 / 5 / **15** | 7 / 2 / **9** | -6 (-40.00%) | -10 (-52.63%) |
| `openspec validate` | 8 / 8 / **16** | 8 / 7 / **15** | 8 / 7 / **15** | 0 (0.00%) | -1 (-6.25%) |
| `openspec status` | 1 / 3 / **4** | 1 / 3 / **4** | 1 / 2 / **3** | -1 (-25.00%) | -1 (-25.00%) |
| `openspec list` | 1 / 5 / **6** | 1 / 5 / **6** | 1 / 5 / **6** | 0 (0.00%) | 0 (0.00%) |
| **Total Static Refs** | **22 / 23 / 45** | **20 / 20 / 40** | **17 / 16 / 33** | **-7 (-17.50%)** | **-12 (-26.67%)** |

- **Call-site churn pruned:** Replaced separate post-`add` `decisions.py validate` calls (`apply-wave` Steps 0 & 4, `plan-waves` post-approval) with `add ... --validate`, switched `openspec status --change` and `openspec list` from `--json` to concise plain output (dropping per-child `openspec status --json` loops), removed redundant pre-`sync` / pre-`--all` / unchanged-Step-1 validates, and switched spec validation to `openspec validate --specs --strict --report findings` (conditional on spec sync in `plan-waves`).
- **Preserved invariants:** **14/14** Effectiveness-First structural anchors PASS, **5/5** interactive gates enforce no-reprint (`0` uncovered), Step 2 independent `decisions.py validate --change <phase> --strict` and Step 3 `--all --strict` / `--specs --strict` / `--archived` remain untouched, and all 4 lifecycle command buckets remain `> 0`.

---

## 9. Wave 4 Results & Final Full-Epic Audit (Wave 1 -> Wave 4)

Wave 4 (`epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`, Phases 1 & 2) standardized the inline-vs-concrete-path context boundary and 5-field Step 1 implementer return schema, replaced symmetric Step 2 Markdown tables with an asymmetric plain-key `VERDICT: PASS` vs. structured `[GAP-k]` `VERDICT: FAIL` contract and lean retry-loop hygiene with mandatory full-suite (non-delta-only) re-verification (Phase 1), then upgraded `tests/token_benchmark.py` and `tests/test_token_benchmark.py` with Wave 4 verifier fixtures, `pass_to_fail_ratio` (`<= 0.55`), and **16/16** Effectiveness-First structural anchors (`+2` Wave 4 invariants) and committed the final refreshed [`docs/benchmarks/token-baseline.json`](token-baseline.json) (Phase 2).

> **Note:** Sections 1–8 above remain preserved verbatim as the historical Wave 1–3 records.

### 9.1 Wave 3 -> Wave 4 4-Surface Summary

| Surface | Wave 3 Est Tokens | Wave 4 Est Tokens | Wave 3 -> Wave 4 Delta | Notes |
| --- | ---: | ---: | ---: | --- |
| **Surface 1: Skill Prompts** (`surface_1_skills`) | 14,906 | 14,875 | -31 (-0.21%) | `43,477 -> 43,067` B (`-0.94%`); `425 -> 421` L (`-0.94%`); `apply-wave` `7,531 -> 7,500` (`-31`), `plan-waves` `7,375 -> 7,375` (`+0`) |
| **Surface 2: CLI & Validation** (`surface_2_cli`) | 4,705 | 4,705 | +0 (+0.00%) | `16,316` B unchanged; static lifecycle refs `33 -> 32` (`-1`, `-3.03%`: `apply-wave` `17 -> 16` via `decisions.py validate` `9 -> 8`) |
| **Surface 3: Subagent Payloads** (`surface_3_subagents`) | 1,448 | 1,417 | -31 (-2.14%) | `4,565 -> 4,155` B (`-8.98%`); `29 -> 25` L; Step 1 `868 -> 756` (`-112`), Step 2 `580 -> 661` (`+81`); sim PASS `255 -> 143`, FAIL `333 -> 310`, `pass_to_fail_ratio` `0.7658 -> 0.4613` |
| **Surface 4: Interactive Gates** (`surface_4_gates`) | 3,834 | 3,693 | -141 (-3.68%) | `11,496 -> 10,990` B (`-4.40%`); `104` L; `apply-wave:pre_step_1_execution_plan_gate` `446 -> 305` (`-141`, `-31.61%`); **5/5** gates enforce no-reprint |

### 9.2 Surface 3 Simulated Verifier Asymmetry (`Wave 1–3 -> Wave 4`)

| Verifier Metric | Wave 1–3 (`Markdown Table`) | Wave 4 (`Asymmetric Plain-Key / [GAP-k]`) | Delta | Notes |
| --- | ---: | ---: | ---: | --- |
| **Simulated `VERDICT: PASS`** | 255 est_tokens (`779` B, `20` L) | **143 est_tokens** (`405` B, `10` L) | **-112 (-43.92%)** | Plain `Key:` lines with explicit task IDs, requirement counts, `decisions.py validate` exit 0, checks, `Gaps: None`; zero `\| --- \|` tables |
| **Simulated `VERDICT: FAIL`** | 333 est_tokens (`1,006` B, `22` L) | **310 est_tokens** (`928` B, `11` L) | **-23 (-6.91%)** | PASS-row table omitted; structured `[GAP-1]` & `[GAP-2]` 5-field pipe lines (`<task/req> \| <file:line> \| <expected vs observed> \| <minimal fix hint> \| <verify cmd>`) |
| **`pass_to_fail_ratio`** | `0.7658` (`76.58%`) | **`0.4613` (`46.13%`)** | **-0.3045 (-39.76%)** | Enforced `<= 0.55` in `tests/test_token_benchmark.py`; `PASS` is strictly smaller than `FAIL` |

### 9.3 Final Cumulative Full-Epic Comparison (`Wave 1 -> Wave 2 -> Wave 3 -> Wave 4`)

| Surface / Metric | Wave 1 Baseline | Wave 2 | Wave 3 | Wave 4 Final | Cumulative Delta (`Wave 1 -> Wave 4`) | Key Outcome |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **Surface 1: Skill Prompts** (`est_tokens`) | 20,337 | 14,971 | 14,906 | **14,875** | **-5,462 (-26.86%)** | `62,829 -> 43,067` B (`-31.45%`), `637 -> 421` L (`-33.91%`), `0` `references/*.md` files |
| — `skills/apply-wave/SKILL.md` | 9,917 | 7,514 | 7,531 | **7,500** | **-2,417 (-24.37%)** | `31,592 -> 22,148` B (`-29.89%`), `304 -> 188` L (`-38.16%`) |
| — `skills/plan-waves/SKILL.md` | 10,420 | 7,457 | 7,375 | **7,375** | **-3,045 (-29.22%)** | `31,237 -> 20,919` B (`-33.03%`), `333 -> 233` L (`-30.03%`) |
| — Cross-skill shared 6-shingles | 333 (`4.24%`) | 203 (`3.79%`) | 204 (`3.81%`) | **203 (`3.82%`)** | **-130 (-39.04%)** | Deduplicated overlapping policies & Tier 3 diagram echo |
| **Surface 2: CLI & Validation** (`est_tokens`) | 9,241 | 9,241 | 4,705 | **4,705** | **-4,536 (-49.09%)** | `28,528 -> 16,316` B (`-42.81%`) across `N=5, 20, 50` `decisions.py` outputs |
| — Static lifecycle command refs | 45 | 40 | 33 | **32** | **-13 (-28.89%)** | `45 -> 33` in Wave 3 (`-26.67%`), `33 -> 32` in Wave 4 (`decisions.py validate` `19 -> 8`, `openspec validate` `16 -> 15`, `openspec status` `4 -> 3`, `openspec list` `6 -> 6`) |
| **Surface 3: Subagent Contracts** (`est_tokens`) | 1,913 | 1,443 | 1,448 | **1,417** | **-496 (-25.93%)** | `6,428 -> 4,155` B (`-35.36%`), `50 -> 25` L (`-50.00%`); Step 1 `1,122 -> 756` (`-32.62%`), Step 2 `791 -> 661` (`-16.43%`) |
| — Simulated `PASS` / `FAIL` (`ratio`) | 255 / 333 (`0.7658`) | 255 / 333 (`0.7658`) | 255 / 333 (`0.7658`) | **143 / 310 (`0.4613`)** | **PASS -43.92% / FAIL -6.91%** | Asymmetric plain-key `PASS` vs. `[GAP-k]` `FAIL`; `pass_to_fail_ratio` `-39.76%` (`<= 0.55`) |
| **Surface 4: Interactive Gates** (`est_tokens`) | 4,849 | 3,857 | 3,834 | **3,693** | **-1,156 (-23.84%)** | `15,736 -> 10,990` B (`-30.16%`), `177 -> 104` L (`-41.24%`) |
| — Interactive no-reprint gate coverage | **2/5** (`3` uncovered) | **5/5** (`0` uncovered) | **5/5** (`0` uncovered) | **5/5** (`0` uncovered) | **+3 gates (100% coverage)** | Enforced as a hard failure inside `token_benchmark.py --check` |
| **Effectiveness-First Invariants** | **12/12** PASS | **14/14** PASS | **14/14** PASS | **16/16** PASS | **+4 anchors (0 missing)** | Added Wave 4 `step_1_2_path_referenced_handoff` & `step_2_asymmetric_verifier_and_full_reverify` |

### 9.4 Final Verification Guardrails (`16/16` PASS, `5/5` Gate Non-Echo)

- **Added Wave 4 Anchors (`14 -> 16`):**
  - `apply-wave:step_1_2_path_referenced_handoff`: guards the concrete-path / never-paste context boundary (`concrete path`, `never paste ... prose`) and 5-field Step 1 implementer return (`Tasks`, `Files`, `Checks`, `Decisions`, `Blockers`).
  - `apply-wave:step_2_asymmetric_verifier_and_full_reverify`: guards compact plain-key `VERDICT: PASS` (no Markdown prose tables), structured `[GAP-k]` `VERDICT: FAIL`, and mandatory full-suite (non-delta-only) independent re-verification.
- **Preserved Invariants:** `skills/*` remained untouched throughout Phase 2, `0` `references/*.md` files were introduced, all 5 interactive stop/approval gates enforce post-confirmation non-echo rules (`0` uncovered), and multi-harness plugin validation and Codex packaging remain green without bundling `docs/`.
