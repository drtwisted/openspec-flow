#!/usr/bin/env python3
"""Unit tests for tests/token_benchmark.py."""

from __future__ import annotations

import copy
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
BENCHMARK_SCRIPT = TESTS_DIR / "token_benchmark.py"

if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import token_benchmark as tb  # noqa: E402


class EstimatorTestCase(unittest.TestCase):
    def test_empty_and_determinism(self) -> None:
        self.assertEqual(tb.estimate_tokens(""), 0)
        self.assertEqual(
            tb.measure_text(""),
            {"bytes": 0, "chars": 0, "lines": 0, "words": 0, "est_tokens": 0},
        )
        sample = "Run `openspec validate epic-1-token-efficiency-wave-1-phase-1 --strict`."
        self.assertEqual(tb.estimate_tokens(sample), tb.estimate_tokens(sample))

    def test_punctuation_cli_flags_and_kebab_paths(self) -> None:
        prose = "Simple plain words only here."
        self.assertEqual(tb.estimate_tokens(prose), 6)  # 5 words + 1 period

        cli_heavy = (
            "--write-baseline docs/benchmarks/epic-1-token-efficiency-wave-1-phase-1-benchmark-harness.json "
            "--openspec-dir ./openspec"
        )
        metrics = tb.measure_text(cli_heavy)
        self.assertGreater(metrics["est_tokens"], metrics["words"])
        # Verify >6 char chunking rule: "benchmark" (len 9) -> ceil(9/4) == 3
        self.assertEqual(tb.estimate_tokens("benchmark"), math.ceil(9 / 4))
        self.assertEqual(tb.estimate_tokens("shorts"), 1)

    def test_utf8_bytes_vs_chars(self) -> None:
        text = "Step 1 — verify 📦\n"
        m = tb.measure_text(text)
        self.assertGreater(m["bytes"], m["chars"])
        self.assertEqual(m["lines"], 1)


class CliAndDeterminismTestCase(unittest.TestCase):
    def _run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(BENCHMARK_SCRIPT), *args],
            cwd=str(REPO_ROOT),
            text=True,
            capture_output=True,
            check=False,
        )

    def test_repeated_json_runs_byte_identical(self) -> None:
        p1 = self._run_cli("--json")
        p2 = self._run_cli("--json")
        self.assertEqual(p1.returncode, 0, msg=p1.stderr)
        self.assertEqual(p2.returncode, 0, msg=p2.stderr)
        self.assertEqual(p1.stdout, p2.stdout)

        data = json.loads(p1.stdout)
        self.assertEqual(data["schema_version"], "1.0")
        self.assertNotIn("transcripts", data)
        for key in (
            "surface_1_skills",
            "surface_2_cli",
            "surface_3_subagents",
            "surface_4_gates",
            "effectiveness_invariants",
        ):
            self.assertIn(key, data)

    def test_markdown_and_default_output(self) -> None:
        p_md = self._run_cli("--markdown")
        p_default = self._run_cli()
        self.assertEqual(p_md.returncode, 0, msg=p_md.stderr)
        self.assertEqual(p_default.returncode, 0, msg=p_default.stderr)
        self.assertEqual(p_md.stdout, p_default.stdout)
        for expected in (
            "## Surface 1: Skills",
            "## Surface 2: CLI & Validation",
            "## Surface 3: Subagent Payloads",
            "## Surface 4: Interactive Gates",
            "## Effectiveness-First Invariants",
            "PASS: All 38 mandatory structural anchors verified.",
            "PASS/FAIL asymmetry ratio:",
        ):
            self.assertIn(expected, p_md.stdout)


class FourSurfacesTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = tb.run_benchmark(REPO_ROOT)

    def test_surface_1_skills_and_references(self) -> None:
        s1 = self.report["surface_1_skills"]
        paths = [f["path"] for f in s1["files"]]
        self.assertIn("skills/apply-flow/SKILL.md", paths)
        self.assertIn("skills/plan-waves/SKILL.md", paths)
        self.assertIn("skills/configure-models/SKILL.md", paths)
        self.assertIn("skills/plan-roadmap/SKILL.md", paths)
        self.assertIn("skills/configure-flow/SKILL.md", paths)
        self.assertGreater(s1["total_bytes"], 0)
        self.assertGreater(s1["total_est_tokens"], 0)
        self.assertGreaterEqual(s1["cross_skill_overlap_ratio"], 0.0)
        self.assertLessEqual(s1["cross_skill_overlap_ratio"], 1.0)

        for file_entry in s1["files"]:
            self.assertGreater(len(file_entry["sections"]), 3)
            self.assertGreaterEqual(file_entry["intra_file_duplication_ratio"], 0.0)
            self.assertLessEqual(file_entry["intra_file_duplication_ratio"], 1.0)
            # Section bytes must sum exactly to file bytes
            self.assertEqual(
                sum(sec["bytes"] for sec in file_entry["sections"]),
                file_entry["bytes"],
            )

        # Verify fenced ## headings are NOT split into sections
        apply_entry = next(f for f in s1["files"] if f["skill"] == "apply-flow")
        headings = [sec["heading"] for sec in apply_entry["sections"]]
        self.assertNotIn("📦 Commit Plan", headings)

        # Verify references/*.md discovery in a temp repo copy
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            shutil.copytree(REPO_ROOT / "skills", tmp_root / "skills")
            ref_file = tmp_root / "skills" / "apply-flow" / "references" / "guide.md"
            ref_file.parent.mkdir(parents=True, exist_ok=True)
            ref_file.write_text("# Reference Guide\n\n## Details\nSome detail.\n", encoding="utf-8")
            ref_report = tb.run_benchmark(tmp_root)
            ref_paths = [f["path"] for f in ref_report["surface_1_skills"]["files"]]
            self.assertIn("skills/apply-flow/references/guide.md", ref_paths)

    def test_surface_2_cli_monotonic_and_lifecycle_counts(self) -> None:
        s2 = self.report["surface_2_cli"]
        rows = s2["synthetic_decisions"]
        self.assertEqual([r["n_decisions"] for r in rows], [5, 20, 50])
        self.assertLess(rows[0]["summary_markdown"]["bytes"], rows[1]["summary_markdown"]["bytes"])
        self.assertLess(rows[1]["summary_markdown"]["bytes"], rows[2]["summary_markdown"]["bytes"])
        self.assertLess(rows[0]["list"]["bytes"], rows[1]["list"]["bytes"])
        self.assertLess(rows[1]["list"]["bytes"], rows[2]["list"]["bytes"])
        self.assertGreater(s2["synthetic_output_total_est_tokens"], 0)

        totals = s2["static_lifecycle_commands"]["totals"]
        self.assertGreater(totals["decisions_validate"], 0)
        self.assertGreater(totals["openspec_validate"], 0)
        self.assertGreater(totals["openspec_status"], 0)
        self.assertGreater(totals["openspec_list"], 0)
        self.assertEqual(s2["static_lifecycle_command_refs"], sum(totals.values()))

    def test_surface_3_subagents(self) -> None:
        s3 = self.report["surface_3_subagents"]
        self.assertGreater(s3["step_1_contract"]["est_tokens"], 0)
        self.assertGreater(s3["step_2_contract"]["est_tokens"], 0)
        self.assertGreater(s3["step_3_contract"]["est_tokens"], 0)
        self.assertEqual(
            s3["contract_total_est_tokens"],
            s3["step_1_contract"]["est_tokens"]
            + s3["step_2_contract"]["est_tokens"]
            + s3["step_3_contract"]["est_tokens"],
        )
        self.assertGreater(s3["simulated_pass_payload"]["est_tokens"], 0)
        self.assertGreater(s3["simulated_fail_payload"]["est_tokens"], 0)
        self.assertLess(
            s3["simulated_pass_payload"]["est_tokens"],
            s3["simulated_fail_payload"]["est_tokens"],
        )
        expected_ratio = round(
            s3["simulated_pass_payload"]["est_tokens"] / s3["simulated_fail_payload"]["est_tokens"],
            4,
        )
        self.assertEqual(s3["pass_to_fail_ratio"], expected_ratio)
        self.assertLessEqual(s3["pass_to_fail_ratio"], 0.55)

        sim_pass_text, sim_fail_text = tb._build_simulated_verifier_payloads()
        self.assertNotIn("| --- |", sim_pass_text)
        self.assertIn("Manual:", sim_pass_text)
        self.assertIn("VERDICT: PASS", sim_pass_text)
        self.assertNotIn("| --- |", sim_fail_text)
        self.assertIn("Manual:", sim_fail_text)
        self.assertIn("[GAP-1]", sim_fail_text)
        self.assertIn("[GAP-2]", sim_fail_text)
        self.assertIn("VERDICT: FAIL", sim_fail_text)

    def test_surface_4_gates_and_no_reprint_detection(self) -> None:
        s4 = self.report["surface_4_gates"]
        self.assertEqual(s4["total_gates"], 5)
        gates_by_name = {g["name"]: g for g in s4["gates"]}
        for name in (
            "apply-flow:step_0_explore_first_gate",
            "apply-flow:pre_step_1_execution_plan_gate",
            "apply-flow:step_5_commit_plan_gate",
            "plan-waves:tier_1_2_explore_first_gate",
            "plan-waves:tier_1_2_commit_plan_gate",
        ):
            self.assertIn(name, gates_by_name)
            self.assertTrue(gates_by_name[name]["found"], msg=f"Gate not found: {name}")
            self.assertGreater(gates_by_name[name]["bytes"], 0)
            self.assertTrue(
                gates_by_name[name]["has_no_reprint_rule"],
                msg=f"Gate missing no-reprint rule: {name}",
            )

        self.assertEqual(s4["gates_with_no_reprint_rule"], 5)
        self.assertEqual(s4["gates_without_no_reprint_rule"], 0)


class BaselineAndRegressionGateTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.current_report = tb.run_benchmark(REPO_ROOT)

    def _run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(BENCHMARK_SCRIPT), *args],
            cwd=str(REPO_ROOT),
            text=True,
            capture_output=True,
            check=False,
        )

    def test_write_baseline_creates_parents_and_deterministic_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            baseline_path = Path(tmp) / "nested" / "dir" / "baseline.json"
            proc = self._run_cli("--write-baseline", str(baseline_path))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            self.assertTrue(baseline_path.is_file())

            data = json.loads(baseline_path.read_text(encoding="utf-8"))
            self.assertEqual(data["schema_version"], "1.0")
            self.assertEqual(data["thresholds"], {"warn_pct": 2.0, "fail_pct": 5.0})
            self.assertTrue(data["effectiveness_invariants"]["all_passed"])
            self.assertNotIn("transcripts", data)

            # Check immediately against the freshly written baseline passes cleanly
            check_proc = self._run_cli("--check", "--baseline", str(baseline_path), "--json")
            self.assertEqual(check_proc.returncode, 0, msg=check_proc.stderr)
            check_payload = json.loads(check_proc.stdout)
            self.assertEqual(check_payload["check"]["status"], "pass")
            self.assertEqual(check_payload["check"]["warnings"], [])
            self.assertEqual(check_payload["check"]["failures"], [])

    def test_check_thresholds_pass_warn_and_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)

            # 1. Exactly +2.0% boundary -> PASS (zero warnings, exit 0)
            b_pass = copy.deepcopy(self.current_report)
            s1_curr = self.current_report["surface_1_skills"]["total_est_tokens"]
            b_pass["surface_1_skills"]["total_est_tokens"] = round(s1_curr / 1.02)
            # Ensure actual delta <= 2.0%
            if ((s1_curr - b_pass["surface_1_skills"]["total_est_tokens"]) / b_pass["surface_1_skills"]["total_est_tokens"]) * 100.0 > 2.0:
                b_pass["surface_1_skills"]["total_est_tokens"] += 1
            p_pass_path = tmp_dir / "pass.json"
            p_pass_path.write_text(json.dumps(b_pass), encoding="utf-8")
            proc_pass = self._run_cli("--check", "--baseline", str(p_pass_path))
            self.assertEqual(proc_pass.returncode, 0, msg=proc_pass.stdout + proc_pass.stderr)
            self.assertNotIn("WARNING:", proc_pass.stdout)

            # 2. +3.5% (strictly between +2% and +5%) -> WARN (exit 0)
            b_warn = copy.deepcopy(self.current_report)
            s3_curr = self.current_report["surface_3_subagents"]["contract_total_est_tokens"]
            b_warn["surface_3_subagents"]["contract_total_est_tokens"] = round(s3_curr / 1.035)
            p_warn_path = tmp_dir / "warn.json"
            p_warn_path.write_text(json.dumps(b_warn), encoding="utf-8")
            proc_warn = self._run_cli("--check", "--baseline", str(p_warn_path))
            self.assertEqual(proc_warn.returncode, 0, msg=proc_warn.stdout + proc_warn.stderr)
            self.assertIn("WARNING:", proc_warn.stdout)
            self.assertIn("surface_3_subagents", proc_warn.stdout)

            # 3. > +5% (+8%) -> FAIL (exit non-zero)
            b_fail = copy.deepcopy(self.current_report)
            s4_curr = self.current_report["surface_4_gates"]["gates_total_est_tokens"]
            b_fail["surface_4_gates"]["gates_total_est_tokens"] = round(s4_curr / 1.08)
            p_fail_path = tmp_dir / "fail.json"
            p_fail_path.write_text(json.dumps(b_fail), encoding="utf-8")
            proc_fail = self._run_cli("--check", "--baseline", str(p_fail_path))
            self.assertNotEqual(proc_fail.returncode, 0)
            self.assertIn("FAILURE:", proc_fail.stdout)
            self.assertIn("surface_4_gates", proc_fail.stdout)

    def test_check_missing_baseline_fails_cleanly(self) -> None:
        proc = self._run_cli("--check", "--baseline", "/nonexistent/path/baseline.json")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Baseline file not found", proc.stderr)

    def test_end_to_end_skill_bloat_fails_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            shutil.copytree(REPO_ROOT / "skills", tmp_root / "skills")
            baseline_path = tmp_root / "baseline.json"

            p_write = self._run_cli("--root", str(tmp_root), "--write-baseline", str(baseline_path))
            self.assertEqual(p_write.returncode, 0, msg=p_write.stderr)

            # Add >10% bloat to apply-flow/SKILL.md while keeping invariants intact
            apply_md = tmp_root / "skills" / "apply-flow" / "SKILL.md"
            original = apply_md.read_text(encoding="utf-8")
            bloat = "\n" + ("extra verbose explanatory prose sentence for regression testing. " * 250) + "\n"
            apply_md.write_text(original + bloat, encoding="utf-8")

            p_check = self._run_cli("--root", str(tmp_root), "--check", "--baseline", str(baseline_path))
            self.assertNotEqual(p_check.returncode, 0)
            self.assertIn("surface_1_skills", p_check.stdout)


class EffectivenessInvariantsTestCase(unittest.TestCase):
    def _run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(BENCHMARK_SCRIPT), *args],
            cwd=str(REPO_ROOT),
            text=True,
            capture_output=True,
            check=False,
        )

    def test_stripping_mandatory_anchors_fails_check_even_when_smaller(self) -> None:
        import contextlib
        import io
        import re

        mutations = [
            ("skills/apply-flow/SKILL.md", r"Explore(?:-First)?\s+Gate", "Planning Check", "apply-flow:explore_first_gate"),
            ("skills/apply-flow/SKILL.md", r"\bHydrogen\b", "WorkerModel", "apply-flow:model_tier_policy"),
            ("skills/apply-flow/SKILL.md", r"(?:model_policy\.py|\$POLICY_CLI)", "policy_tool", "apply-flow:model_tier_policy"),
            ("skills/apply-flow/SKILL.md", r"flash_lite[^\n]*flash[^\n]*pro[^\n]*inherit", "fallback_tier", "apply-flow:model_tier_policy"),
            ("skills/apply-flow/SKILL.md", r"VERDICT:\s*FAIL", "VERDICT: DONE", "apply-flow:step_2_independent_verdict"),
            ("skills/apply-flow/SKILL.md", r"(?:decisions\.py|\$DECISIONS_CLI)\s+sync", "decisions.py noop", "apply-flow:step_3_archive_and_decision_sync"),
            ("skills/apply-flow/SKILL.md", r"openspec/model-policy\.yaml", "policy.yaml", "apply-flow:step_4_commit_denylist_and_no_reprint"),
            ("skills/apply-flow/SKILL.md", tb._NO_REPRINT_RE.pattern, "always summarize", "apply-flow:step_4_commit_denylist_and_no_reprint"),
            ("skills/apply-flow/SKILL.md", r"requires_confirmation:\s*true", "auto_confirm", "apply-flow:pre_step_1_overlap_and_tier_stop"),
            ("skills/apply-flow/SKILL.md", r"HARD STOP[^\n]*Execution Plan[^\n]*wait\s+for[^\n]*confirmation", "Proceed to dispatch", "apply-flow:pre_step_1_overlap_and_tier_stop"),
            ("skills/apply-flow/SKILL.md", r"First-run onboarding gate[^\n]*configured:\s*false", "Onboarding check", "apply-flow:model_policy_onboarding_and_escalation"),
            ("skills/apply-flow/SKILL.md", r"~/\.config/openspec-flow/model-policy\.yaml", "~/.policy.yaml", "apply-flow:model_policy_onboarding_and_escalation"),
            ("skills/apply-flow/SKILL.md", r"strict\s+floor[^\n]*never\s+downgrade|Floor\s*\(never\s+downgraded\)", "best effort", "apply-flow:model_policy_onboarding_and_escalation"),
            ("skills/apply-flow/SKILL.md", r"next_band[^\n]*after\s+`?1`?\s+fail", "same_band", "apply-flow:model_policy_onboarding_and_escalation"),
            ("skills/apply-flow/SKILL.md", r"-\s*\*\*Post-alignment non-echo:\*\*[^\n]*", "- Proceed to authoring.", "apply-flow:step_0_explore_first_gate"),
            ("skills/apply-flow/SKILL.md", r"-\s*\*\*Post-confirmation non-echo:\*\*[^\n]*", "- Dispatch directly.", "apply-flow:pre_step_1_execution_plan_gate"),
            ("skills/apply-flow/SKILL.md", r"[^\n]*(?:missing|broken)[^\n]*openspec[^\n]*", "openspec fallback", "apply-flow:broken_cli_hard_stops"),
            ("skills/apply-flow/SKILL.md", r"5-field\s+return", "summary return", "apply-flow:step_1_2_path_referenced_handoff"),
            ("skills/apply-flow/SKILL.md", r"\[GAP-k\]", "gap item", "apply-flow:step_2_asymmetric_verifier_and_full_reverify"),
            ("skills/apply-flow/SKILL.md", r"full-suite[^\n]*non-delta-only", "delta-only", "apply-flow:step_2_asymmetric_verifier_and_full_reverify"),
            ("skills/apply-flow/SKILL.md", r"ask_question[^\n]*request_user_input", "free-text prompt", "apply-flow:interactive_gate_prompting"),
            ("skills/apply-flow/SKILL.md", r"plain-text\s+fallback", "picker only", "apply-flow:interactive_gate_prompting"),
            ("skills/apply-flow/SKILL.md", r"Terminal actions only", "Free-form options", "apply-flow:interactive_gate_prompting"),
            ("skills/apply-flow/SKILL.md", r"\(Recommended\)\s*Approve,\s*commit,\s*and\s*start\s*<next-change>", "Approve commit only", "apply-flow:conditional_commit_plan_chaining"),
            ("skills/apply-flow/SKILL.md", r"(?:flow_config\.py|\$FLOW_CONFIG_CLI)", "docs_cfg_tool", "apply-flow:flow_config_and_user_manual"),
            ("skills/apply-flow/SKILL.md", r"~/\.config/openspec-flow/flow-config\.yaml", "~/.flow-cfg.yaml", "apply-flow:flow_config_and_user_manual"),
            ("skills/apply-flow/SKILL.md", r"Step\s+2:\s*User's\s+Manual\s+Sync", "Step 2: Docs Update", "apply-flow:flow_config_and_user_manual"),
            ("skills/apply-flow/SKILL.md", r"detect-docs", "scan-docs", "apply-flow:flow_config_and_user_manual"),
            ("skills/apply-flow/SKILL.md", r"internal-only", "non-public", "apply-flow:flow_config_and_user_manual"),
            ("skills/apply-flow/SKILL.md", r"exclude_internal:\s*true", "skip_internal: true", "apply-flow:flow_config_and_user_manual"),
            ("skills/apply-flow/SKILL.md", r"Manual:\s*PASS", "Docs: OK", "apply-flow:flow_config_and_user_manual"),
            ("skills/apply-flow/SKILL.md", r"openspec/flow-config\.yaml", "docs-config.yaml", "apply-flow:flow_config_and_user_manual"),
            ("skills/apply-flow/SKILL.md", r"template_path", "tmpl_file", "apply-flow:flow_config_and_user_manual"),
            ("skills/apply-flow/SKILL.md", r"Up-front\s+resolve[^\n]*(?:flow_config\.py|\$FLOW_CONFIG_CLI)\s+resolve[^\n]*subagents\.\{implementer,doc_writer,verifier\}", "resolve config", "apply-flow:subagent_role_instructions_and_manual_guardrails"),
            ("skills/apply-flow/SKILL.md", r"implementer`?\s*\(Step\s+1\s+and\s+Step\s+3\s+fix-retry\),\s*`?doc_writer`?\s*\(Step\s+2\),\s*and\s*`?verifier`?\s*\(Step\s+3\)", "all subagents", "apply-flow:subagent_role_instructions_and_manual_guardrails"),
            ("skills/apply-flow/SKILL.md", r"resolved\s+`?subagents\.implementer`?\s+role\s+instructions", "extra guidance", "apply-flow:subagent_role_instructions_and_manual_guardrails"),
            ("skills/apply-flow/SKILL.md", r"resolved\s+`?subagents\.doc_writer`?\s+role\s+instructions", "extra guidance", "apply-flow:subagent_role_instructions_and_manual_guardrails"),
            ("skills/apply-flow/SKILL.md", r"resolved\s+`?subagents\.verifier`?\s+role\s+instructions", "extra guidance", "apply-flow:subagent_role_instructions_and_manual_guardrails"),
            ("skills/apply-flow/SKILL.md", r"Pass\s+fix\s+subagent[^\n]*resolved\s+`?subagents\.implementer`?\s+role\s+instructions", "Pass fix notes", "apply-flow:subagent_role_instructions_and_manual_guardrails"),
            ("skills/apply-flow/SKILL.md", r"strictly\s+by\s+concrete\s+`?resolved_path`?\s*\(never\s+pasting\s+file\s+contents\)", "inline", "apply-flow:subagent_role_instructions_and_manual_guardrails"),
            ("skills/apply-flow/SKILL.md", r"gate\s+precedence[^\n]*MUST\s+NOT\s+weaken\s+mandatory[^\n]*gates", "optional guidance", "apply-flow:subagent_role_instructions_and_manual_guardrails"),
            ("skills/apply-flow/SKILL.md", r"End-user-only\s+boundary[^\n]*Prohibit\s+internal\s+source/module\s+file\s+paths[^\n]*unless\s+explicitly\s+overridden\s+by\s+`?template_path`?\s+or\s+resolved\s+`?subagents\.doc_writer`?\s+instructions", "Manual note", "apply-flow:subagent_role_instructions_and_manual_guardrails"),
            ("skills/apply-flow/SKILL.md", r"override:\s*none\s*\|\s*template_path\s*\|\s*doc_writer", "override: none", "apply-flow:subagent_role_instructions_and_manual_guardrails"),
            ("skills/apply-flow/SKILL.md", r"flagging\s+unpermitted\s+internal\s+implementation-detail\s+leakage[^\n]*unless\s+explicitly\s+overridden\s+by\s+`?template_path`?\s+or\s+resolved\s+`?doc_writer`?\s+instructions", "checking style", "apply-flow:subagent_role_instructions_and_manual_guardrails"),
            ("skills/apply-flow/SKILL.md", r"\[GAP-k\][^\n]*unpermitted\s+leaked\s+internals\s+under\s+`?Manual:`?[^\n]*VERDICT:\s*FAIL", "gap note", "apply-flow:subagent_role_instructions_and_manual_guardrails"),
            ("skills/apply-flow/SKILL.md", r"configured\s+project\s+`?subagents\.\*\.files`?\s+paths", "extra paths", "apply-flow:subagent_role_instructions_and_manual_guardrails"),
            ("skills/plan-waves/SKILL.md", r"epic-<E>-<short-name>", "change-name", "plan-waves:naming_contract"),
            ("skills/plan-waves/SKILL.md", r"proposal-only", "full-spec", "plan-waves:proposal_only_handoffs"),
            ("skills/plan-waves/SKILL.md", r"--from-session", "--from-none", "plan-waves:decision_tracking_and_promotion"),
            ("skills/plan-waves/SKILL.md", r"4\.\s*\*\*Post-alignment non-echo:\*\*[^\n]*", "4. Proceed directly.", "plan-waves:tier_1_2_explore_first_gate"),
            ("skills/plan-waves/SKILL.md", r"Never\s+run\s+(?:`?git\s+add`?\s+or\s+)?`?git\s+commit`?[^\n]*approv[^\n]*", "Run git commit directly", "plan-waves:commit_plan_approval_and_no_reprint"),
            ("skills/plan-waves/SKILL.md", r"Step\s*5:\s*Simple\s*->\s*auto-commit[^\n]*", "Step 5: Commit", "plan-waves:tier_3_split_step_5_sync"),
            ("skills/plan-waves/SKILL.md", r"ask_question[^\n]*request_user_input", "free-text prompt", "plan-waves:interactive_gate_prompting"),
            ("skills/plan-waves/SKILL.md", r"plain-text\s+fallback", "picker only", "plan-waves:interactive_gate_prompting"),
            ("skills/plan-waves/SKILL.md", r"Terminal actions only", "Free-form options", "plan-waves:interactive_gate_prompting"),
            ("skills/plan-waves/SKILL.md", r"\(Recommended\)\s*Approve,\s*commit,\s*and\s*start\s*<next-change>", "Approve commit only", "plan-waves:conditional_commit_plan_chaining"),
            ("skills/configure-models/SKILL.md", r"(?:model_policy\.py|\$POLICY_CLI)", "policy_tool", "configure-models:policy_cli_and_hard_stop"),
            ("skills/configure-models/SKILL.md", r"HARD STOP", "NOTE", "configure-models:policy_cli_and_hard_stop"),
            ("skills/configure-models/SKILL.md", r"\bpresets\b", "profiles", "configure-models:policy_cli_and_hard_stop"),
            ("skills/configure-models/SKILL.md", r"--dry-run", "--apply", "configure-models:dry_run_preview_and_interactive_prompting"),
            ("skills/configure-models/SKILL.md", r"ask_question[^\n]*request_user_input", "free-text prompt", "configure-models:dry_run_preview_and_interactive_prompting"),
            ("skills/configure-models/SKILL.md", r"plain-text\s+fallback", "picker only", "configure-models:dry_run_preview_and_interactive_prompting"),
            ("skills/configure-models/SKILL.md", tb._NO_REPRINT_RE.pattern, "always echo", "configure-models:dry_run_preview_and_interactive_prompting"),
            ("skills/configure-models/SKILL.md", r"verifier[^\n]*Helium[^\n]*Hydrogen", "verifier uses any model", "configure-models:verifier_floor_and_ceiling_guardrails"),
            ("skills/configure-models/SKILL.md", r"ceiling[^\n]*requires_confirmation:\s*true", "ceiling auto", "configure-models:verifier_floor_and_ceiling_guardrails"),
            ("skills/configure-models/SKILL.md", r"~/\.config/openspec-flow/model-policy\.yaml", "~/.policy.yaml", "configure-models:sparse_project_overrides_and_reset"),
            ("skills/configure-models/SKILL.md", r"openspec/model-policy\.yaml", "policy.yaml", "configure-models:sparse_project_overrides_and_reset"),
            ("skills/configure-models/SKILL.md", r"\bunset\b[^\n]*--project", "drop --local", "configure-models:sparse_project_overrides_and_reset"),
            ("skills/configure-models/SKILL.md", r"\breset\b[^\n]*--project", "clear --local", "configure-models:sparse_project_overrides_and_reset"),
            ("skills/configure-models/SKILL.md", r"flash_lite[^\n]*flash[^\n]*pro[^\n]*inherit", "fallback_tier", "configure-models:multi_harness_fallback_and_git_discipline"),
            ("skills/configure-models/SKILL.md", r"uncommitted\s+by\s+default", "auto-committed", "configure-models:multi_harness_fallback_and_git_discipline"),
            ("skills/configure-models/SKILL.md", r"Never\s+run\s+`?git\s+add`?\s+or\s+`?git\s+commit`?", "Run git commit directly", "configure-models:multi_harness_fallback_and_git_discipline"),
            ("skills/plan-roadmap/SKILL.md", r"Explore-First\s+Gate", "Planning Check", "plan-roadmap:explore_first_gate_and_no_reprint"),
            ("skills/plan-roadmap/SKILL.md", r"openspec-explore", "manual-notes", "plan-roadmap:explore_first_gate_and_no_reprint"),
            ("skills/plan-roadmap/SKILL.md", r"STOP\s+for\s+confirmation", "continue automatically", "plan-roadmap:explore_first_gate_and_no_reprint"),
            ("skills/plan-roadmap/SKILL.md", r"ask_question[^\n]*request_user_input", "free-text prompt", "plan-roadmap:explore_first_gate_and_no_reprint"),
            ("skills/plan-roadmap/SKILL.md", r"plain-text\s+fallback", "picker only", "plan-roadmap:explore_first_gate_and_no_reprint"),
            ("skills/plan-roadmap/SKILL.md", tb._NO_REPRINT_RE.pattern, "always echo", "plan-roadmap:explore_first_gate_and_no_reprint"),
            ("skills/plan-roadmap/SKILL.md", r"(?:roadmap\.py|\$ROADMAP_CLI)", "roadmap_tool", "plan-roadmap:roadmap_cli_and_hard_stop"),
            ("skills/plan-roadmap/SKILL.md", r"HARD STOP", "NOTE", "plan-roadmap:roadmap_cli_and_hard_stop"),
            ("skills/plan-roadmap/SKILL.md", r"Never\s+hand-edit\s+`?roadmap\.yaml`?", "Edit roadmap.yaml directly", "plan-roadmap:roadmap_cli_and_hard_stop"),
            ("skills/plan-roadmap/SKILL.md", r"malformed\s+YAML|invalid\s+active\s+YAML", "broken file", "plan-roadmap:roadmap_cli_and_hard_stop"),
            ("skills/plan-roadmap/SKILL.md", r"\bparking_log\b", "history_list", "plan-roadmap:parking_lot_active_force_guard"),
            ("skills/plan-roadmap/SKILL.md", r"--force\s+--reason[^\n]*explicit\s+user\s+confirmation", "--force silently", "plan-roadmap:parking_lot_active_force_guard"),
            ("skills/plan-roadmap/SKILL.md", r"\bmilestone\s+unpark\b", "milestone restore", "plan-roadmap:parking_lot_active_force_guard"),
            ("skills/plan-roadmap/SKILL.md", r"\bepic\s+unpark\b", "epic restore", "plan-roadmap:parking_lot_active_force_guard"),
            ("skills/plan-roadmap/SKILL.md", r"--general\b", "--global", "plan-roadmap:general_decision_tracking"),
            ("skills/plan-roadmap/SKILL.md", r"openspec/decisions/_general/", "openspec/notes/", "plan-roadmap:general_decision_tracking"),
            ("skills/plan-roadmap/SKILL.md", r"(?:decisions\.py|\$DECISIONS_CLI)\s+validate\b[^\n]*--all[^\n]*--strict", "decisions check", "plan-roadmap:general_decision_tracking"),
            ("skills/plan-roadmap/SKILL.md", r"Commit Plan", "Save Summary", "plan-roadmap:commit_plan_approval_and_no_reprint"),
            ("skills/plan-roadmap/SKILL.md", r"Never\s+run\s+(?:`?git\s+add`?\s+or\s+)?`?git\s+commit`?[^\n]*approv", "Run git commit directly", "plan-roadmap:commit_plan_approval_and_no_reprint"),
            ("skills/plan-roadmap/SKILL.md", r"\(Recommended\)\s*Approve,\s*commit,\s*and\s*start\s*plan-waves\s*for\s*<RE-ID>", "Approve commit only", "plan-roadmap:commit_plan_approval_and_no_reprint"),
            ("skills/plan-roadmap/SKILL.md", tb._NO_REPRINT_RE.pattern, "always echo", "plan-roadmap:commit_plan_approval_and_no_reprint"),
            ("skills/configure-flow/SKILL.md", r"(?:flow_config\.py|\$FLOW_CONFIG_CLI)", "cfg_tool", "configure-flow:flow_config_cli_and_hard_stop"),
            ("skills/configure-flow/SKILL.md", r"\bshow\s+--layers\b", "dump", "configure-flow:flow_config_cli_and_hard_stop"),
            ("skills/configure-flow/SKILL.md", r"\bresolve\b", "inspect", "configure-flow:flow_config_cli_and_hard_stop"),
            ("skills/configure-flow/SKILL.md", r"\binit\b", "setup", "configure-flow:flow_config_cli_and_hard_stop"),
            ("skills/configure-flow/SKILL.md", r"`set\b|\bset\s+--", "put", "configure-flow:flow_config_cli_and_hard_stop"),
            ("skills/configure-flow/SKILL.md", r"\bunset\b", "drop", "configure-flow:flow_config_cli_and_hard_stop"),
            ("skills/configure-flow/SKILL.md", r"\breset\b", "clear", "configure-flow:flow_config_cli_and_hard_stop"),
            ("skills/configure-flow/SKILL.md", r"\bvalidate\b", "check", "configure-flow:flow_config_cli_and_hard_stop"),
            ("skills/configure-flow/SKILL.md", r"\bdetect-docs\b", "scan-docs", "configure-flow:flow_config_cli_and_hard_stop"),
            ("skills/configure-flow/SKILL.md", r"HARD STOP", "NOTE", "configure-flow:flow_config_cli_and_hard_stop"),
            ("skills/configure-flow/SKILL.md", r"(?:malformed\s+YAML|invalid\s+active\s+YAML)[^\n]*file:line", "broken file", "configure-flow:flow_config_cli_and_hard_stop"),
            ("skills/configure-flow/SKILL.md", r"Never\s+hand-edit\s+YAML\s+to\s+bypass\s+the\s+CLI", "Edit YAML directly", "configure-flow:flow_config_cli_and_hard_stop"),
            ("skills/configure-flow/SKILL.md", r"--dry-run", "--run", "configure-flow:dry_run_preview_and_interactive_prompting"),
            ("skills/configure-flow/SKILL.md", r"ask_question[^\n]*request_user_input", "free-text", "configure-flow:dry_run_preview_and_interactive_prompting"),
            ("skills/configure-flow/SKILL.md", r"plain-text\s+fallback", "picker only", "configure-flow:dry_run_preview_and_interactive_prompting"),
            ("skills/configure-flow/SKILL.md", tb._NO_REPRINT_RE.pattern, "always echo", "configure-flow:dry_run_preview_and_interactive_prompting"),
            ("skills/configure-flow/SKILL.md", r"`?all`?\s*[,/]\s*`?implementer`?\s*[,/]\s*`?doc_writer`?\s*[,/]\s*(?:and\s+)?`?verifier`?", "roles", "configure-flow:subagent_roles_playbooks_and_gate_precedence"),
            ("skills/configure-flow/SKILL.md", r"openspec/instructions/", "notes/", "configure-flow:subagent_roles_playbooks_and_gate_precedence"),
            ("skills/configure-flow/SKILL.md", r"layer-aware\s+path-safety\s+boundaries", "path rules", "configure-flow:subagent_roles_playbooks_and_gate_precedence"),
            ("skills/configure-flow/SKILL.md", r"reject[^\n]*\.\.[^\n]*symlinks\s+escaping", "check paths", "configure-flow:subagent_roles_playbooks_and_gate_precedence"),
            ("skills/configure-flow/SKILL.md", r"gate\s+precedence[^\n]*MUST\s+NOT\s+weaken\s+mandatory[^\n]*gates", "guidance", "configure-flow:subagent_roles_playbooks_and_gate_precedence"),
            ("skills/configure-flow/SKILL.md", r"end-user-only[^\n]*subagents\.doc_writer[^\n]*template_path", "manual note", "configure-flow:subagent_roles_playbooks_and_gate_precedence"),
            ("skills/configure-flow/SKILL.md", r"~/\.config/openspec-flow/flow-config\.yaml", "~/.cfg.yaml", "configure-flow:sparse_project_overrides_and_reset"),
            ("skills/configure-flow/SKILL.md", r"openspec/flow-config\.yaml", "cfg.yaml", "configure-flow:sparse_project_overrides_and_reset"),
            ("skills/configure-flow/SKILL.md", r"\bunset\b[^\n]*--project", "drop --local", "configure-flow:sparse_project_overrides_and_reset"),
            ("skills/configure-flow/SKILL.md", r"\breset\b[^\n]*--project", "clear --local", "configure-flow:sparse_project_overrides_and_reset"),
            ("skills/configure-flow/SKILL.md", r"\bdocs\.\*", "doc_keys", "configure-flow:docs_templates_and_git_discipline"),
            ("skills/configure-flow/SKILL.md", r"\bdetect-docs\b", "scan-docs", "configure-flow:docs_templates_and_git_discipline"),
            ("skills/configure-flow/SKILL.md", r"uncommitted\s+by\s+default", "committed", "configure-flow:docs_templates_and_git_discipline"),
            ("skills/configure-flow/SKILL.md", r"Never\s+run\s+`?git\s+add`?\s+or\s+`?git\s+commit`?", "Run git commit", "configure-flow:docs_templates_and_git_discipline"),
        ]

        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            shutil.copytree(REPO_ROOT / "skills", tmp_root / "skills")
            baseline_path = tmp_root / "baseline.json"
            p_write = self._run_cli("--root", str(tmp_root), "--write-baseline", str(baseline_path))
            self.assertEqual(p_write.returncode, 0, msg=p_write.stderr)

            for idx, (rel_path, pattern, replacement, expected_anchor) in enumerate(mutations):
                target = tmp_root / rel_path
                original_text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
                mutated_text, count = re.subn(pattern, replacement, original_text, flags=re.IGNORECASE)
                self.assertGreater(count, 0, msg=f"Pattern {pattern!r} did not match {rel_path}")
                target.write_text(mutated_text, encoding="utf-8")

                if idx == 0:
                    proc = self._run_cli("--root", str(tmp_root), "--check", "--baseline", str(baseline_path))
                    rc, out = proc.returncode, proc.stdout
                else:
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc = tb.main(["--root", str(tmp_root), "--check", "--baseline", str(baseline_path)])
                    out = buf.getvalue()

                self.assertNotEqual(rc, 0, msg=f"Expected failure when removing {pattern}")
                self.assertIn(expected_anchor, out)

                # Restore original before next mutation
                target.write_text(original_text, encoding="utf-8")

    def test_plan_waves_commit_approval_regex_matches_both_phrasings(self) -> None:
        anchor_patterns = dict(tb._PLAN_WAVES_ANCHORS)["commit_plan_approval_and_no_reprint"]
        approval_re = dict(anchor_patterns)["mandatory approval before git commit"]
        self.assertIsNotNone(approval_re.search("Never run `git commit` until the user explicitly approves."))
        self.assertIsNotNone(approval_re.search("Never run `git add` or `git commit` until the user approves."))

    def test_native_interactive_gate_anchors_pass_for_both_skills(self) -> None:
        report = tb.run_benchmark(REPO_ROOT)
        inv = report["effectiveness_invariants"]
        self.assertTrue(inv["all_passed"], msg=inv["missing_anchors"])
        self.assertEqual(inv["total_checks"], 38)
        for skill_name in ("apply-flow", "plan-waves"):
            checks = {c["name"]: c for c in inv["skills"][skill_name]["checks"]}
            self.assertTrue(checks[f"{skill_name}:interactive_gate_prompting"]["passed"])
            self.assertTrue(checks[f"{skill_name}:conditional_commit_plan_chaining"]["passed"])

    def test_flow_config_and_user_manual_anchors_pass(self) -> None:
        report = tb.run_benchmark(REPO_ROOT)
        inv = report["effectiveness_invariants"]
        checks = {c["name"]: c for c in inv["skills"]["apply-flow"]["checks"]}
        self.assertTrue(checks["apply-flow:flow_config_and_user_manual"]["passed"], msg=inv["missing_anchors"])

    def test_subagent_role_instructions_and_manual_guardrails_anchors_pass(self) -> None:
        report = tb.run_benchmark(REPO_ROOT)
        inv = report["effectiveness_invariants"]
        checks = {c["name"]: c for c in inv["skills"]["apply-flow"]["checks"]}
        self.assertTrue(
            checks["apply-flow:subagent_role_instructions_and_manual_guardrails"]["passed"],
            msg=inv["missing_anchors"],
        )

    def test_configure_models_anchors_pass(self) -> None:
        report = tb.run_benchmark(REPO_ROOT)
        inv = report["effectiveness_invariants"]
        self.assertIn("configure-models", inv["skills"])
        skill_inv = inv["skills"]["configure-models"]
        self.assertTrue(skill_inv["passed"], msg=inv["missing_anchors"])
        checks = {c["name"]: c for c in skill_inv["checks"]}
        self.assertEqual(len(checks), 5)
        for anchor_name in (
            "policy_cli_and_hard_stop",
            "dry_run_preview_and_interactive_prompting",
            "verifier_floor_and_ceiling_guardrails",
            "sparse_project_overrides_and_reset",
            "multi_harness_fallback_and_git_discipline",
        ):
            self.assertTrue(checks[f"configure-models:{anchor_name}"]["passed"])

    def test_plan_roadmap_anchors_pass(self) -> None:
        report = tb.run_benchmark(REPO_ROOT)
        inv = report["effectiveness_invariants"]
        self.assertIn("plan-roadmap", inv["skills"])
        skill_inv = inv["skills"]["plan-roadmap"]
        self.assertTrue(skill_inv["passed"], msg=inv["missing_anchors"])
        checks = {c["name"]: c for c in skill_inv["checks"]}
        self.assertEqual(len(checks), 5)
        for anchor_name in (
            "explore_first_gate_and_no_reprint",
            "roadmap_cli_and_hard_stop",
            "parking_lot_active_force_guard",
            "general_decision_tracking",
            "commit_plan_approval_and_no_reprint",
        ):
            self.assertTrue(checks[f"plan-roadmap:{anchor_name}"]["passed"])

    def test_configure_flow_anchors_pass(self) -> None:
        report = tb.run_benchmark(REPO_ROOT)
        inv = report["effectiveness_invariants"]
        self.assertIn("configure-flow", inv["skills"])
        skill_inv = inv["skills"]["configure-flow"]
        self.assertTrue(skill_inv["passed"], msg=inv["missing_anchors"])
        checks = {c["name"]: c for c in skill_inv["checks"]}
        self.assertEqual(len(checks), 5)
        for anchor_name in (
            "flow_config_cli_and_hard_stop",
            "dry_run_preview_and_interactive_prompting",
            "subagent_roles_playbooks_and_gate_precedence",
            "sparse_project_overrides_and_reset",
            "docs_templates_and_git_discipline",
        ):
            self.assertTrue(checks[f"configure-flow:{anchor_name}"]["passed"])


class TranscriptIngestionTestCase(unittest.TestCase):
    def _run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(BENCHMARK_SCRIPT), *args],
            cwd=str(REPO_ROOT),
            text=True,
            capture_output=True,
            check=False,
        )

    def test_jsonl_and_markdown_transcripts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            jsonl_path = tmp_dir / "session.jsonl"
            jsonl_lines = [
                json.dumps({"role": "user", "content": "Implement phase 1 with apply-flow."}),
                json.dumps(
                    {
                        "role": "assistant",
                        "content": "Checking status first.",
                        "tool_calls": [
                            {"name": "run_command", "arguments": "openspec status --change demo --json"},
                            {
                                "name": "run_command",
                                "arguments": "python3 skills/apply-flow/scripts/decisions.py add --change demo --mode unattended --actor agent --stage planning --title x --choice y --why z",
                            },
                        ],
                    }
                ),
                json.dumps(
                    {
                        "role": "assistant",
                        "content": "Running openspec validate demo --strict and decisions.py validate --change demo --strict",
                    }
                ),
            ]
            jsonl_path.write_text("\n".join(jsonl_lines) + "\n", encoding="utf-8")

            md_path = tmp_dir / "session.md"
            md_path.write_text(
                "\n".join(
                    [
                        "## User",
                        "Please plan the epic.",
                        "",
                        "## Assistant",
                        "Running `openspec list --json` and `openspec validate epic-1 --strict`.",
                        "Recorded via `python3 skills/apply-flow/scripts/decisions.py promote --from-session s1 --to-change epic-1 --all`.",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )

            proc = self._run_cli(
                "--json",
                "--transcript",
                str(jsonl_path),
                "--transcript",
                str(md_path),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertIn("transcripts", payload)
            self.assertEqual(len(payload["transcripts"]), 2)

            tr_jsonl, tr_md = payload["transcripts"]
            self.assertEqual(tr_jsonl["format"], "jsonl")
            self.assertEqual(tr_jsonl["turns"], 3)
            self.assertEqual(tr_jsonl["openspec_calls"], 2)
            self.assertEqual(tr_jsonl["decisions_calls"], 2)
            self.assertGreater(tr_jsonl["bytes"], 0)
            self.assertEqual(tr_jsonl["lines"], 3)
            self.assertGreater(tr_jsonl["est_tokens"], 0)

            self.assertEqual(tr_md["format"], "markdown")
            self.assertEqual(tr_md["turns"], 2)
            self.assertEqual(tr_md["openspec_calls"], 2)
            self.assertEqual(tr_md["decisions_calls"], 1)
            self.assertGreater(tr_md["est_tokens"], 0)

    def test_missing_transcript_fails_cleanly(self) -> None:
        proc = self._run_cli("--transcript", "/nonexistent/missing-transcript-log.jsonl")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Cannot read transcript", proc.stderr)


_ACTIVE_STALE_REF_DIRS = (
    "skills",
    "scripts",
    ".claude-plugin",
    ".codex-plugin",
    ".antigravity-plugin",
    ".opencode",
)
_ACTIVE_STALE_REF_FILES = (
    ".github/workflows/release.yml",
    "README.md",
    "agent-plugin.json",
    "package.json",
    "plugin.json",
    "opencode.json",
)
_STALE_APPLY_WAVE_RE = re.compile(r"apply-wave", re.IGNORECASE)


def find_stale_apply_wave_references(root: Path) -> list[str]:
    """Scan active runtime, doc, CI, and manifest files for stale apply-wave references."""
    hits: list[str] = []
    candidates: list[Path] = []

    for rel_dir in _ACTIVE_STALE_REF_DIRS:
        dir_path = root / rel_dir
        if not dir_path.is_dir():
            continue
        for file_path in sorted(dir_path.rglob("*"), key=lambda p: p.as_posix()):
            if file_path.is_file() and "__pycache__" not in file_path.parts:
                candidates.append(file_path)

    for rel_file in _ACTIVE_STALE_REF_FILES:
        file_path = root / rel_file
        if file_path.is_file():
            candidates.append(file_path)

    for file_path in candidates:
        try:
            text = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        rel_posix = file_path.relative_to(root).as_posix()
        for line_no, line in enumerate(text.splitlines(), 1):
            if _STALE_APPLY_WAVE_RE.search(line):
                hits.append(f"{rel_posix}:{line_no}: {line.strip()}")

    return hits


class StaleApplyWaveReferenceTestCase(unittest.TestCase):
    def test_no_stale_apply_wave_references_in_active_files(self) -> None:
        hits = find_stale_apply_wave_references(REPO_ROOT)
        self.assertEqual(
            hits,
            [],
            msg="Found stale apply-wave reference(s):\n" + "\n".join(hits),
        )

    def test_stale_reference_guard_catches_regression_and_ignores_history(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            active_file = tmp_root / "skills" / "demo" / "SKILL.md"
            active_file.parent.mkdir(parents=True)
            active_file.write_text("ok line\nuse apply-wave here\n", encoding="utf-8")

            pycache_file = tmp_root / "scripts" / "__pycache__" / "cached.py"
            pycache_file.parent.mkdir(parents=True)
            pycache_file.write_text("apply-wave\n", encoding="utf-8")

            archive_file = tmp_root / "openspec" / "changes" / "archive" / "old.md"
            archive_file.parent.mkdir(parents=True)
            archive_file.write_text("historical apply-wave\n", encoding="utf-8")

            decisions_file = tmp_root / "openspec" / "decisions" / "D-001.md"
            decisions_file.parent.mkdir(parents=True)
            decisions_file.write_text("historical apply-wave\n", encoding="utf-8")

            readme_file = tmp_root / "README.md"
            readme_file.write_text("See APPLY-WAVE legacy doc\n", encoding="utf-8")

            binary_file = tmp_root / "skills" / "demo" / "blob.bin"
            binary_file.write_bytes(b"\xff\xfe\x00apply-wave")

            hits = find_stale_apply_wave_references(tmp_root)
            self.assertEqual(
                hits,
                [
                    "skills/demo/SKILL.md:2: use apply-wave here",
                    "README.md:1: See APPLY-WAVE legacy doc",
                ],
            )


if __name__ == "__main__":
    unittest.main()
