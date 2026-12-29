#!/usr/bin/env python3
"""Zero-dependency 4-surface token-footprint benchmark and regression gate CLI."""

from __future__ import annotations

import argparse
from collections import Counter
import contextlib
import importlib.util
import io
import json
import math
from pathlib import Path
import re
import sys
import tempfile
from typing import Any

SCHEMA_VERSION = "1.0"
DEFAULT_WARN_PCT = 2.0
DEFAULT_FAIL_PCT = 5.0
DEFAULT_BASELINE_REL = Path("docs/benchmarks/token-baseline.json")

_TOKEN_RE = re.compile(r"\w+|[^\w\s]")
_ALNUM_WORD_RE = re.compile(r"[a-z0-9]+")
_FENCE_RE = re.compile(r"^\s*(```+|~~~+)")
_H2_RE = re.compile(r"^##\s+(.+?)\s*$")
_NO_REPRINT_RE = re.compile(
    r"(?:do\s+\*{0,2}not\*{0,2}\s+reprint|no[- ]reprint|non[- ]echo|without\s+reprinting|do\s+\*{0,2}not\*{0,2}\s+echo|never\s+reprint)",
    re.IGNORECASE,
)

_LIFECYCLE_COMMAND_PATTERNS: dict[str, re.Pattern[str]] = {
    "decisions_validate": re.compile(r"(?:decisions\.py|\$DECISIONS_CLI)\s+validate\b"),
    "openspec_validate": re.compile(r"\bopenspec\s+validate\b"),
    "openspec_status": re.compile(r"\bopenspec\s+status\b"),
    "openspec_list": re.compile(r"\bopenspec\s+list\b"),
}

_OPENSPEC_CALL_RE = re.compile(
    r"\bopenspec\s+(?:status|list|validate|instructions|archive|new|show|update|sync|store)\b"
)
_DECISIONS_CALL_RE = re.compile(
    r"(?:decisions\.py|\$DECISIONS_CLI)\b[^\n;|&]*?\b(?:add|get|list|update|delete|validate|promote|sync|summary)\b"
)
_MARKDOWN_TURN_RE = re.compile(
    r"^\s*(?:#{1,3}\s*(?:User|Human|Assistant|Agent|Model|Turn\s*\d+|System)\b|(?:User|Human|Assistant|Agent|Model)\s*:|\*\*(?:User|Human|Assistant|Agent|Model)\*\*\s*:?)",
    re.IGNORECASE,
)

_SYNTHETIC_NS = (5, 20, 50)
_SYNTHETIC_STAGES = (
    "explore",
    "planning",
    "dispatch",
    "implementation",
    "verification",
    "commit",
)

# Anchor rules for Effectiveness-First verification (D-005).
_APPLY_FLOW_ANCHORS: tuple[tuple[str, tuple[tuple[str, re.Pattern[str]], ...]], ...] = (
    (
        "explore_first_gate",
        (
            ("Explore-First Gate header", re.compile(r"Explore(?:-First)?\s+Gate", re.IGNORECASE)),
            ("auto-proceed criteria", re.compile(r"Auto-proceed", re.IGNORECASE)),
            ("openspec-explore trigger", re.compile(r"openspec-explore")),
            ("hard-stop trigger", re.compile(r"HARD STOP", re.IGNORECASE)),
        ),
    ),
    (
        "model_tier_policy",
        (
            ("Model Tier Policy section", re.compile(r"Model Tier Policy", re.IGNORECASE)),
            ("model_policy.py CLI integration", re.compile(r"(?:model_policy\.py|\$POLICY_CLI)")),
            ("Hydrogen lower-tier model", re.compile(r"\bHydrogen\b")),
            ("flash lower-tier dispatch", re.compile(r"\bflash\b")),
            ("Neon higher-tier model", re.compile(r"\bNeon\b")),
            ("inherit/pro higher-tier dispatch", re.compile(r"\b(?:inherit|pro)\b")),
            (
                "abstract-tier fallback rule",
                re.compile(r"flash_lite[^\n]*flash[^\n]*pro[^\n]*inherit", re.IGNORECASE),
            ),
        ),
    ),
    (
        "step_2_independent_verdict",
        (
            ("independent verifier requirement", re.compile(r"independent\b[^\n]*verifier", re.IGNORECASE)),
            ("VERDICT: PASS token", re.compile(r"VERDICT:\s*PASS")),
            ("VERDICT: FAIL token", re.compile(r"VERDICT:\s*FAIL")),
            (
                "strict decisions validation",
                re.compile(r"(?:decisions\.py|\$DECISIONS_CLI)\s+validate\b[^\n]*--strict"),
            ),
        ),
    ),
    (
        "step_3_archive_and_decision_sync",
        (
            ("phase archive command/skill", re.compile(r"(?:openspec\s+archive\b|openspec-archive-change)")),
            ("decisions.py sync", re.compile(r"(?:decisions\.py|\$DECISIONS_CLI)\s+sync\b")),
        ),
    ),
    (
        "step_4_commit_denylist_and_no_reprint",
        (
            ("Commit Plan contract", re.compile(r"Commit Plan")),
            (
                "manifests/lockfiles denylist",
                re.compile(r"manifests?\s*(?:or|/)\s*lockfiles?|package\.json", re.IGNORECASE),
            ),
            ("CI/CD workflow denylist", re.compile(r"CI/CD|workflows", re.IGNORECASE)),
            ("dirty tree denylist", re.compile(r"dirty\s+(?:files|trees?)", re.IGNORECASE)),
            ("Step 4 project model-policy denylist", re.compile(r"openspec/model-policy\.yaml")),
            ("post-approval no-reprint rule", _NO_REPRINT_RE),
        ),
    ),
    (
        "pre_step_1_overlap_and_tier_stop",
        (
            (
                "Pre-Step 1 Execution Plan gate",
                re.compile(r"Pre-Step\s+1[^\n]*Execution Plan", re.IGNORECASE),
            ),
            (
                "overlapping files / ambiguous ordering stop",
                re.compile(r"overlapping\s+files|ambiguous\s+ordering", re.IGNORECASE),
            ),
            ("tier override stop trigger", re.compile(r"tier\s+overrides?", re.IGNORECASE)),
            (
                "ceiling confirmation stop trigger",
                re.compile(r"ceiling[^\n]*requires_confirmation:\s*true", re.IGNORECASE),
            ),
            (
                "HARD STOP confirmation wait",
                re.compile(
                    r"HARD STOP[^\n]*Execution Plan[^\n]*wait\s+for[^\n]*confirmation",
                    re.IGNORECASE,
                ),
            ),
        ),
    ),
    (
        "model_policy_onboarding_and_escalation",
        (
            (
                "first-run onboarding gate",
                re.compile(r"First-run onboarding gate[^\n]*configured:\s*false", re.IGNORECASE),
            ),
            (
                "editable user-global policy path",
                re.compile(r"~/\.config/openspec-flow/model-policy\.yaml"),
            ),
            (
                "strict verifier floor",
                re.compile(
                    r"strict\s+floor[^\n]*never\s+downgrade|Floor\s*\(never\s+downgraded\)",
                    re.IGNORECASE,
                ),
            ),
            (
                "1-fail logic-gap retry step-up",
                re.compile(r"next_band[^\n]*after\s+`?1`?\s+fail", re.IGNORECASE),
            ),
        ),
    ),
    (
        "broken_cli_hard_stops",
        (
            (
                "broken/missing openspec CLI hard stop",
                re.compile(
                    r"(?:missing|broken)[^\n]*openspec[^\n]*CLI[^\n]*(?:HARD STOP|STOP)|openspec[^\n]*CLI[^\n]*(?:missing|broken)[^\n]*(?:HARD STOP|STOP)",
                    re.IGNORECASE,
                ),
            ),
            (
                "unrunnable decisions.py hard stop",
                re.compile(
                    r"(?:HARD STOP|STOP)[^\n]*decisions\.py[^\n]*cannot\s+(?:run|execute)|decisions\.py[^\n]*(?:cannot\s+(?:run|execute)|unrunnable)[^\n]*(?:HARD STOP|STOP)",
                    re.IGNORECASE,
                ),
            ),
        ),
    ),
    (
        "step_1_2_path_referenced_handoff",
        (
            ("concrete path context boundary", re.compile(r"concrete\s+path", re.IGNORECASE)),
            ("never-paste spec/design prose rule", re.compile(r"never\s+paste[^\n]*prose", re.IGNORECASE)),
            ("5-field Step 1 return schema", re.compile(r"5-field\s+return", re.IGNORECASE)),
            ("Blockers return field", re.compile(r"\bBlockers\b")),
        ),
    ),
    (
        "step_2_asymmetric_verifier_and_full_reverify",
        (
            ("compact plain-key PASS", re.compile(r"Plain\s+`?Key:`?\s+lines", re.IGNORECASE)),
            ("no Markdown prose tables on PASS", re.compile(r"no\s+Markdown[^\n]*tables", re.IGNORECASE)),
            ("structured [GAP-k] FAIL schema", re.compile(r"\[GAP-k\]")),
            (
                "mandatory full-suite non-delta-only re-verification",
                re.compile(r"full-suite[^\n]*non-delta-only", re.IGNORECASE),
            ),
        ),
    ),
    (
        "interactive_gate_prompting",
        (
            ("Interactive Gate Prompting policy", re.compile(r"Interactive Gate Prompting", re.IGNORECASE)),
            (
                "native interactive question tool preference",
                re.compile(r"ask_question[^\n]*AskUserQuestion[^\n]*question[^\n]*request_user_input"),
            ),
            ("plain-text fallback", re.compile(r"plain-text\s+fallback", re.IGNORECASE)),
            ("terminal-action framing", re.compile(r"Terminal actions only", re.IGNORECASE)),
            ("(Recommended) option 1 prefix", re.compile(r"\(Recommended\)")),
        ),
    ),
    (
        "conditional_commit_plan_chaining",
        (
            (
                "conditional next-change chaining option",
                re.compile(r"\(Recommended\)\s*Approve,\s*commit,\s*and\s*start\s*<next-change>"),
            ),
            (
                "final-commit fallback without chaining",
                re.compile(r"\(Recommended\)\s*Approve\s*and\s*commit\s*locally"),
            ),
            ("leave uncommitted terminal option", re.compile(r"Leave\s+changes\s+uncommitted\s+for\s+now")),
        ),
    ),
    (
        "flow_config_and_user_manual",
        (
            ("flow_config.py CLI integration", re.compile(r"(?:flow_config\.py|\$FLOW_CONFIG_CLI)")),
            (
                "flow-config.yaml layered config",
                re.compile(r"~/\.config/openspec-flow/flow-config\.yaml"),
            ),
            (
                "flow_config.py hard stop",
                re.compile(
                    r"(?:HARD STOP|STOP)[^\n]*flow_config\.py[^\n]*cannot\s+(?:run|execute)",
                    re.IGNORECASE,
                ),
            ),
            (
                "Step 2 User's Manual Sync section",
                re.compile(r"Step\s+2:\s*User's\s+Manual\s+Sync", re.IGNORECASE),
            ),
            (
                "detect-docs brownfield/greenfield template adoption",
                re.compile(r"detect-docs[^\n]*brownfield[^\n]*greenfield", re.IGNORECASE),
            ),
            (
                "internal-only auto-skip rule",
                re.compile(r"exclude_internal:\s*true[^\n]*internal-only[^\n]*auto-skip", re.IGNORECASE),
            ),
            (
                "Step 3 verifier Manual: audit line",
                re.compile(
                    r"Manual:\s*PASS[^\n]*Manual:\s*SKIP\s+verified\s*\(internal-only\|off\)",
                    re.IGNORECASE,
                ),
            ),
            ("Step 5 openspec/flow-config.yaml denylist", re.compile(r"openspec/flow-config\.yaml")),
            ("Step 5 template_path denylist", re.compile(r"template_path")),
        ),
    ),
    (
        "subagent_role_instructions_and_manual_guardrails",
        (
            (
                "up-front flow_config.py resolve",
                re.compile(
                    r"Up-front\s+resolve[^\n]*(?:flow_config\.py|\$FLOW_CONFIG_CLI)\s+resolve[^\n]*subagents\.\{implementer,doc_writer,verifier\}",
                    re.IGNORECASE,
                ),
            ),
            (
                "role-instruction injection for implementer/doc_writer/verifier",
                re.compile(
                    r"implementer`?\s*\(Step\s+1\s+and\s+Step\s+3\s+fix-retry\),\s*`?doc_writer`?\s*\(Step\s+2\),\s*and\s*`?verifier`?\s*\(Step\s+3\)",
                    re.IGNORECASE,
                ),
            ),
            (
                "Step 1/3 fix-retry subagents.implementer injection",
                re.compile(r"resolved\s+`?subagents\.implementer`?\s+role\s+instructions", re.IGNORECASE),
            ),
            (
                "Step 2 subagents.doc_writer injection",
                re.compile(r"resolved\s+`?subagents\.doc_writer`?\s+role\s+instructions", re.IGNORECASE),
            ),
            (
                "Step 3 subagents.verifier injection",
                re.compile(r"resolved\s+`?subagents\.verifier`?\s+role\s+instructions", re.IGNORECASE),
            ),
            (
                "Step 3 fix-retry implementer instruction handoff",
                re.compile(
                    r"Pass\s+fix\s+subagent[^\n]*resolved\s+`?subagents\.implementer`?\s+role\s+instructions",
                    re.IGNORECASE,
                ),
            ),
            (
                "path-referenced resolved_path file handoff",
                re.compile(
                    r"strictly\s+by\s+concrete\s+`?resolved_path`?\s*\(never\s+pasting\s+file\s+contents\)",
                    re.IGNORECASE,
                ),
            ),
            (
                "explicit gate precedence rule",
                re.compile(
                    r"gate\s+precedence[^\n]*MUST\s+NOT\s+weaken\s+mandatory[^\n]*gates",
                    re.IGNORECASE,
                ),
            ),
            (
                "Step 2 end-user-only manual boundary",
                re.compile(
                    r"End-user-only\s+boundary[^\n]*Prohibit\s+internal\s+source/module\s+file\s+paths[^\n]*unless\s+explicitly\s+overridden\s+by\s+`?template_path`?\s+or\s+resolved\s+`?subagents\.doc_writer`?\s+instructions",
                    re.IGNORECASE,
                ),
            ),
            (
                "Step 3 verifier override context",
                re.compile(r"override:\s*none\s*\|\s*template_path\s*\|\s*doc_writer", re.IGNORECASE),
            ),
            (
                "Step 3 verifier leakage audit",
                re.compile(
                    r"flagging\s+unpermitted\s+internal\s+implementation-detail\s+leakage[^\n]*unless\s+explicitly\s+overridden\s+by\s+`?template_path`?\s+or\s+resolved\s+`?doc_writer`?\s+instructions",
                    re.IGNORECASE,
                ),
            ),
            (
                "Step 3 Manual: leaked internals [GAP-k] FAIL",
                re.compile(
                    r"\[GAP-k\][^\n]*unpermitted\s+leaked\s+internals\s+under\s+`?Manual:`?[^\n]*VERDICT:\s*FAIL",
                    re.IGNORECASE,
                ),
            ),
            (
                "Step 5 subagents.*.files Commit Plan denylist",
                re.compile(r"configured\s+project\s+`?subagents\.\*\.files`?\s+paths", re.IGNORECASE),
            ),
        ),
    ),
)

_PLAN_WAVES_ANCHORS: tuple[tuple[str, tuple[tuple[str, re.Pattern[str]], ...]], ...] = (
    (
        "three_tier_cascade",
        (
            ("Tier 1 Epic", re.compile(r"Tier\s*1[^\n]*Epic", re.IGNORECASE)),
            ("Tier 2 Wave", re.compile(r"Tier\s*2[^\n]*Wave", re.IGNORECASE)),
            ("Tier 3 Phase", re.compile(r"Tier\s*3[^\n]*Phase", re.IGNORECASE)),
        ),
    ),
    (
        "naming_contract",
        (
            ("Naming Contract section", re.compile(r"Naming Contract", re.IGNORECASE)),
            ("epic-<E>-<short-name> template", re.compile(r"epic-<E>-<short-name>")),
            ("wave-1 reset rule", re.compile(r"wave-1")),
            ("reset phrasing", re.compile(r"\breset", re.IGNORECASE)),
            ("<wave-prefix> verbatim rule", re.compile(r"<wave-prefix>")),
        ),
    ),
    (
        "explore_first_gate",
        (
            ("Explore-First Gate header", re.compile(r"Explore-First Gate", re.IGNORECASE)),
            ("openspec-explore default", re.compile(r"openspec-explore")),
            ("fast-path exception", re.compile(r"fast-path", re.IGNORECASE)),
            ("confirmation stop", re.compile(r"(?:STOP|confirm)", re.IGNORECASE)),
        ),
    ),
    (
        "proposal_only_handoffs",
        (
            ("proposal-only handoff rule", re.compile(r"proposal-only", re.IGNORECASE)),
            (
                "prohibition on speculative child specs/design/tasks",
                re.compile(
                    r"Do\s+\*{0,2}NOT\*{0,2}\s+(?:create|write)\s+`?specs/`?,\s*`?design\.md`?",
                    re.IGNORECASE,
                ),
            ),
        ),
    ),
    (
        "decision_tracking_and_promotion",
        (
            ("decisions.py reference", re.compile(r"decisions\.py")),
            ("session promotion (--from-session)", re.compile(r"promote[^\n]*--from-session|--from-session[^\n]*promote")),
        ),
    ),
    (
        "commit_plan_approval_and_no_reprint",
        (
            ("Commit Plan requirement", re.compile(r"Commit Plan")),
            (
                "mandatory approval before git commit",
                re.compile(
                    r"Never\s+run\s+(?:`?git\s+add`?\s+or\s+)?`?git\s+commit`?[^\n]*approv|before[^\n]*approv[^\n]*git\s+commit",
                    re.IGNORECASE,
                ),
            ),
            ("post-approval no-reprint rule", _NO_REPRINT_RE),
        ),
    ),
    (
        "tier_3_split_step_5_sync",
        (
            ("Tier 3 apply-flow summary", re.compile(r"TIER\s*3[^\n]*apply-flow", re.IGNORECASE)),
            (
                "Tier 3 Step 5 split auto-commit vs approve",
                re.compile(r"Step\s*5:\s*Simple[^\n]*auto-commit[^\n]*approve", re.IGNORECASE),
            ),
            (
                "Tier 3 Step 5 post-approval SHAs and no reprint",
                re.compile(
                    r"approve\s*->\s*SHAs,\s*no(?:\s*\|\r?\n\|\s*|\s+)reprint",
                    re.IGNORECASE,
                ),
            ),
        ),
    ),
    (
        "interactive_gate_prompting",
        (
            ("Interactive Gate Prompting policy", re.compile(r"Interactive Gate Prompting", re.IGNORECASE)),
            (
                "native interactive question tool preference",
                re.compile(r"ask_question[^\n]*AskUserQuestion[^\n]*question[^\n]*request_user_input"),
            ),
            ("plain-text fallback", re.compile(r"plain-text\s+fallback", re.IGNORECASE)),
            ("terminal-action framing", re.compile(r"Terminal actions only", re.IGNORECASE)),
            ("(Recommended) option 1 prefix", re.compile(r"\(Recommended\)")),
        ),
    ),
    (
        "conditional_commit_plan_chaining",
        (
            (
                "conditional next-change chaining option",
                re.compile(r"\(Recommended\)\s*Approve,\s*commit,\s*and\s*start\s*<next-change>"),
            ),
            (
                "final-commit fallback without chaining",
                re.compile(r"\(Recommended\)\s*Approve\s*and\s*commit\s*locally"),
            ),
            ("leave uncommitted terminal option", re.compile(r"Leave\s+changes\s+uncommitted\s+for\s+now")),
        ),
    ),
)


_CONFIGURE_MODELS_ANCHORS: tuple[tuple[str, tuple[tuple[str, re.Pattern[str]], ...]], ...] = (
    (
        "policy_cli_and_hard_stop",
        (
            ("model_policy.py / $POLICY_CLI reference", re.compile(r"(?:model_policy\.py|\$POLICY_CLI)")),
            ("presets subcommand", re.compile(r"\bpresets\b")),
            ("init subcommand", re.compile(r"\binit\b")),
            ("set subcommand", re.compile(r"`set\b|\bset\s+--")),
            ("unset subcommand", re.compile(r"\bunset\b")),
            ("reset subcommand", re.compile(r"\breset\b")),
            ("show subcommand", re.compile(r"`show\b|\bshow\s+--layers")),
            ("diff subcommand", re.compile(r"\bdiff\b")),
            ("validate subcommand", re.compile(r"\bvalidate\b")),
            ("HARD STOP trigger", re.compile(r"HARD STOP", re.IGNORECASE)),
            ("invalid YAML diagnostic", re.compile(r"malformed\s+YAML|invalid\s+active\s+YAML", re.IGNORECASE)),
        ),
    ),
    (
        "dry_run_preview_and_interactive_prompting",
        (
            ("mandatory --dry-run preview rule", re.compile(r"--dry-run")),
            (
                "native interactive question tool preference",
                re.compile(r"ask_question[^\n]*AskUserQuestion[^\n]*question[^\n]*request_user_input"),
            ),
            ("plain-text fallback", re.compile(r"plain-text\s+fallback", re.IGNORECASE)),
            ("post-confirmation non-echo rule", _NO_REPRINT_RE),
        ),
    ),
    (
        "verifier_floor_and_ceiling_guardrails",
        (
            (
                "verifier flagship floor prohibition on flash/flash_lite",
                re.compile(r"never\s+downgrade[^\n]*verifier[^\n]*flash[^\n]*flash_lite", re.IGNORECASE),
            ),
            (
                "verifier prohibition on Helium/Hydrogen",
                re.compile(r"verifier[^\n]*Helium[^\n]*Hydrogen", re.IGNORECASE),
            ),
            (
                "ceiling requires_confirmation cost gate",
                re.compile(r"ceiling[^\n]*requires_confirmation:\s*true", re.IGNORECASE),
            ),
        ),
    ),
    (
        "sparse_project_overrides_and_reset",
        (
            (
                "user-global policy path",
                re.compile(r"~/\.config/openspec-flow/model-policy\.yaml"),
            ),
            (
                "sparse project override path",
                re.compile(r"openspec/model-policy\.yaml"),
            ),
            (
                "unset clean removal guidance",
                re.compile(r"\bunset\b[^\n]*--project", re.IGNORECASE),
            ),
            (
                "reset clean removal guidance",
                re.compile(r"\breset\b[^\n]*--project", re.IGNORECASE),
            ),
        ),
    ),
    (
        "multi_harness_fallback_and_git_discipline",
        (
            (
                "abstract-tier fallback tiers",
                re.compile(r"flash_lite[^\n]*flash[^\n]*pro[^\n]*inherit", re.IGNORECASE),
            ),
            (
                "leave project policy uncommitted by default",
                re.compile(r"uncommitted\s+by\s+default", re.IGNORECASE),
            ),
            (
                "no auto-commit git discipline",
                re.compile(r"Never\s+run\s+`?git\s+add`?\s+or\s+`?git\s+commit`?", re.IGNORECASE),
            ),
        ),
    ),
)

_PLAN_ROADMAP_ANCHORS: tuple[tuple[str, tuple[tuple[str, re.Pattern[str]], ...]], ...] = (
    (
        "explore_first_gate_and_no_reprint",
        (
            ("Explore-First Gate header", re.compile(r"Explore-First\s+Gate", re.IGNORECASE)),
            ("openspec-explore default", re.compile(r"openspec-explore")),
            ("fast-path exception", re.compile(r"fast-path", re.IGNORECASE)),
            ("confirmation stop", re.compile(r"STOP\s+for\s+confirmation", re.IGNORECASE)),
            (
                "native interactive question tool preference",
                re.compile(r"ask_question[^\n]*AskUserQuestion[^\n]*question[^\n]*request_user_input"),
            ),
            ("plain-text fallback", re.compile(r"plain-text\s+fallback", re.IGNORECASE)),
            ("post-alignment non-echo rule", _NO_REPRINT_RE),
        ),
    ),
    (
        "roadmap_cli_and_hard_stop",
        (
            ("roadmap.py / $ROADMAP_CLI reference", re.compile(r"(?:roadmap\.py|\$ROADMAP_CLI)")),
            ("init subcommand", re.compile(r"\binit\b")),
            ("show subcommand", re.compile(r"\bshow\b")),
            ("parking-lot subcommand", re.compile(r"\bparking-lot\b")),
            ("render subcommand", re.compile(r"\brender\b")),
            ("validate --strict subcommand", re.compile(r"\bvalidate\b[^\n]*--strict")),
            ("milestone subcommand group", re.compile(r"\bmilestone\b")),
            ("epic subcommand group", re.compile(r"\bepic\b")),
            ("HARD STOP trigger", re.compile(r"HARD STOP", re.IGNORECASE)),
            ("never hand-edit YAML bypass", re.compile(r"Never\s+hand-edit\s+`?roadmap\.yaml`?", re.IGNORECASE)),
            ("invalid YAML diagnostic", re.compile(r"malformed\s+YAML|invalid\s+active\s+YAML", re.IGNORECASE)),
        ),
    ),
    (
        "parking_lot_active_force_guard",
        (
            ("Parking Lot workflow", re.compile(r"Parking\s+Lot", re.IGNORECASE)),
            ("parking_log provenance", re.compile(r"\bparking_log\b")),
            ("milestone park active guard", re.compile(r"milestone\s+park\b[^\n]*active", re.IGNORECASE)),
            ("epic park active guard", re.compile(r"epic\s+park\b[^\n]*active", re.IGNORECASE)),
            (
                "--force --reason explicit confirmation guard",
                re.compile(r"--force\s+--reason[^\n]*explicit\s+user\s+confirmation", re.IGNORECASE),
            ),
            ("milestone unpark command", re.compile(r"\bmilestone\s+unpark\b")),
            ("epic unpark command", re.compile(r"\bepic\s+unpark\b")),
        ),
    ),
    (
        "general_decision_tracking",
        (
            ("decisions.py / $DECISIONS_CLI reference", re.compile(r"(?:decisions\.py|\$DECISIONS_CLI)")),
            ("--general flag", re.compile(r"--general\b")),
            ("openspec/decisions/_general/ path", re.compile(r"openspec/decisions/_general/")),
            (
                "decisions.py validate --all --strict",
                re.compile(r"(?:decisions\.py|\$DECISIONS_CLI)\s+validate\b[^\n]*--all[^\n]*--strict"),
            ),
        ),
    ),
    (
        "commit_plan_approval_and_no_reprint",
        (
            ("Commit Plan requirement", re.compile(r"Commit Plan")),
            (
                "openspec/ scope discipline",
                re.compile(r"only\s+`?openspec/roadmap/`?\s+and\s+`?openspec/decisions/_general/`?", re.IGNORECASE),
            ),
            (
                "mandatory approval before git commit",
                re.compile(
                    r"Never\s+run\s+(?:`?git\s+add`?\s+or\s+)?`?git\s+commit`?[^\n]*approv",
                    re.IGNORECASE,
                ),
            ),
            (
                "conditional plan-waves chaining option",
                re.compile(r"\(Recommended\)\s*Approve,\s*commit,\s*and\s*start\s*plan-waves\s*for\s*<RE-ID>"),
            ),
            (
                "final-commit fallback without chaining",
                re.compile(r"\(Recommended\)\s*Approve\s*and\s*commit\s*locally"),
            ),
            ("leave uncommitted terminal option", re.compile(r"Leave\s+changes\s+uncommitted\s+for\s+now")),
            ("post-approval no-reprint rule", _NO_REPRINT_RE),
        ),
    ),
)

_CONFIGURE_FLOW_ANCHORS: tuple[tuple[str, tuple[tuple[str, re.Pattern[str]], ...]], ...] = (
    (
        "flow_config_cli_and_hard_stop",
        (
            ("flow_config.py / $FLOW_CONFIG_CLI reference", re.compile(r"(?:flow_config\.py|\$FLOW_CONFIG_CLI)")),
            ("show --layers subcommand", re.compile(r"\bshow\s+--layers\b")),
            ("resolve subcommand", re.compile(r"\bresolve\b")),
            ("init subcommand", re.compile(r"\binit\b")),
            ("set subcommand", re.compile(r"`set\b|\bset\s+--")),
            ("unset subcommand", re.compile(r"\bunset\b")),
            ("reset subcommand", re.compile(r"\breset\b")),
            ("validate subcommand", re.compile(r"\bvalidate\b")),
            ("detect-docs subcommand", re.compile(r"\bdetect-docs\b")),
            ("HARD STOP trigger", re.compile(r"HARD STOP", re.IGNORECASE)),
            (
                "invalid YAML file:line diagnostic",
                re.compile(r"(?:malformed\s+YAML|invalid\s+active\s+YAML)[^\n]*file:line", re.IGNORECASE),
            ),
            (
                "never hand-edit YAML bypass",
                re.compile(r"Never\s+hand-edit\s+YAML\s+to\s+bypass\s+the\s+CLI", re.IGNORECASE),
            ),
        ),
    ),
    (
        "dry_run_preview_and_interactive_prompting",
        (
            ("mandatory --dry-run preview rule", re.compile(r"--dry-run")),
            (
                "native interactive question tool preference",
                re.compile(r"ask_question[^\n]*AskUserQuestion[^\n]*question[^\n]*request_user_input"),
            ),
            ("plain-text fallback", re.compile(r"plain-text\s+fallback", re.IGNORECASE)),
            ("post-confirmation non-echo rule", _NO_REPRINT_RE),
        ),
    ),
    (
        "subagent_roles_playbooks_and_gate_precedence",
        (
            (
                "canonical roles (all, implementer, doc_writer, verifier)",
                re.compile(r"`?all`?\s*[,/]\s*`?implementer`?\s*[,/]\s*`?doc_writer`?\s*[,/]\s*(?:and\s+)?`?verifier`?"),
            ),
            ("Markdown playbook default path", re.compile(r"openspec/instructions/")),
            (
                "layer-aware path-safety boundaries",
                re.compile(r"layer-aware\s+path-safety\s+boundaries", re.IGNORECASE),
            ),
            (
                "path-safety traversal/symlink rejection",
                re.compile(r"reject[^\n]*\.\.[^\n]*symlinks\s+escaping", re.IGNORECASE),
            ),
            (
                "explicit gate precedence rule",
                re.compile(r"gate\s+precedence[^\n]*MUST\s+NOT\s+weaken\s+mandatory[^\n]*gates", re.IGNORECASE),
            ),
            (
                "end-user-only manual override guidance",
                re.compile(r"end-user-only[^\n]*subagents\.doc_writer[^\n]*template_path", re.IGNORECASE),
            ),
        ),
    ),
    (
        "sparse_project_overrides_and_reset",
        (
            (
                "user-global flow-config path",
                re.compile(r"~/\.config/openspec-flow/flow-config\.yaml"),
            ),
            (
                "sparse project override path",
                re.compile(r"openspec/flow-config\.yaml"),
            ),
            (
                "unset clean removal guidance",
                re.compile(r"\bunset\b[^\n]*--project", re.IGNORECASE),
            ),
            (
                "reset clean removal guidance",
                re.compile(r"\breset\b[^\n]*--project", re.IGNORECASE),
            ),
        ),
    ),
    (
        "docs_templates_and_git_discipline",
        (
            ("docs.* setting reference", re.compile(r"\bdocs\.\*")),
            ("detect-docs template workflow", re.compile(r"\bdetect-docs\b")),
            (
                "leave project files uncommitted by default",
                re.compile(r"uncommitted\s+by\s+default", re.IGNORECASE),
            ),
            (
                "no auto-commit git discipline",
                re.compile(r"Never\s+run\s+`?git\s+add`?\s+or\s+`?git\s+commit`?", re.IGNORECASE),
            ),
        ),
    ),
)


def estimate_tokens(text: str) -> int:
    """Estimate token count deterministically using calibrated stdlib regex chunking."""
    if not text:
        return 0
    total = 0
    for tok in _TOKEN_RE.findall(text):
        length = len(tok)
        total += 1 if length <= 6 else math.ceil(length / 4)
    return total


def measure_text(text: str) -> dict[str, int]:
    """Return exact UTF-8 bytes, chars, lines, whitespace words, and est_tokens."""
    return {
        "bytes": len(text.encode("utf-8")),
        "chars": len(text),
        "lines": len(text.splitlines()) if text else 0,
        "words": len(text.split()) if text else 0,
        "est_tokens": estimate_tokens(text),
    }


def _shingles(text: str, k: int = 6) -> list[tuple[str, ...]]:
    words = _ALNUM_WORD_RE.findall(text.lower())
    if len(words) < k:
        return []
    return [tuple(words[i : i + k]) for i in range(len(words) - k + 1)]


def _split_h2_sections(text: str) -> list[dict[str, Any]]:
    """Split Markdown text into ## sections while ignoring headings inside fenced blocks."""
    sections: list[dict[str, Any]] = []
    current_heading = "(preamble)"
    buffer: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for line in text.splitlines(keepends=True):
        fence_match = _FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
                fence_char = ""
                fence_len = 0

        if not in_fence:
            h2_match = _H2_RE.match(line.rstrip("\r\n"))
            if h2_match:
                if buffer or current_heading != "(preamble)":
                    sec_text = "".join(buffer)
                    sec_metrics = measure_text(sec_text)
                    sections.append({"heading": current_heading, "text": sec_text, **sec_metrics})
                current_heading = h2_match.group(1).strip()
                buffer = [line]
                continue

        buffer.append(line)

    if buffer or current_heading != "(preamble)" or not sections:
        sec_text = "".join(buffer)
        sec_metrics = measure_text(sec_text)
        sections.append({"heading": current_heading, "text": sec_text, **sec_metrics})

    return sections


def _discover_skill_files(root: Path) -> list[tuple[str, str, Path]]:
    """Discover SKILL.md and sorted references/*.md files under skills/."""
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return []

    discovered: list[tuple[str, str, Path]] = []
    for skill_dir in sorted((p for p in skills_dir.iterdir() if p.is_dir()), key=lambda p: p.name):
        skill_md = skill_dir / "SKILL.md"
        if skill_md.is_file():
            discovered.append((skill_dir.name, "skill", skill_md))
        refs_dir = skill_dir / "references"
        if refs_dir.is_dir():
            for ref_file in sorted(refs_dir.rglob("*.md"), key=lambda p: p.as_posix()):
                if ref_file.is_file():
                    discovered.append((skill_dir.name, "reference", ref_file))
    return discovered


def analyze_surface_1_skills(root: Path) -> tuple[dict[str, Any], dict[str, str], dict[str, list[dict[str, Any]]]]:
    """Measure Surface 1 (skills, ## sections, and 6-word shingle duplication)."""
    discovered = _discover_skill_files(root)
    files_report: list[dict[str, Any]] = []
    skill_texts: dict[str, str] = {}
    skill_sections: dict[str, list[dict[str, Any]]] = {}
    skill_shingle_sets: dict[str, set[tuple[str, ...]]] = {}

    total_bytes = 0
    total_chars = 0
    total_lines = 0
    total_est_tokens = 0

    for skill_name, kind, path in discovered:
        text = path.read_text(encoding="utf-8")
        rel_path = path.relative_to(root).as_posix()
        metrics = measure_text(text)

        shingles = _shingles(text, k=6)
        counts = Counter(shingles)
        total_shingles = len(shingles)
        repeated_occurrences = sum(c for c in counts.values() if c > 1)
        intra_ratio = round(repeated_occurrences / total_shingles, 6) if total_shingles else 0.0

        raw_sections = _split_h2_sections(text)
        public_sections = [
            {k: v for k, v in sec.items() if k != "text"}
            for sec in raw_sections
        ]

        if kind == "skill":
            skill_texts[skill_name] = text
            skill_sections[skill_name] = raw_sections
            skill_shingle_sets[skill_name] = set(shingles)

        total_bytes += metrics["bytes"]
        total_chars += metrics["chars"]
        total_lines += metrics["lines"]
        total_est_tokens += metrics["est_tokens"]

        files_report.append(
            {
                "path": rel_path,
                "skill": skill_name,
                "kind": kind,
                **metrics,
                "total_shingles": total_shingles,
                "unique_shingles": len(counts),
                "intra_file_duplication_ratio": intra_ratio,
                "sections": public_sections,
            }
        )

    set_apply = skill_shingle_sets.get("apply-flow", set())
    set_plan = skill_shingle_sets.get("plan-waves", set())
    shared_shingles = len(set_apply & set_plan)
    union_shingles = len(set_apply | set_plan)
    cross_ratio = round(shared_shingles / union_shingles, 6) if union_shingles else 0.0

    report = {
        "files": files_report,
        "cross_skill_overlap_ratio": cross_ratio,
        "cross_skill_shared_shingles": shared_shingles,
        "cross_skill_union_shingles": union_shingles,
        "total_bytes": total_bytes,
        "total_chars": total_chars,
        "total_lines": total_lines,
        "total_est_tokens": total_est_tokens,
    }
    return report, skill_texts, skill_sections


def _load_decisions_module(root: Path) -> Any:
    candidate = root / "skills" / "apply-flow" / "scripts" / "decisions.py"
    if not candidate.is_file():
        candidate = Path(__file__).resolve().parent.parent / "skills" / "apply-flow" / "scripts" / "decisions.py"
    if not candidate.is_file():
        raise FileNotFoundError(f"Could not locate decisions.py at {candidate}")
    spec = importlib.util.spec_from_file_location("_bench_decisions", candidate)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module spec from {candidate}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _run_decisions_cmd(decisions_mod: Any, argv: list[str]) -> str:
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
        rc = decisions_mod.main(argv)
    if rc != 0:
        raise RuntimeError(
            f"decisions.py {' '.join(argv)} failed (rc={rc}): {stderr_buf.getvalue().strip()}"
        )
    return stdout_buf.getvalue()


def analyze_surface_2_cli(root: Path, skill_texts: dict[str, str]) -> dict[str, Any]:
    """Measure Surface 2 (synthetic decisions.py N=5/20/50 outputs + lifecycle CLI refs)."""
    decisions_mod = _load_decisions_module(root)
    synthetic_results: list[dict[str, Any]] = []
    synthetic_total_bytes = 0
    synthetic_total_est_tokens = 0

    with tempfile.TemporaryDirectory() as tmp_dir:
        openspec_dir = Path(tmp_dir) / "openspec"
        change_name = "bench-phase"
        (openspec_dir / "changes" / change_name).mkdir(parents=True)

        added = 0
        for target_n in _SYNTHETIC_NS:
            while added < target_n:
                idx = added + 1
                if added % 2 == 0:
                    mode = "attended"
                    actor = "human" if (added % 4 == 0) else "joint"
                else:
                    mode = "unattended"
                    actor = "agent"
                stage = _SYNTHETIC_STAGES[added % len(_SYNTHETIC_STAGES)]
                _run_decisions_cmd(
                    decisions_mod,
                    [
                        "--openspec-dir",
                        str(openspec_dir),
                        "add",
                        "--change",
                        change_name,
                        "--title",
                        f"Decision {idx:02d}: adopt deterministic contract {idx:02d}",
                        "--mode",
                        mode,
                        "--actor",
                        actor,
                        "--stage",
                        stage,
                        "--choice",
                        f"Use deterministic option {idx:02d} with strict schema validation",
                        "--why",
                        f"Preserves Wave {(idx % 4) + 1} repeatability and eliminates ambiguity",
                    ],
                )
                added += 1

            summary_out = _run_decisions_cmd(
                decisions_mod,
                [
                    "--openspec-dir",
                    str(openspec_dir),
                    "summary",
                    "--change",
                    change_name,
                    "--markdown",
                ],
            )
            list_out = _run_decisions_cmd(
                decisions_mod,
                [
                    "--openspec-dir",
                    str(openspec_dir),
                    "list",
                    "--change",
                    change_name,
                ],
            )
            summary_metrics = measure_text(summary_out)
            list_metrics = measure_text(list_out)
            synthetic_total_bytes += summary_metrics["bytes"] + list_metrics["bytes"]
            synthetic_total_est_tokens += summary_metrics["est_tokens"] + list_metrics["est_tokens"]

            synthetic_results.append(
                {
                    "n_decisions": target_n,
                    "summary_markdown": summary_metrics,
                    "list": list_metrics,
                    "combined_bytes": summary_metrics["bytes"] + list_metrics["bytes"],
                    "combined_est_tokens": summary_metrics["est_tokens"] + list_metrics["est_tokens"],
                }
            )

    per_skill_refs: dict[str, dict[str, int]] = {}
    command_totals: dict[str, int] = {key: 0 for key in _LIFECYCLE_COMMAND_PATTERNS}
    for skill_name in sorted(skill_texts):
        text = skill_texts[skill_name]
        counts: dict[str, int] = {}
        for cmd_key, pattern in _LIFECYCLE_COMMAND_PATTERNS.items():
            matched = len(pattern.findall(text))
            counts[cmd_key] = matched
            command_totals[cmd_key] += matched
        counts["total"] = sum(counts.values())
        per_skill_refs[skill_name] = counts

    return {
        "synthetic_decisions": synthetic_results,
        "synthetic_output_total_bytes": synthetic_total_bytes,
        "synthetic_output_total_est_tokens": synthetic_total_est_tokens,
        "static_lifecycle_commands": {
            "per_skill": per_skill_refs,
            "totals": command_totals,
        },
        "static_lifecycle_command_refs": sum(command_totals.values()),
    }


def _find_section(sections: list[dict[str, Any]], heading_prefix: re.Pattern[str]) -> dict[str, Any] | None:
    for sec in sections:
        if heading_prefix.match(sec["heading"]):
            return sec
    return None


def _build_simulated_verifier_payloads() -> tuple[str, str]:
    sim_pass = "\n".join(
        [
            "Tasks: 5/5 PASS (1.1, 1.2, 1.3, 2.1, 2.2)",
            "Specs: 4/4 requirements PASS",
            "Manual: SKIP verified (internal-only)",
            "Workspace: git status/diff clean (planned scope only)",
            "Decisions: decisions.py validate --change bench-phase --strict -> exit 0 (5/5 valid; INDEX.md fresh)",
            "Checks:",
            "- python3 -m unittest discover -s tests -v -> exit 0",
            "- openspec validate bench-phase --strict -> exit 0",
            "- decisions.py validate --strict -> exit 0",
            "Gaps: None",
            "VERDICT: PASS",
        ]
    )

    sim_fail = "\n".join(
        [
            "Tasks: 3/5 PASS (1.1, 1.3, 2.2); 2/5 FAIL (1.2, 2.1)",
            "Specs: 2/4 requirements PASS; 2/4 FAIL",
            "Manual: FAIL (missing docs update for CLI flag)",
            "Workspace: 2 modified files in planned scope",
            "Decisions: decisions.py validate --change bench-phase --strict -> exit 0 (4/4 valid)",
            "Checks:",
            "- python3 -m unittest discover -s tests -v -> exit 1 (1 assertion failed)",
            "- openspec validate bench-phase --strict -> exit 0",
            "- decisions.py validate --change bench-phase --strict -> exit 0",
            "[GAP-1] 1.2 / CLI error exit | tests/token_benchmark.py:815 | Expected stderr error + exit 1 on missing --transcript, observed traceback | Catch OSError and print clean stderr message before return 1 | python3 tests/token_benchmark.py --transcript /missing.jsonl",
            "[GAP-2] 2.1 / Warning band test | tests/test_token_benchmark.py:248 | Missing explicit +3% delta warning test | Add fixture test verifying +3.5% delta prints WARNING and exits 0 | python3 -m unittest tests/test_token_benchmark.py -v",
            "VERDICT: FAIL",
        ]
    )
    return sim_pass, sim_fail


def analyze_surface_3_subagents(skill_sections: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Measure Surface 3 (Step 1/Step 2/Step 3 contract sizes and simulated PASS/FAIL payloads)."""
    apply_sections = skill_sections.get("apply-flow", [])
    step_1_sec = _find_section(apply_sections, re.compile(r"^Step\s+1\b", re.IGNORECASE))
    step_2_sec = _find_section(apply_sections, re.compile(r"^Step\s+2\b", re.IGNORECASE))
    step_3_sec = _find_section(apply_sections, re.compile(r"^Step\s+3\b", re.IGNORECASE))

    step_1_metrics = (
        {k: v for k, v in step_1_sec.items() if k != "text"}
        if step_1_sec is not None
        else {"heading": "Step 1 (missing)", **measure_text("")}
    )
    step_2_metrics = (
        {k: v for k, v in step_2_sec.items() if k != "text"}
        if step_2_sec is not None
        else {"heading": "Step 2 (missing)", **measure_text("")}
    )
    step_3_metrics = (
        {k: v for k, v in step_3_sec.items() if k != "text"}
        if step_3_sec is not None
        else {"heading": "Step 3 (missing)", **measure_text("")}
    )

    sim_pass_text, sim_fail_text = _build_simulated_verifier_payloads()
    sim_pass_metrics = measure_text(sim_pass_text)
    sim_fail_metrics = measure_text(sim_fail_text)
    pass_to_fail_ratio = (
        round(sim_pass_metrics["est_tokens"] / sim_fail_metrics["est_tokens"], 4)
        if sim_fail_metrics["est_tokens"] > 0
        else 0.0
    )

    return {
        "step_1_contract": step_1_metrics,
        "step_2_contract": step_2_metrics,
        "step_3_contract": step_3_metrics,
        "contract_total_bytes": (
            step_1_metrics["bytes"] + step_2_metrics["bytes"] + step_3_metrics["bytes"]
        ),
        "contract_total_est_tokens": (
            step_1_metrics["est_tokens"]
            + step_2_metrics["est_tokens"]
            + step_3_metrics["est_tokens"]
        ),
        "simulated_pass_payload": sim_pass_metrics,
        "simulated_fail_payload": sim_fail_metrics,
        "pass_to_fail_ratio": pass_to_fail_ratio,
    }


def _slice_between(
    text: str,
    start_re: re.Pattern[str],
    end_re: re.Pattern[str] | None = None,
) -> tuple[bool, str]:
    lines = text.splitlines(keepends=True)
    start_idx: int | None = None
    for idx, line in enumerate(lines):
        if start_re.search(line):
            start_idx = idx
            break
    if start_idx is None:
        return False, ""

    end_idx = len(lines)
    if end_re is not None:
        for idx in range(start_idx + 1, len(lines)):
            if end_re.search(lines[idx]):
                end_idx = idx
                break
    return True, "".join(lines[start_idx:end_idx])


def analyze_surface_4_gates(skill_sections: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Measure Surface 4 (interactive stop/approval gates and no-reprint coverage)."""
    apply_sections = skill_sections.get("apply-flow", [])
    plan_sections = skill_sections.get("plan-waves", [])

    step_0 = _find_section(apply_sections, re.compile(r"^Step\s+0\b", re.IGNORECASE))
    step_1 = _find_section(apply_sections, re.compile(r"^Step\s+1\b", re.IGNORECASE))
    step_5 = _find_section(apply_sections, re.compile(r"^Step\s+5\b", re.IGNORECASE))
    plan_explore = _find_section(plan_sections, re.compile(r"^Explore-First Gate\b", re.IGNORECASE))
    plan_commit = _find_section(
        plan_sections, re.compile(r"^Validation,\s*Commit Plan\b", re.IGNORECASE)
    )

    gate_specs: list[tuple[str, str, bool, str]] = []

    if step_0 is not None:
        found, chunk = _slice_between(
            step_0["text"],
            re.compile(r"Explore-First Gate", re.IGNORECASE),
            re.compile(r"^\s*4\.\s+\*\*If\s+`?isPlanningComplete", re.IGNORECASE),
        )
        gate_specs.append(("apply-flow:step_0_explore_first_gate", "skills/apply-flow/SKILL.md", found, chunk))
    else:
        gate_specs.append(("apply-flow:step_0_explore_first_gate", "skills/apply-flow/SKILL.md", False, ""))

    if step_1 is not None:
        found, chunk = _slice_between(
            step_1["text"],
            re.compile(r"Pre-Step\s+1", re.IGNORECASE),
            re.compile(r"^\s*2\.\s+\*\*Dispatch\b", re.IGNORECASE),
        )
        gate_specs.append(("apply-flow:pre_step_1_execution_plan_gate", "skills/apply-flow/SKILL.md", found, chunk))
    else:
        gate_specs.append(("apply-flow:pre_step_1_execution_plan_gate", "skills/apply-flow/SKILL.md", False, ""))

    if step_5 is not None:
        gate_specs.append(("apply-flow:step_5_commit_plan_gate", "skills/apply-flow/SKILL.md", True, step_5["text"]))
    else:
        gate_specs.append(("apply-flow:step_5_commit_plan_gate", "skills/apply-flow/SKILL.md", False, ""))

    if plan_explore is not None:
        gate_specs.append(("plan-waves:tier_1_2_explore_first_gate", "skills/plan-waves/SKILL.md", True, plan_explore["text"]))
    else:
        gate_specs.append(("plan-waves:tier_1_2_explore_first_gate", "skills/plan-waves/SKILL.md", False, ""))

    if plan_commit is not None:
        found, chunk = _slice_between(
            plan_commit["text"],
            re.compile(r"Propose a Commit Plan", re.IGNORECASE),
            re.compile(r"^\s*4\.\s+\*\*Hand off\b", re.IGNORECASE),
        )
        gate_specs.append(("plan-waves:tier_1_2_commit_plan_gate", "skills/plan-waves/SKILL.md", found, chunk))
    else:
        gate_specs.append(("plan-waves:tier_1_2_commit_plan_gate", "skills/plan-waves/SKILL.md", False, ""))

    gates_report: list[dict[str, Any]] = []
    total_bytes = 0
    total_est_tokens = 0
    without_no_reprint = 0

    for name, source_path, found, chunk in gate_specs:
        metrics = measure_text(chunk)
        has_no_reprint = bool(_NO_REPRINT_RE.search(chunk)) if found else False
        if not has_no_reprint:
            without_no_reprint += 1
        total_bytes += metrics["bytes"]
        total_est_tokens += metrics["est_tokens"]
        gates_report.append(
            {
                "name": name,
                "path": source_path,
                "found": found,
                "has_no_reprint_rule": has_no_reprint,
                **metrics,
            }
        )

    return {
        "gates": gates_report,
        "total_gates": len(gates_report),
        "gates_with_no_reprint_rule": len(gates_report) - without_no_reprint,
        "gates_without_no_reprint_rule": without_no_reprint,
        "gates_total_bytes": total_bytes,
        "gates_total_est_tokens": total_est_tokens,
    }


def evaluate_effectiveness_invariants(skill_texts: dict[str, str]) -> dict[str, Any]:
    """Verify mandatory workflow safety and clarity anchors across apply-flow, plan-waves, configure-models, plan-roadmap, and configure-flow."""
    anchor_suites = {
        "apply-flow": _APPLY_FLOW_ANCHORS,
        "plan-waves": _PLAN_WAVES_ANCHORS,
        "configure-models": _CONFIGURE_MODELS_ANCHORS,
        "plan-roadmap": _PLAN_ROADMAP_ANCHORS,
        "configure-flow": _CONFIGURE_FLOW_ANCHORS,
    }

    skills_out: dict[str, Any] = {}
    missing_anchors: list[str] = []
    total_checks = 0
    passed_checks = 0

    for skill_name, anchors in anchor_suites.items():
        text = skill_texts.get(skill_name, "")
        checks: list[dict[str, Any]] = []
        skill_passed = True

        for anchor_name, sub_patterns in anchors:
            total_checks += 1
            full_name = f"{skill_name}:{anchor_name}"
            missing_sub: list[str] = []
            if not text:
                missing_sub.append(f"missing skill file for {skill_name}")
            else:
                for label, pattern in sub_patterns:
                    if not pattern.search(text):
                        missing_sub.append(label)

            passed = len(missing_sub) == 0
            if passed:
                passed_checks += 1
            else:
                skill_passed = False
                missing_anchors.append(full_name)

            checks.append(
                {
                    "name": full_name,
                    "passed": passed,
                    "missing_patterns": missing_sub,
                }
            )

        skills_out[skill_name] = {
            "passed": skill_passed,
            "checks": checks,
        }

    return {
        "all_passed": len(missing_anchors) == 0,
        "total_checks": total_checks,
        "passed_checks": passed_checks,
        "failed_checks": total_checks - passed_checks,
        "missing_anchors": missing_anchors,
        "skills": skills_out,
    }


def _extract_jsonl_payload_strings(obj: Any, out: list[str], parent_key: str = "") -> None:
    skip_keys = {"id", "uuid", "session_id", "timestamp", "created_at", "updated_at", "role", "type"}
    if isinstance(obj, str):
        if parent_key not in skip_keys and obj.strip():
            out.append(obj)
    elif isinstance(obj, list):
        for item in obj:
            _extract_jsonl_payload_strings(item, out, parent_key=parent_key)
    elif isinstance(obj, dict):
        for key in sorted(obj.keys()):
            _extract_jsonl_payload_strings(obj[key], out, parent_key=str(key))


def parse_transcript_file(raw_path: str) -> dict[str, Any]:
    """Parse a JSONL or Markdown/text transcript file into deterministic metrics."""
    path = Path(raw_path)
    try:
        raw_text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"Cannot read transcript '{raw_path}': {exc}") from exc

    file_metrics = measure_text(raw_text)
    suffix = path.suffix.lower()

    non_empty_lines = [ln for ln in raw_text.splitlines() if ln.strip()]
    parsed_jsonl_objs: list[Any] = []
    is_jsonl = suffix == ".jsonl"
    if non_empty_lines and (is_jsonl or non_empty_lines[0].lstrip().startswith("{")):
        all_json = True
        for ln in non_empty_lines:
            try:
                parsed_jsonl_objs.append(json.loads(ln))
            except json.JSONDecodeError:
                all_json = False
                break
        if all_json:
            is_jsonl = True
        else:
            parsed_jsonl_objs = []

    if is_jsonl and parsed_jsonl_objs:
        fmt = "jsonl"
        payload_chunks: list[str] = []
        turns = 0
        for obj in parsed_jsonl_objs:
            if isinstance(obj, dict):
                if "messages" in obj and isinstance(obj["messages"], list):
                    turns += len(obj["messages"])
                elif any(k in obj for k in ("role", "type", "speaker", "author", "message", "content", "text")):
                    turns += 1
                else:
                    turns += 1
            else:
                turns += 1
            _extract_jsonl_payload_strings(obj, payload_chunks)
        scan_text = "\n".join(payload_chunks)
        est_tokens = estimate_tokens(scan_text) if scan_text else 0
    else:
        fmt = "markdown" if suffix in (".md", ".markdown") else "text"
        scan_text = raw_text
        marker_turns = sum(1 for ln in raw_text.splitlines() if _MARKDOWN_TURN_RE.match(ln))
        turns = marker_turns if marker_turns > 0 else (1 if raw_text.strip() else 0)
        est_tokens = file_metrics["est_tokens"]

    openspec_calls = len(_OPENSPEC_CALL_RE.findall(scan_text))
    decisions_calls = len(_DECISIONS_CALL_RE.findall(scan_text))

    return {
        "path": raw_path,
        "format": fmt,
        "turns": turns,
        "openspec_calls": openspec_calls,
        "decisions_calls": decisions_calls,
        "bytes": file_metrics["bytes"],
        "lines": file_metrics["lines"],
        "est_tokens": est_tokens,
    }


def _tracked_surface_totals(report: dict[str, Any]) -> dict[str, int]:
    return {
        "surface_1_skills": int(report["surface_1_skills"]["total_est_tokens"]),
        "surface_2_cli": int(report["surface_2_cli"]["synthetic_output_total_est_tokens"]),
        "surface_3_subagents": int(report["surface_3_subagents"]["contract_total_est_tokens"]),
        "surface_4_gates": int(report["surface_4_gates"]["gates_total_est_tokens"]),
    }


def evaluate_check(
    report: dict[str, Any],
    baseline: dict[str, Any],
    warn_pct: float,
    fail_pct: float,
) -> dict[str, Any]:
    """Compare current 4-surface totals against baseline and enforce effectiveness invariants."""
    current_totals = _tracked_surface_totals(report)
    try:
        baseline_totals = _tracked_surface_totals(baseline)
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"Malformed baseline JSON structure: {exc}") from exc

    comparisons: list[dict[str, Any]] = []
    warnings: list[str] = []
    failures: list[str] = []
    eps = 1e-9

    for surface in ("surface_1_skills", "surface_2_cli", "surface_3_subagents", "surface_4_gates"):
        curr = current_totals[surface]
        base = baseline_totals[surface]
        if base == 0:
            delta_pct = 0.0 if curr == 0 else float("inf")
        else:
            delta_pct = round(((curr - base) / base) * 100.0, 4)

        if delta_pct > fail_pct + eps:
            status = "fail"
            msg = f"{surface}: +{delta_pct:.2f}% ({curr} vs baseline {base} est_tokens; exceeds +{fail_pct:.2f}% limit)"
            failures.append(msg)
        elif delta_pct > warn_pct + eps:
            status = "warn"
            msg = f"{surface}: +{delta_pct:.2f}% ({curr} vs baseline {base} est_tokens; exceeds +{warn_pct:.2f}% warn threshold)"
            warnings.append(msg)
        else:
            status = "pass"

        comparisons.append(
            {
                "surface": surface,
                "baseline_est_tokens": base,
                "current_est_tokens": curr,
                "delta_est_tokens": curr - base,
                "delta_pct": None if math.isinf(delta_pct) else delta_pct,
                "status": status,
            }
        )

    invariants = report["effectiveness_invariants"]
    missing_anchors = list(invariants["missing_anchors"])
    for anchor in missing_anchors:
        failures.append(f"effectiveness_invariant missing: {anchor}")

    gates_report = report.get("surface_4_gates", {}).get("gates", [])
    for gate in gates_report:
        gate_name = gate.get("name", "<unknown>")
        if not gate.get("found"):
            failures.append(f"surface_4_gates: {gate_name} missing gate section")
        elif not gate.get("has_no_reprint_rule"):
            failures.append(f"surface_4_gates: {gate_name} missing no-reprint rule")

    if failures:
        overall = "fail"
    elif warnings:
        overall = "warn"
    else:
        overall = "pass"

    return {
        "status": overall,
        "ok": len(failures) == 0,
        "warn_pct": warn_pct,
        "fail_pct": fail_pct,
        "comparisons": comparisons,
        "warnings": warnings,
        "failures": failures,
        "missing_anchors": missing_anchors,
    }


def run_benchmark(
    root: Path,
    *,
    warn_pct: float = DEFAULT_WARN_PCT,
    fail_pct: float = DEFAULT_FAIL_PCT,
    transcript_paths: list[str] | None = None,
) -> dict[str, Any]:
    """Run all 4 surface analyzers and invariant checks against root."""
    surface_1, skill_texts, skill_sections = analyze_surface_1_skills(root)
    surface_2 = analyze_surface_2_cli(root, skill_texts)
    surface_3 = analyze_surface_3_subagents(skill_sections)
    surface_4 = analyze_surface_4_gates(skill_sections)
    invariants = evaluate_effectiveness_invariants(skill_texts)

    report: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "thresholds": {
            "warn_pct": warn_pct,
            "fail_pct": fail_pct,
        },
        "surface_1_skills": surface_1,
        "surface_2_cli": surface_2,
        "surface_3_subagents": surface_3,
        "surface_4_gates": surface_4,
        "effectiveness_invariants": invariants,
    }

    if transcript_paths:
        report["transcripts"] = [parse_transcript_file(p) for p in transcript_paths]

    return report


def render_markdown_report(report: dict[str, Any], check_result: dict[str, Any] | None = None) -> str:
    """Render a concise, readable 4-surface Markdown summary."""
    s1 = report["surface_1_skills"]
    s2 = report["surface_2_cli"]
    s3 = report["surface_3_subagents"]
    s4 = report["surface_4_gates"]
    inv = report["effectiveness_invariants"]

    lines: list[str] = [
        "# Token Footprint Benchmark Report",
        "",
        f"- **Schema Version:** `{report['schema_version']}`",
        f"- **Thresholds:** warn `+{report['thresholds']['warn_pct']:.1f}%` / fail `+{report['thresholds']['fail_pct']:.1f}%`",
        f"- **Effectiveness Invariants:** {'PASS' if inv['all_passed'] else 'FAIL'} ({inv['passed_checks']}/{inv['total_checks']})",
        "",
        "## Surface 1: Skills",
        "",
        "| File | Bytes | Lines | Words | Est Tokens | Intra Dup Ratio |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for item in s1["files"]:
        lines.append(
            f"| `{item['path']}` | {item['bytes']} | {item['lines']} | {item['words']} | {item['est_tokens']} | {item['intra_file_duplication_ratio']:.4f} |"
        )
    lines.extend(
        [
            "",
            f"- **Total:** {s1['total_bytes']} bytes, {s1['total_lines']} lines, {s1['total_est_tokens']} est_tokens",
            f"- **Cross-skill 6-word shingle overlap:** {s1['cross_skill_overlap_ratio']:.4f} ({s1['cross_skill_shared_shingles']}/{s1['cross_skill_union_shingles']})",
            "",
            "## Surface 2: CLI & Validation",
            "",
            "| N Decisions | Summary Bytes | Summary Est Tokens | List Bytes | List Est Tokens |",
            "| ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in s2["synthetic_decisions"]:
        lines.append(
            f"| {row['n_decisions']} | {row['summary_markdown']['bytes']} | {row['summary_markdown']['est_tokens']} | {row['list']['bytes']} | {row['list']['est_tokens']} |"
        )
    cmd_totals = s2["static_lifecycle_commands"]["totals"]
    lines.extend(
        [
            "",
            f"- **Synthetic output total:** {s2['synthetic_output_total_bytes']} bytes, {s2['synthetic_output_total_est_tokens']} est_tokens",
            (
                "- **Static lifecycle refs:** "
                f"`decisions.py validate`={cmd_totals['decisions_validate']}, "
                f"`openspec validate`={cmd_totals['openspec_validate']}, "
                f"`openspec status`={cmd_totals['openspec_status']}, "
                f"`openspec list`={cmd_totals['openspec_list']} "
                f"(total={s2['static_lifecycle_command_refs']})"
            ),
            "",
            "## Surface 3: Subagent Payloads",
            "",
            f"- **Step 1 contract:** {s3['step_1_contract']['bytes']} bytes, {s3['step_1_contract']['est_tokens']} est_tokens",
            f"- **Step 2 contract:** {s3['step_2_contract']['bytes']} bytes, {s3['step_2_contract']['est_tokens']} est_tokens",
            f"- **Step 3 contract:** {s3['step_3_contract']['bytes']} bytes, {s3['step_3_contract']['est_tokens']} est_tokens",
            f"- **Contract total:** {s3['contract_total_bytes']} bytes, {s3['contract_total_est_tokens']} est_tokens",
            f"- **Simulated PASS payload:** {s3['simulated_pass_payload']['bytes']} bytes, {s3['simulated_pass_payload']['est_tokens']} est_tokens",
            f"- **Simulated FAIL payload:** {s3['simulated_fail_payload']['bytes']} bytes, {s3['simulated_fail_payload']['est_tokens']} est_tokens",
            f"- **PASS/FAIL asymmetry ratio:** {s3['pass_to_fail_ratio']:.4f} ({s3['pass_to_fail_ratio'] * 100:.2f}%)",
            "",
            "## Surface 4: Interactive Gates",
            "",
            "| Gate | Found | No-Reprint Rule | Bytes | Est Tokens |",
            "| --- | --- | --- | ---: | ---: |",
        ]
    )
    for gate in s4["gates"]:
        lines.append(
            f"| `{gate['name']}` | {'yes' if gate['found'] else 'no'} | {'yes' if gate['has_no_reprint_rule'] else 'no'} | {gate['bytes']} | {gate['est_tokens']} |"
        )
    lines.extend(
        [
            "",
            f"- **Gates total:** {s4['gates_total_bytes']} bytes, {s4['gates_total_est_tokens']} est_tokens ({s4['gates_without_no_reprint_rule']} without no-reprint rule)",
            "",
            "## Effectiveness-First Invariants",
            "",
        ]
    )
    if inv["all_passed"]:
        lines.append(f"- PASS: All {inv['total_checks']} mandatory structural anchors verified.")
    else:
        lines.append(f"- FAIL: {inv['failed_checks']} missing anchor(s):")
        for anchor in inv["missing_anchors"]:
            lines.append(f"  - `{anchor}`")

    if "transcripts" in report:
        lines.extend(
            [
                "",
                "## Transcripts",
                "",
                "| Path | Format | Turns | openspec Calls | decisions.py Calls | Bytes | Lines | Est Tokens |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for tr in report["transcripts"]:
            lines.append(
                f"| `{tr['path']}` | {tr['format']} | {tr['turns']} | {tr['openspec_calls']} | {tr['decisions_calls']} | {tr['bytes']} | {tr['lines']} | {tr['est_tokens']} |"
            )

    if check_result is not None:
        lines.extend(
            [
                "",
                "## Regression Check",
                "",
                f"- **Overall Status:** {check_result['status'].upper()}",
                "",
                "| Surface | Baseline | Current | Delta | Delta % | Status |",
                "| --- | ---: | ---: | ---: | ---: | --- |",
            ]
        )
        for cmp_row in check_result["comparisons"]:
            pct_str = "inf" if cmp_row["delta_pct"] is None else f"{cmp_row['delta_pct']:+.2f}%"
            lines.append(
                f"| `{cmp_row['surface']}` | {cmp_row['baseline_est_tokens']} | {cmp_row['current_est_tokens']} | {cmp_row['delta_est_tokens']:+d} | {pct_str} | {cmp_row['status'].upper()} |"
            )
        for warn in check_result["warnings"]:
            lines.append(f"- WARNING: {warn}")
        for fail in check_result["failures"]:
            lines.append(f"- FAILURE: {fail}")

    return "\n".join(lines) + "\n"


def _build_parser() -> argparse.ArgumentParser:
    default_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        prog="token_benchmark.py",
        description="Deterministic 4-surface token-footprint benchmark and regression gate.",
    )
    parser.add_argument(
        "--root",
        default=str(default_root),
        help="Repository root directory (defaults to parent of tests/).",
    )
    fmt_group = parser.add_mutually_exclusive_group()
    fmt_group.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        help="Emit deterministic formatted JSON to stdout.",
    )
    fmt_group.add_argument(
        "--markdown",
        dest="as_markdown",
        action="store_true",
        help="Emit concise Markdown summary to stdout (default).",
    )
    parser.add_argument(
        "--baseline",
        default=None,
        help="Path to baseline JSON file (defaults to <root>/docs/benchmarks/token-baseline.json).",
    )
    parser.add_argument(
        "--write-baseline",
        nargs="?",
        const="__USE_BASELINE_PATH__",
        default=None,
        help="Write deterministic baseline JSON snapshot to PATH (or --baseline if omitted).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify Effectiveness-First anchors and compare 4-surface totals against baseline.",
    )
    parser.add_argument(
        "--warn-pct",
        type=float,
        default=DEFAULT_WARN_PCT,
        help="Percentage increase warning threshold (default: 2.0).",
    )
    parser.add_argument(
        "--fail-pct",
        type=float,
        default=DEFAULT_FAIL_PCT,
        help="Percentage increase failure threshold (default: 5.0).",
    )
    parser.add_argument(
        "--transcript",
        action="append",
        default=None,
        help="Optional JSONL or Markdown/text transcript path to summarize (repeatable).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"Error: Repository root does not exist: {root}", file=sys.stderr)
        return 1

    baseline_path = (
        Path(args.baseline) if args.baseline is not None else (root / DEFAULT_BASELINE_REL)
    )

    try:
        report = run_benchmark(
            root,
            warn_pct=args.warn_pct,
            fail_pct=args.fail_pct,
            transcript_paths=args.transcript,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.write_baseline is not None:
        write_target = (
            baseline_path
            if args.write_baseline == "__USE_BASELINE_PATH__"
            else Path(args.write_baseline)
        )
        baseline_payload = {k: v for k, v in report.items() if k != "transcripts"}
        write_target.parent.mkdir(parents=True, exist_ok=True)
        write_target.write_text(
            json.dumps(baseline_payload, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    check_result: dict[str, Any] | None = None
    exit_code = 0
    if args.check:
        if not baseline_path.is_file():
            print(
                f"Error: Baseline file not found: {baseline_path}. "
                "Pass --baseline <path> or generate one with --write-baseline.",
                file=sys.stderr,
            )
            return 1
        try:
            baseline_data = json.loads(baseline_path.read_text(encoding="utf-8"))
            check_result = evaluate_check(
                report,
                baseline_data,
                warn_pct=args.warn_pct,
                fail_pct=args.fail_pct,
            )
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(f"Error: Failed to evaluate baseline '{baseline_path}': {exc}", file=sys.stderr)
            return 1

        if not check_result["ok"]:
            exit_code = 1

    if args.as_json:
        output_payload = dict(report)
        if check_result is not None:
            output_payload["check"] = check_result
        sys.stdout.write(json.dumps(output_payload, indent=2, sort_keys=True) + "\n")
    elif args.as_markdown or args.write_baseline is None:
        sys.stdout.write(render_markdown_report(report, check_result=check_result))
    else:
        write_target = (
            baseline_path
            if args.write_baseline == "__USE_BASELINE_PATH__"
            else Path(args.write_baseline)
        )
        sys.stdout.write(f"Wrote baseline to {write_target}\n")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
