#!/usr/bin/env python3
"""Unit and CLI subprocess tests for skills/apply-wave/scripts/model_policy.py."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent
SCRIPT_PATH = SCRIPT_DIR / "model_policy.py"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import model_policy  # noqa: E402


class ModelPolicyUnitTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.openspec_dir = self.root / "openspec"
        self.openspec_dir.mkdir(parents=True)
        (self.root / "nested" / "deep").mkdir(parents=True)
        self._saved_env = {
            "OPENSPEC_FLOW_POLICY_PATH": os.environ.get("OPENSPEC_FLOW_POLICY_PATH"),
            "XDG_CONFIG_HOME": os.environ.get("XDG_CONFIG_HOME"),
        }
        os.environ["OPENSPEC_FLOW_POLICY_PATH"] = str(self.root / "global" / "model-policy.yaml")
        os.environ["XDG_CONFIG_HOME"] = str(self.root / "xdg")

    def tearDown(self) -> None:
        for key, prev in self._saved_env.items():
            if prev is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = prev
        self._tmp.cleanup()

    def test_default_schema_and_yaml_round_trip(self) -> None:
        default = model_policy.DEFAULT_POLICY
        self.assertEqual(default["version"], 1)
        self.assertEqual(
            tuple(default["bands"].keys()),
            ("mechanical", "routine", "complex", "complex_high", "verifier", "ceiling"),
        )
        self.assertEqual(
            default["bands"]["mechanical"]["prefer"],
            ["Gemini Helium (Medium)", "Gemini Hydrogen (Medium)"],
        )
        self.assertEqual(default["bands"]["mechanical"]["fallback"], "flash_lite")
        self.assertEqual(
            default["bands"]["routine"]["prefer"],
            ["Gemini Helium (High)", "Gemini Hydrogen (High)"],
        )
        self.assertEqual(default["bands"]["routine"]["fallback"], "flash")
        self.assertEqual(default["bands"]["complex"]["prefer"], ["Gemini Neon (Medium)"])
        self.assertEqual(default["bands"]["complex"]["fallback"], "pro")
        self.assertEqual(default["bands"]["complex_high"]["prefer"], ["Gemini Neon (High)"])
        self.assertEqual(default["bands"]["complex_high"]["fallback"], "pro")
        self.assertEqual(default["bands"]["verifier"]["prefer"], ["Gemini Neon (High)"])
        self.assertEqual(default["bands"]["verifier"]["fallback"], "inherit")
        self.assertEqual(
            default["bands"]["ceiling"]["prefer"],
            ["Gemini Neon (XHigh)", "Gemini Carbon (High)", "Gemini Carbon (Medium)"],
        )
        self.assertEqual(default["bands"]["ceiling"]["fallback"], "pro")
        self.assertTrue(default["bands"]["ceiling"]["requires_confirmation"])
        self.assertIn(r"^Orchestrator\b", default["exclude_patterns"])
        self.assertEqual(default["retry_escalation"]["logic_gap_step_up_after"], 1)
        self.assertEqual(default["retry_escalation"]["mechanical_miss_step_up_after"], 2)

        rendered = model_policy.render_default_yaml()
        parsed, line_map, parse_errors = model_policy.parse_policy_yaml(rendered, source="default.yaml")
        self.assertEqual(parse_errors, [])
        self.assertEqual(parsed, default)
        self.assertEqual(
            model_policy.validate_merged_policy(parsed, source="default.yaml", line_map=line_map),
            [],
        )

    def test_parser_happy_paths_inline_and_quoted(self) -> None:
        yaml_text = (
            "# Header comment\n"
            "version: 1 # inline comment\n"
            "exclude_patterns: ['^Orchestrator\\b', \"Gemini #1\"]\n"
            "retry_escalation:\n"
            "  logic_gap_step_up_after: 2\n"
            "bands:\n"
            "  complex:\n"
            "    prefer: [Gemini Neon (Medium), 'Gemini ''Carbon'' (High)']\n"
            "    fallback: pro\n"
            "    requires_confirmation: false\n"
        )
        data, line_map, errors = model_policy.parse_policy_yaml(yaml_text, source="ok.yaml")
        self.assertEqual(errors, [])
        self.assertEqual(data["version"], 1)
        # Single-quoted '\b' keeps literal backslash; double-quoted keeps literal '#'
        self.assertEqual(data["exclude_patterns"], [r"^Orchestrator\b", "Gemini #1"])
        self.assertEqual(
            data["bands"]["complex"]["prefer"],
            ["Gemini Neon (Medium)", "Gemini 'Carbon' (High)"],
        )
        self.assertEqual(line_map["bands.complex.fallback"], 9)
        self.assertEqual(model_policy.validate_policy_layer(data, source="ok.yaml", line_map=line_map), [])

    def test_parser_rejects_syntax_errors_with_file_and_line(self) -> None:
        cases = [
            (
                "tab indent",
                "version: 1\nbands:\n\tmechanical:\n\t  fallback: flash_lite\n",
                "test.yaml:3:",
                "Tab",
            ),
            (
                "odd indent",
                "version: 1\nbands:\n   mechanical:\n",
                "test.yaml:3:",
                "multiple of 2",
            ),
            (
                "indent jump",
                "version: 1\nbands:\n    mechanical:\n",
                "test.yaml:3:",
                "jump",
            ),
            (
                "anchor",
                "version: 1\nbands:\n  complex:\n    prefer: &ref [\"Gemini Neon (Medium)\"]\n",
                "test.yaml:4:",
                "anchors",
            ),
            (
                "alias",
                "version: 1\nexclude_patterns:\n  - *alias\n",
                "test.yaml:3:",
                "anchors",
            ),
            (
                "merge key",
                "version: 1\nbands:\n  <<: *base\n",
                "test.yaml:3:",
                "merge",
            ),
            (
                "duplicate key",
                "version: 1\nbands:\n  complex:\n    fallback: pro\n    fallback: inherit\n",
                "test.yaml:5:",
                "Duplicate key 'fallback'",
            ),
            (
                "missing colon",
                "version: 1\nnot_a_mapping\n",
                "test.yaml:2:",
                "Expected 'key: value'",
            ),
            (
                "missing space after colon",
                "version: 1\nfallback:pro\n",
                "test.yaml:2:",
                "whitespace after ':'",
            ),
            (
                "unclosed quote",
                "version: 1\nbands:\n  complex:\n    prefer:\n      - \"Gemini Neon (Medium)\n",
                "test.yaml:5:",
                "Unclosed quote",
            ),
            (
                "unclosed inline list",
                "version: 1\nexclude_patterns: [\"a\", \"b\"\n",
                "test.yaml:2:",
                "Unclosed inline list",
            ),
            (
                "trailing comma in inline list",
                "version: 1\nexclude_patterns: [\"a\", ]\n",
                "test.yaml:2:",
                "Empty element",
            ),
            (
                "inline dict",
                "version: 1\nretry_escalation: {logic_gap_step_up_after: 1}\n",
                "test.yaml:2:",
                "Inline mappings",
            ),
            (
                "document marker",
                "---\nversion: 1\n",
                "test.yaml:1:",
                "document markers",
            ),
        ]
        for label, content, expected_prefix, expected_substr in cases:
            with self.subTest(label=label):
                _, _, errors = model_policy.parse_policy_yaml(content, source="test.yaml")
                self.assertTrue(errors, f"Expected parse errors for {label}")
                self.assertTrue(
                    any(e.startswith(expected_prefix) and expected_substr in e for e in errors),
                    f"Expected '{expected_prefix}' + '{expected_substr}' in {errors}",
                )

    def test_schema_validation_rejects_unknown_keys_bad_types_and_bad_regex(self) -> None:
        bad_yaml = (
            "version: true\n"
            "unknown_top: 1\n"
            "exclude_patterns:\n"
            "  - \"[unclosed\"\n"
            "retry_escalation:\n"
            "  logic_gap_step_up_after: 0\n"
            "  bad_retry_key: 2\n"
            "bands:\n"
            "  nonexistent_band:\n"
            "    fallback: pro\n"
            "  complex:\n"
            "    preffer:\n"
            "      - \"Gemini Neon (Medium)\"\n"
            "    prefer: []\n"
            "    fallback: ultra\n"
            "    requires_confirmation: \"yes\"\n"
        )
        data, line_map, parse_errors = model_policy.parse_policy_yaml(bad_yaml, source="bad.yaml")
        self.assertEqual(parse_errors, [])
        errors = model_policy.validate_policy_layer(data, source="bad.yaml", line_map=line_map)
        expected = [
            ("bad.yaml:1:", "Invalid 'version'"),
            ("bad.yaml:2:", "Unknown top-level key 'unknown_top'"),
            ("bad.yaml:4:", "Invalid regex"),
            ("bad.yaml:6:", "integer >= 1"),
            ("bad.yaml:7:", "Unknown key 'bad_retry_key'"),
            ("bad.yaml:9:", "Unknown band 'nonexistent_band'"),
            ("bad.yaml:12:", "Unknown key 'preffer'"),
            ("bad.yaml:14:", "non-empty list"),
            ("bad.yaml:15:", "Invalid fallback 'ultra'"),
            ("bad.yaml:16:", "must be a boolean"),
        ]
        for prefix, substr in expected:
            self.assertTrue(
                any(err.startswith(prefix) and substr in err for err in errors),
                f"Missing diagnostic ({prefix}, {substr}) in {errors}",
            )

    def test_verifier_floor_enforcement(self) -> None:
        for bad_fallback in ("flash", "flash_lite"):
            with self.subTest(bad_fallback=bad_fallback):
                yaml_text = (
                    "bands:\n"
                    "  verifier:\n"
                    f"    fallback: {bad_fallback}\n"
                )
                data, line_map, parse_errors = model_policy.parse_policy_yaml(
                    yaml_text, source="vf.yaml"
                )
                self.assertEqual(parse_errors, [])
                errors = model_policy.validate_policy_layer(data, source="vf.yaml", line_map=line_map)
                self.assertTrue(
                    any("vf.yaml:3:" in e and "Verifier floor violation" in e for e in errors),
                    errors,
                )

        for bad_model in ("Gemini Helium (High)", "Gemini Hydrogen (High)", "flash"):
            with self.subTest(bad_model=bad_model):
                yaml_text = (
                    "bands:\n"
                    "  verifier:\n"
                    "    prefer:\n"
                    f'      - "{bad_model}"\n'
                )
                data, line_map, parse_errors = model_policy.parse_policy_yaml(
                    yaml_text, source="vm.yaml"
                )
                self.assertEqual(parse_errors, [])
                errors = model_policy.validate_policy_layer(data, source="vm.yaml", line_map=line_map)
                self.assertTrue(
                    any("vm.yaml:4:" in e and "Verifier floor violation" in e for e in errors),
                    errors,
                )

        ok_yaml = (
            "bands:\n"
            "  verifier:\n"
            '    prefer: ["Gemini Neon (High)", "Gemini Carbon (High)"]\n'
            "    fallback: pro\n"
        )
        data, line_map, parse_errors = model_policy.parse_policy_yaml(ok_yaml, source="ok.yaml")
        self.assertEqual(parse_errors, [])
        self.assertEqual(model_policy.validate_policy_layer(data, source="ok.yaml", line_map=line_map), [])

    def test_env_var_path_isolation_and_per_field_merge(self) -> None:
        # 1. OPENSPEC_FLOW_POLICY_PATH takes precedence over XDG_CONFIG_HOME
        self.assertEqual(
            model_policy.resolve_global_policy_path(),
            (self.root / "global" / "model-policy.yaml").resolve(),
        )

        # 2. XDG_CONFIG_HOME used when OPENSPEC_FLOW_POLICY_PATH is unset
        os.environ.pop("OPENSPEC_FLOW_POLICY_PATH", None)
        self.assertEqual(
            model_policy.resolve_global_policy_path(),
            (self.root / "xdg" / "openspec-flow" / "model-policy.yaml").resolve(),
        )

        # 3. Restore explicit path and test global + partial project per-field merge
        global_path = (self.root / "global" / "model-policy.yaml").resolve()
        os.environ["OPENSPEC_FLOW_POLICY_PATH"] = str(global_path)
        global_path.parent.mkdir(parents=True, exist_ok=True)
        global_path.write_text(
            "version: 1\n"
            "retry_escalation:\n"
            "  logic_gap_step_up_after: 2\n"
            "bands:\n"
            "  complex_high:\n"
            '    prefer: ["Gemini Carbon (Medium)"]\n'
            "    fallback: pro\n"
            "    requires_confirmation: false\n",
            encoding="utf-8",
        )

        project_path = self.openspec_dir / "model-policy.yaml"
        project_path.write_text(
            "bands:\n"
            "  complex_high:\n"
            "    requires_confirmation: true\n",
            encoding="utf-8",
        )

        discovered = model_policy.discover_openspec_dir(cwd=self.root / "nested" / "deep")
        self.assertEqual(discovered, self.openspec_dir.resolve())

        effective = model_policy.load_effective_policy(discovered)
        self.assertEqual(effective.errors, [])
        self.assertTrue(effective.configured)
        self.assertEqual(effective.active_sources, [global_path, project_path.resolve()])

        # Project overrides only requires_confirmation; prefer & fallback remain from global
        ch = effective.policy["bands"]["complex_high"]
        self.assertTrue(ch["requires_confirmation"])
        self.assertEqual(ch["prefer"], ["Gemini Carbon (Medium)"])
        self.assertEqual(ch["fallback"], "pro")

        # Global overrides logic_gap_step_up_after; mechanical_miss_step_up_after inherited from default
        self.assertEqual(effective.policy["retry_escalation"]["logic_gap_step_up_after"], 2)
        self.assertEqual(effective.policy["retry_escalation"]["mechanical_miss_step_up_after"], 2)

        # Other bands and exclude_patterns remain intact from built-in defaults
        self.assertEqual(effective.policy["bands"]["mechanical"], model_policy.DEFAULT_POLICY["bands"]["mechanical"])
        self.assertEqual(effective.policy["exclude_patterns"], model_policy.DEFAULT_POLICY["exclude_patterns"])

    def test_parse_available_models_and_exclusion_filtering(self) -> None:
        self.assertEqual(model_policy.parse_available_models(None), [])
        self.assertEqual(model_policy.parse_available_models(""), [])
        self.assertEqual(model_policy.parse_available_models(" , , "), [])
        self.assertEqual(
            model_policy.parse_available_models(
                " Gemini Hydrogen (High) , Gemini Neon (High), Gemini Hydrogen (High) "
            ),
            ["Gemini Hydrogen (High)", "Gemini Neon (High)"],
        )

        patterns = [r"^Orchestrator\b", r"Carbon"]
        self.assertTrue(model_policy.is_model_excluded("Orchestrator (Neon)", patterns))
        self.assertTrue(model_policy.is_model_excluded("Gemini Carbon (High)", patterns))
        self.assertFalse(model_policy.is_model_excluded("Gemini Neon (High)", patterns))

        # allow_orchestrator bypasses Orchestrator patterns, keeps non-Orchestrator patterns
        self.assertFalse(
            model_policy.is_model_excluded(
                "Orchestrator (Neon)", patterns, allow_orchestrator=True
            )
        )
        self.assertTrue(
            model_policy.is_model_excluded(
                "Gemini Carbon (High)", patterns, allow_orchestrator=True
            )
        )
        # Non-orchestrator pattern matching 'Neon' still excludes 'Orchestrator (Neon)'
        self.assertTrue(
            model_policy.is_model_excluded(
                "Orchestrator (Neon)", [r"^Orchestrator\b", r"Neon"], allow_orchestrator=True
            )
        )

        with self.assertRaises(model_policy.PolicyError):
            model_policy.is_model_excluded("Gemini Neon (High)", ["[unclosed"])

    def test_resolve_band_degradation_and_next_band_chain(self) -> None:
        effective = model_policy.load_effective_policy(self.openspec_dir)
        self.assertEqual(effective.errors, [])

        # Exact match prefers first available entry in prefer chain
        res_exact = model_policy.resolve_band(
            effective,
            "routine",
            available=["Gemini Hydrogen (High)", "Gemini Helium (High)"],
        )
        self.assertEqual(res_exact["selected_model"], "Gemini Helium (High)")
        self.assertEqual(res_exact["source"], "exact")
        self.assertFalse(res_exact["requires_confirmation"])
        self.assertEqual(res_exact["next_band"], "complex")

        # Degrades from Helium -> Hydrogen when Helium is absent
        res_degraded = model_policy.resolve_band(
            effective,
            "routine",
            available=["Gemini Hydrogen (High)", "Gemini Neon (High)"],
        )
        self.assertEqual(res_degraded["selected_model"], "Gemini Hydrogen (High)")
        self.assertEqual(res_degraded["source"], "exact")

        # Falls back cleanly when available is absent or contains only abstract tiers
        for avail in (None, [], ["inherit", "flash_lite", "flash", "pro"]):
            res_fb = model_policy.resolve_band(effective, "complex", available=avail)
            self.assertEqual(res_fb["selected_model"], "pro")
            self.assertEqual(res_fb["source"], "fallback")
            self.assertEqual(res_fb["next_band"], "complex_high")

        expected_chain = {
            "mechanical": ("flash_lite", False, "routine"),
            "routine": ("flash", False, "complex"),
            "complex": ("pro", False, "complex_high"),
            "complex_high": ("pro", False, "ceiling"),
            "verifier": ("inherit", False, "ceiling"),
            "ceiling": ("pro", True, None),
        }
        for band_name, (fallback, confirm, next_band) in expected_chain.items():
            resolved = model_policy.resolve_band(effective, band_name, available=None)
            self.assertEqual(resolved["selected_model"], fallback)
            self.assertEqual(resolved["source"], "fallback")
            self.assertEqual(resolved["requires_confirmation"], confirm)
            self.assertEqual(resolved["next_band"], next_band)

        with self.assertRaises(model_policy.PolicyError):
            model_policy.resolve_band(effective, "invalid_band")

        broken = model_policy.EffectivePolicy(
            policy=effective.policy,
            configured=True,
            active_sources=[],
            global_path=effective.global_path,
            project_path=effective.project_path,
            errors=["bad.yaml:1: broken"],
        )
        with self.assertRaises(model_policy.PolicyError):
            model_policy.resolve_band(broken, "complex")

    def test_presets_definitions_and_round_trip(self) -> None:
        self.assertEqual(model_policy.PRESET_ORDER, ("economy", "balanced", "quality"))
        self.assertEqual(model_policy.PRESETS["balanced"], model_policy.DEFAULT_POLICY)

        # Economy shifts implementation bands down while keeping verifier floor & ceiling confirm
        eco = model_policy.PRESETS["economy"]
        self.assertEqual(eco["bands"]["routine"]["fallback"], "flash_lite")
        self.assertEqual(eco["bands"]["complex"]["fallback"], "flash")
        self.assertEqual(eco["bands"]["verifier"]["prefer"], ["Gemini Neon (High)"])
        self.assertEqual(eco["bands"]["verifier"]["fallback"], "inherit")
        self.assertTrue(eco["bands"]["ceiling"]["requires_confirmation"])
        self.assertEqual(eco["retry_escalation"]["mechanical_miss_step_up_after"], 2)

        # Quality shifts implementation bands up with 1-fail mechanical retry step-up
        qual = model_policy.PRESETS["quality"]
        self.assertEqual(qual["bands"]["mechanical"]["fallback"], "flash")
        self.assertEqual(qual["bands"]["routine"]["fallback"], "pro")
        self.assertEqual(qual["bands"]["complex"]["prefer"], ["Gemini Neon (High)", "Gemini Neon (Medium)"])
        self.assertEqual(qual["bands"]["verifier"]["prefer"], ["Gemini Neon (High)"])
        self.assertEqual(qual["bands"]["verifier"]["fallback"], "inherit")
        self.assertTrue(qual["bands"]["ceiling"]["requires_confirmation"])
        self.assertEqual(qual["retry_escalation"]["mechanical_miss_step_up_after"], 1)

        # Every preset round-trips cleanly through render -> parse -> validate_merged_policy
        for preset_name in model_policy.PRESET_ORDER:
            with self.subTest(preset=preset_name):
                preset_data = model_policy.get_preset(preset_name)
                rendered = model_policy.render_policy_yaml(
                    preset_data, sparse=False, preset_name=preset_name
                )
                parsed, line_map, parse_errors = model_policy.parse_policy_yaml(
                    rendered, source=f"{preset_name}.yaml"
                )
                self.assertEqual(parse_errors, [])
                self.assertEqual(parsed, preset_data)
                self.assertEqual(
                    model_policy.validate_merged_policy(
                        parsed, source=f"{preset_name}.yaml", line_map=line_map
                    ),
                    [],
                )

        with self.assertRaises(model_policy.PolicyError) as ctx:
            model_policy.get_preset("nonexistent")
        self.assertIn("economy", str(ctx.exception))
        self.assertIn("balanced", str(ctx.exception))
        self.assertIn("quality", str(ctx.exception))

    def test_render_policy_yaml_sparse_and_escaping(self) -> None:
        sparse_data = {
            "version": 1,
            "exclude_patterns": [],
            "bands": {
                "complex": {
                    "prefer": ['Gemini "Quoted" \\Model'],
                }
            },
        }
        rendered = model_policy.render_policy_yaml(sparse_data, sparse=True)
        self.assertIn("exclude_patterns: []", rendered)
        self.assertNotIn("mechanical:", rendered)
        self.assertNotIn("retry_escalation:", rendered)
        parsed, line_map, parse_errors = model_policy.parse_policy_yaml(
            rendered, source="sparse.yaml"
        )
        self.assertEqual(parse_errors, [])
        self.assertEqual(parsed, sparse_data)
        self.assertEqual(
            model_policy.validate_policy_layer(parsed, source="sparse.yaml", line_map=line_map),
            [],
        )

    def test_effective_policy_provenance_default_global_and_sparse_project(self) -> None:
        # Unconfigured -> all 21 tracked keys attributed to "default"
        unconfigured = model_policy.load_effective_policy(self.openspec_dir)
        self.assertEqual(unconfigured.errors, [])
        self.assertIsNone(unconfigured.global_layer)
        self.assertIsNone(unconfigured.project_layer)
        self.assertEqual(len(unconfigured.provenance), 21)
        self.assertTrue(all(v == "default" for v in unconfigured.provenance.values()))

        # Sparse global layer sets one key differing from default and one matching default
        global_path = (self.root / "global" / "model-policy.yaml").resolve()
        global_path.parent.mkdir(parents=True, exist_ok=True)
        global_path.write_text(
            "version: 1\n"
            "retry_escalation:\n"
            "  logic_gap_step_up_after: 1\n"
            "bands:\n"
            "  complex:\n"
            '    prefer: ["Gemini Helium (High)", "Gemini Neon (Medium)"]\n'
            "    fallback: flash\n",
            encoding="utf-8",
        )
        global_only = model_policy.load_effective_policy(self.openspec_dir)
        self.assertEqual(global_only.errors, [])
        self.assertIsNotNone(global_only.global_layer)
        self.assertIsNone(global_only.project_layer)
        # Explicitly set in global even when matching default -> provenance is still "global"
        self.assertEqual(global_only.provenance["retry_escalation.logic_gap_step_up_after"], "global")
        self.assertEqual(global_only.provenance["retry_escalation.mechanical_miss_step_up_after"], "default")
        self.assertEqual(global_only.provenance["bands.complex.prefer"], "global")
        self.assertEqual(global_only.provenance["bands.complex.fallback"], "global")
        self.assertEqual(global_only.provenance["bands.complex.requires_confirmation"], "default")
        self.assertEqual(global_only.provenance["exclude_patterns"], "default")

        # Add sparse project override on only bands.complex.prefer
        project_path = self.openspec_dir / "model-policy.yaml"
        project_path.write_text(
            "version: 1\n"
            "bands:\n"
            "  complex:\n"
            '    prefer: ["Gemini Neon (High)"]\n',
            encoding="utf-8",
        )
        layered = model_policy.load_effective_policy(self.openspec_dir)
        self.assertEqual(layered.errors, [])
        self.assertIsNotNone(layered.global_layer)
        self.assertIsNotNone(layered.project_layer)
        self.assertEqual(layered.provenance["bands.complex.prefer"], "project")
        self.assertEqual(layered.provenance["bands.complex.fallback"], "global")
        self.assertEqual(layered.provenance["bands.complex.requires_confirmation"], "default")
        self.assertEqual(layered.provenance["bands.mechanical.prefer"], "default")
        self.assertEqual(layered.project_layer, {"version": 1, "bands": {"complex": {"prefer": ["Gemini Neon (High)"]}}})


class ModelPolicyCliTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.openspec_dir = self.root / "openspec"
        self.openspec_dir.mkdir(parents=True)
        (self.root / "nested" / "sub").mkdir(parents=True)
        self.global_policy = self.root / "isolated_global" / "model-policy.yaml"
        self.xdg_home = self.root / "isolated_xdg"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _build_env(self, use_xdg_only: bool = False) -> dict[str, str]:
        env = os.environ.copy()
        env["XDG_CONFIG_HOME"] = str(self.xdg_home)
        if use_xdg_only:
            env.pop("OPENSPEC_FLOW_POLICY_PATH", None)
        else:
            env["OPENSPEC_FLOW_POLICY_PATH"] = str(self.global_policy)
        return env

    def run_cli(
        self,
        *args: str,
        cwd: Path | None = None,
        expect_ok: bool = True,
        use_xdg_only: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        proc = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), *args],
            cwd=str(cwd or self.root),
            env=self._build_env(use_xdg_only=use_xdg_only),
            text=True,
            capture_output=True,
            check=False,
        )
        if expect_ok and proc.returncode != 0:
            self.fail(
                f"CLI failed unexpectedly (rc={proc.returncode}): {' '.join(args)}\n"
                f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
            )
        if not expect_ok and proc.returncode == 0:
            self.fail(
                f"CLI succeeded unexpectedly: {' '.join(args)}\nSTDOUT:\n{proc.stdout}"
            )
        return proc

    def test_help_and_validate_defaults_when_unconfigured(self) -> None:
        help_proc = self.run_cli("--help")
        self.assertIn("init", help_proc.stdout)
        self.assertIn("show", help_proc.stdout)
        self.assertIn("resolve", help_proc.stdout)
        self.assertIn("validate", help_proc.stdout)

        # Outside any openspec repo and without config files -> valid defaults, configured=False
        with tempfile.TemporaryDirectory() as outside:
            proc = self.run_cli("validate", "--all", "--strict", "--json", cwd=Path(outside))
            payload = json.loads(proc.stdout)
            self.assertTrue(payload["ok"])
            self.assertFalse(payload["configured"])
            self.assertEqual(payload["errors"], [])
            self.assertEqual(payload["checked_paths"], [])

    def test_init_global_and_project_and_overwrite_guard(self) -> None:
        # Global init via XDG_CONFIG_HOME (creates parent dirs)
        proc_global = self.run_cli("init", "--global", "--json", use_xdg_only=True)
        data_global = json.loads(proc_global.stdout)
        expected_xdg_path = (self.xdg_home / "openspec-flow" / "model-policy.yaml").resolve()
        self.assertEqual(Path(data_global["path"]), expected_xdg_path)
        self.assertEqual(data_global["scope"], "global")
        self.assertTrue(data_global["created"])
        self.assertTrue(data_global["valid"])
        self.assertTrue(expected_xdg_path.is_file())

        # Edit global file, verify re-running init without --force refuses to clobber
        expected_xdg_path.write_text("# user custom comment\nversion: 1\n", encoding="utf-8")
        self.run_cli("init", "--global", expect_ok=False, use_xdg_only=True)
        self.assertIn("user custom comment", expected_xdg_path.read_text(encoding="utf-8"))

        # With --force it overwrites cleanly
        self.run_cli("init", "--global", "--force", use_xdg_only=True)
        self.assertNotIn("user custom comment", expected_xdg_path.read_text(encoding="utf-8"))

        # Project init discovered from nested subdir
        proc_proj = self.run_cli(
            "init", "--project", "--json", cwd=self.root / "nested" / "sub"
        )
        data_proj = json.loads(proc_proj.stdout)
        expected_proj = (self.openspec_dir / "model-policy.yaml").resolve()
        self.assertEqual(Path(data_proj["path"]), expected_proj)
        self.assertEqual(data_proj["scope"], "project")
        self.assertTrue(expected_proj.is_file())

        # Project init fails outside any openspec repo without --openspec-dir
        with tempfile.TemporaryDirectory() as outside:
            self.run_cli("init", "--project", cwd=Path(outside), expect_ok=False)
            # Succeeds when --openspec-dir is provided (before subcommand)
            outside_openspec = Path(outside) / "openspec"
            outside_openspec.mkdir()
            proc_explicit = self.run_cli(
                "--openspec-dir", str(outside_openspec), "--json", "init", "--project",
                cwd=Path(outside),
            )
            self.assertEqual(
                Path(json.loads(proc_explicit.stdout)["path"]),
                (outside_openspec / "model-policy.yaml").resolve(),
            )

    def test_validate_path_and_all_strict_diagnostics(self) -> None:
        # Initialize both global and project via CLI
        self.run_cli("init", "--global")
        self.run_cli("init", "--project")
        ok_proc = self.run_cli("validate", "--all", "--strict", "--json")
        ok_data = json.loads(ok_proc.stdout)
        self.assertTrue(ok_data["ok"])
        self.assertTrue(ok_data["configured"])
        self.assertEqual(len(ok_data["checked_paths"]), 2)

        # Introduce typo key `preffer:` in project override -> fails with file:line
        project_file = self.openspec_dir / "model-policy.yaml"
        project_file.write_text(
            "bands:\n"
            "  complex:\n"
            "    preffer:\n"
            '      - "Gemini Neon (Medium)"\n',
            encoding="utf-8",
        )
        bad_all = self.run_cli("validate", "--all", "--strict", expect_ok=False)
        self.assertIn("model-policy.yaml:3:", bad_all.stdout)
        self.assertIn("preffer", bad_all.stdout)

        # Validate explicit --path with tab indentation -> fails with file:line
        tab_file = self.root / "tabbed.yaml"
        tab_file.write_text("version: 1\nbands:\n\tcomplex:\n\t  fallback: pro\n", encoding="utf-8")
        bad_tab = self.run_cli("validate", "--path", str(tab_file), "--strict", "--json", expect_ok=False)
        tab_data = json.loads(bad_tab.stdout)
        self.assertFalse(tab_data["ok"])
        self.assertTrue(any(":3:" in e and "Tab" in e for e in tab_data["errors"]))

        # Validate explicit --path with verifier floor violation -> fails with file:line
        vf_file = self.root / "bad_verifier.yaml"
        vf_file.write_text(
            "bands:\n"
            "  verifier:\n"
            '    prefer: ["Gemini Helium (High)"]\n'
            "    fallback: flash\n",
            encoding="utf-8",
        )
        bad_vf = self.run_cli("validate", "--path", str(vf_file), "--strict", "--json", expect_ok=False)
        vf_data = json.loads(bad_vf.stdout)
        self.assertFalse(vf_data["ok"])
        self.assertEqual(len(vf_data["errors"]), 2)
        self.assertTrue(any(":3:" in e and "Verifier floor" in e for e in vf_data["errors"]))
        self.assertTrue(any(":4:" in e and "Verifier floor" in e for e in vf_data["errors"]))

    def test_resolve_cli_live_enum_degradation_and_orchestrator_override(self) -> None:
        # Helium absent -> degrades to Hydrogen
        proc_json = self.run_cli(
            "resolve",
            "--band",
            "routine",
            "--available",
            "Gemini Hydrogen (High),Gemini Neon (High),Orchestrator (Neon)",
            "--json",
        )
        payload = json.loads(proc_json.stdout)
        self.assertEqual(payload["band"], "routine")
        self.assertEqual(payload["selected_model"], "Gemini Hydrogen (High)")
        self.assertEqual(payload["source"], "exact")
        self.assertFalse(payload["requires_confirmation"])
        self.assertEqual(payload["next_band"], "complex")
        self.assertFalse(payload["configured"])

        proc_text = self.run_cli(
            "resolve",
            "--band",
            "routine",
            "--available",
            "Gemini Hydrogen (High),Gemini Neon (High),Orchestrator (Neon)",
        )
        self.assertEqual(
            proc_text.stdout.strip(),
            "routine: Gemini Hydrogen (High) (source=exact, confirm=false, next=complex)",
        )

        # Missing or abstract-only --available falls back cleanly
        for extra_args in ([], ["--available", "inherit,flash_lite,flash,pro"]):
            fb_proc = self.run_cli("resolve", "--band", "complex", *extra_args, "--json")
            fb_data = json.loads(fb_proc.stdout)
            self.assertEqual(fb_data["selected_model"], "pro")
            self.assertEqual(fb_data["source"], "fallback")
            self.assertFalse(fb_data["requires_confirmation"])
            self.assertEqual(fb_data["next_band"], "complex_high")

        # Ceiling confirmation & next=none
        ceiling_text = self.run_cli(
            "resolve",
            "--band",
            "ceiling",
            "--available",
            "Gemini Carbon (Medium)",
        )
        self.assertEqual(
            ceiling_text.stdout.strip(),
            "ceiling: Gemini Carbon (Medium) (source=exact, confirm=true, next=none)",
        )

        # Custom prefer including Orchestrator (Neon): excluded by default, allowed with --allow-orchestrator
        project_file = self.openspec_dir / "model-policy.yaml"
        project_file.write_text(
            "bands:\n"
            "  complex_high:\n"
            '    prefer: ["Orchestrator (Neon)", "Gemini Neon (High)"]\n',
            encoding="utf-8",
        )

        skipped_orch = json.loads(
            self.run_cli(
                "resolve",
                "--band",
                "complex_high",
                "--available",
                "Orchestrator (Neon),Gemini Neon (High)",
                "--json",
            ).stdout
        )
        self.assertEqual(skipped_orch["selected_model"], "Gemini Neon (High)")
        self.assertEqual(skipped_orch["source"], "exact")
        self.assertTrue(skipped_orch["configured"])

        fallback_orch = json.loads(
            self.run_cli(
                "resolve",
                "--band",
                "complex_high",
                "--available",
                "Orchestrator (Neon)",
                "--json",
            ).stdout
        )
        self.assertEqual(fallback_orch["selected_model"], "pro")
        self.assertEqual(fallback_orch["source"], "fallback")

        allowed_orch = json.loads(
            self.run_cli(
                "resolve",
                "--band",
                "complex_high",
                "--available",
                "Orchestrator (Neon),Gemini Neon (High)",
                "--allow-orchestrator",
                "--json",
            ).stdout
        )
        self.assertEqual(allowed_orch["selected_model"], "Orchestrator (Neon)")
        self.assertEqual(allowed_orch["source"], "exact")

    def test_show_unconfigured_vs_configured_and_layered_override(self) -> None:
        live_csv = "Gemini Helium (Medium),Gemini Hydrogen (Medium),Gemini Hydrogen (High),Gemini Neon (High)"

        # Before init -> unconfigured preview
        pre_text = self.run_cli("show", "--available", live_csv).stdout
        self.assertIn("Status: unconfigured (built-in defaults preview)", pre_text)
        self.assertIn("Active sources: none", pre_text)
        self.assertIn("| Band | Selected | Source | Confirm | Next | Fallback |", pre_text)
        self.assertIn("| mechanical | Gemini Helium (Medium) | exact | false | routine | flash_lite |", pre_text)
        self.assertIn("| routine | Gemini Hydrogen (High) | exact | false | complex | flash |", pre_text)
        self.assertIn("| complex | pro | fallback | false | complex_high | pro |", pre_text)

        pre_json = json.loads(self.run_cli("show", "--available", live_csv, "--json").stdout)
        self.assertFalse(pre_json["configured"])
        self.assertEqual(pre_json["sources"], [])
        self.assertEqual(Path(pre_json["global_path"]), self.global_policy.resolve())
        self.assertEqual(Path(pre_json["project_path"]), (self.openspec_dir / "model-policy.yaml").resolve())
        self.assertEqual(list(pre_json["bands"].keys()), list(model_policy.BAND_ORDER))
        self.assertEqual(pre_json["bands"]["verifier"]["selected_model"], "Gemini Neon (High)")
        self.assertEqual(pre_json["bands"]["verifier"]["source"], "exact")
        self.assertEqual(pre_json["bands"]["complex"]["selected_model"], "pro")
        self.assertEqual(pre_json["bands"]["complex"]["source"], "fallback")

        # Without --available, verifier falls back to inherit
        no_avail_json = json.loads(self.run_cli("show", "--json").stdout)
        self.assertEqual(no_avail_json["bands"]["verifier"]["selected_model"], "inherit")
        self.assertEqual(no_avail_json["bands"]["verifier"]["source"], "fallback")

        # Initialize global and apply a layered project override
        self.run_cli("init", "--global")
        project_file = self.openspec_dir / "model-policy.yaml"
        project_file.write_text(
            "bands:\n"
            "  mechanical:\n"
            '    prefer: ["Gemini Hydrogen (Medium)"]\n'
            "  complex_high:\n"
            "    requires_confirmation: true\n",
            encoding="utf-8",
        )

        post_text = self.run_cli("show", "--available", live_csv).stdout
        self.assertIn("Status: configured", post_text)
        self.assertIn(str(self.global_policy.resolve()), post_text)
        self.assertIn(str(project_file.resolve()), post_text)
        self.assertIn("| mechanical | Gemini Hydrogen (Medium) | exact | false | routine | flash_lite |", post_text)
        self.assertIn("| complex_high | Gemini Neon (High) | exact | true | ceiling | pro |", post_text)

        post_json = json.loads(self.run_cli("show", "--available", live_csv, "--json").stdout)
        self.assertTrue(post_json["configured"])
        self.assertEqual(
            post_json["sources"],
            [str(self.global_policy.resolve()), str(project_file.resolve())],
        )
        self.assertEqual(post_json["bands"]["mechanical"]["selected_model"], "Gemini Hydrogen (Medium)")
        self.assertTrue(post_json["bands"]["complex_high"]["requires_confirmation"])
        self.assertEqual(post_json["bands"]["complex_high"]["selected_model"], "Gemini Neon (High)")

    def test_resolve_and_show_error_exits(self) -> None:
        bad_band_text = self.run_cli("resolve", "--band", "unknown_band", expect_ok=False)
        self.assertEqual(bad_band_text.returncode, 1)
        self.assertIn("Unknown band 'unknown_band'", bad_band_text.stderr)

        bad_band_json = self.run_cli("resolve", "--band", "unknown_band", "--json", expect_ok=False)
        self.assertEqual(bad_band_json.returncode, 1)
        err_payload = json.loads(bad_band_json.stderr)
        self.assertIn("Unknown band 'unknown_band'", err_payload["error"])

        project_file = self.openspec_dir / "model-policy.yaml"
        project_file.write_text(
            "bands:\n"
            "  complex:\n"
            "    fallback: invalid_tier\n",
            encoding="utf-8",
        )
        bad_resolve = self.run_cli("resolve", "--band", "complex", expect_ok=False)
        self.assertEqual(bad_resolve.returncode, 1)
        self.assertIn("model-policy.yaml:3:", bad_resolve.stderr)

        bad_show = self.run_cli("show", "--json", expect_ok=False)
        self.assertEqual(bad_show.returncode, 1)
        show_err = json.loads(bad_show.stderr)
        self.assertIn("model-policy.yaml:3:", show_err["error"])

    def test_presets_cli_text_and_json_with_live_enum(self) -> None:
        live_csv = (
            "Gemini Helium (Medium),Gemini Helium (High),"
            "Gemini Neon (Medium),Gemini Neon (High),Gemini Neon (XHigh)"
        )
        proc_json = self.run_cli("presets", "--available", live_csv, "--json")
        payload = json.loads(proc_json.stdout)
        self.assertEqual(payload["preset_order"], ["economy", "balanced", "quality"])
        self.assertEqual(set(payload["presets"].keys()), {"economy", "balanced", "quality"})

        eco_bands = payload["presets"]["economy"]["bands"]
        self.assertEqual(eco_bands["routine"]["selected_model"], "Gemini Helium (Medium)")
        self.assertEqual(eco_bands["complex"]["selected_model"], "Gemini Helium (High)")
        self.assertEqual(eco_bands["verifier"]["selected_model"], "Gemini Neon (High)")
        self.assertTrue(eco_bands["ceiling"]["requires_confirmation"])

        qual_bands = payload["presets"]["quality"]["bands"]
        self.assertEqual(qual_bands["mechanical"]["selected_model"], "Gemini Helium (High)")
        self.assertEqual(qual_bands["routine"]["selected_model"], "Gemini Neon (Medium)")
        self.assertEqual(qual_bands["complex"]["selected_model"], "Gemini Neon (High)")
        self.assertEqual(
            payload["presets"]["quality"]["retry_escalation"]["mechanical_miss_step_up_after"],
            1,
        )

        # Without --available -> resolves to fallback tiers
        fb_payload = json.loads(self.run_cli("presets", "--json").stdout)
        self.assertEqual(
            fb_payload["presets"]["economy"]["bands"]["routine"]["selected_model"],
            "flash_lite",
        )
        self.assertEqual(
            fb_payload["presets"]["balanced"]["bands"]["verifier"]["selected_model"],
            "inherit",
        )

        proc_text = self.run_cli("presets", "--available", live_csv)
        self.assertIn("Preset: economy", proc_text.stdout)
        self.assertIn("Preset: balanced", proc_text.stdout)
        self.assertIn("Preset: quality", proc_text.stdout)

    def test_init_preset_and_dry_run(self) -> None:
        # Dry-run preview validates without touching disk
        dry_proc = self.run_cli("init", "--global", "--preset", "economy", "--dry-run", "--json")
        dry_data = json.loads(dry_proc.stdout)
        self.assertEqual(Path(dry_data["path"]), self.global_policy.resolve())
        self.assertEqual(dry_data["scope"], "global")
        self.assertEqual(dry_data["preset"], "economy")
        self.assertTrue(dry_data["dry_run"])
        self.assertFalse(dry_data["created"])
        self.assertTrue(dry_data["valid"])
        self.assertIn("Preset: economy", dry_data["yaml"])
        self.assertFalse(self.global_policy.exists())

        # Unknown preset fails cleanly without touching disk
        bad_preset = self.run_cli(
            "init", "--global", "--preset", "nonexistent", expect_ok=False
        )
        self.assertIn("economy", bad_preset.stderr)
        self.assertIn("balanced", bad_preset.stderr)
        self.assertIn("quality", bad_preset.stderr)
        self.assertFalse(self.global_policy.exists())

        # Real write with quality preset
        real_proc = self.run_cli("init", "--global", "--preset", "quality", "--json")
        real_data = json.loads(real_proc.stdout)
        self.assertEqual(real_data["preset"], "quality")
        self.assertTrue(real_data["created"])
        self.assertTrue(self.global_policy.is_file())
        self.run_cli("validate", "--all", "--strict")
        show_data = json.loads(self.run_cli("show", "--json").stdout)
        self.assertEqual(show_data["retry_escalation"]["mechanical_miss_step_up_after"], 1)
        self.assertEqual(show_data["bands"]["mechanical"]["fallback"], "flash")

    def test_set_scalar_list_and_sparse_project_creation(self) -> None:
        project_file = self.openspec_dir / "model-policy.yaml"
        self.assertFalse(project_file.exists())

        # Dry-run set does not create file
        dry_set = json.loads(
            self.run_cli(
                "set", "--project", "bands.complex.prefer", "Gemini Neon (High)", "--dry-run", "--json"
            ).stdout
        )
        self.assertTrue(dry_set["dry_run"])
        self.assertTrue(dry_set["valid"])
        self.assertEqual(dry_set["value"], ["Gemini Neon (High)"])
        self.assertFalse(project_file.exists())

        # Sparse project creation writes only version + overridden key
        set_proc = self.run_cli(
            "set", "--project", "bands.complex.prefer", "Gemini Neon (High)", "--json"
        )
        set_data = json.loads(set_proc.stdout)
        self.assertEqual(set_data["action"], "created")
        self.assertEqual(set_data["scope"], "project")
        self.assertTrue(project_file.is_file())

        parsed, _, parse_errors = model_policy.parse_policy_yaml(
            project_file.read_text(encoding="utf-8"), source=str(project_file)
        )
        self.assertEqual(parse_errors, [])
        self.assertEqual(
            parsed,
            {
                "version": 1,
                "bands": {
                    "complex": {
                        "prefer": ["Gemini Neon (High)"],
                    }
                },
            },
        )
        self.run_cli("validate", "--all", "--strict")

        # Scalar mutations on sparse project layer
        self.run_cli("set", "--project", "bands.complex.fallback", "inherit")
        self.run_cli("set", "--project", "bands.complex_high.requires_confirmation", "true")
        self.run_cli("set", "--project", "retry_escalation.logic_gap_step_up_after", "3")
        self.run_cli("set", "--project", "exclude_patterns", "[]")
        self.run_cli("validate", "--all", "--strict")

        show_data = json.loads(self.run_cli("show", "--json").stdout)
        self.assertEqual(show_data["bands"]["complex"]["prefer"], ["Gemini Neon (High)"])
        self.assertEqual(show_data["bands"]["complex"]["fallback"], "inherit")
        self.assertTrue(show_data["bands"]["complex_high"]["requires_confirmation"])
        self.assertEqual(show_data["retry_escalation"]["logic_gap_step_up_after"], 3)
        self.assertEqual(show_data["retry_escalation"]["mechanical_miss_step_up_after"], 2)
        self.assertEqual(show_data["exclude_patterns"], [])

        # Comma-separated & multi-arg list replace
        self.run_cli(
            "set", "--project", "bands.routine.prefer", "Gemini Neon (Medium),Gemini Helium (High)"
        )
        self.assertEqual(
            json.loads(self.run_cli("show", "--json").stdout)["bands"]["routine"]["prefer"],
            ["Gemini Neon (Medium)", "Gemini Helium (High)"],
        )

        # Global set when global file does not exist starts from DEFAULT_POLICY
        self.assertFalse(self.global_policy.exists())
        self.run_cli("set", "--global", "retry_escalation.mechanical_miss_step_up_after", "1")
        self.assertTrue(self.global_policy.is_file())
        g_parsed, _, g_errs = model_policy.parse_policy_yaml(
            self.global_policy.read_text(encoding="utf-8"), source=str(self.global_policy)
        )
        self.assertEqual(g_errs, [])
        self.assertEqual(set(g_parsed["bands"].keys()), set(model_policy.BAND_ORDER))
        self.assertEqual(g_parsed["retry_escalation"]["mechanical_miss_step_up_after"], 1)

    def test_set_list_append_and_remove_with_sparse_seeding(self) -> None:
        # Global append & deduplication & remove
        self.run_cli("init", "--global")
        self.run_cli(
            "set", "--global", "bands.routine.prefer", "Gemini Neon (Medium)", "--append"
        )
        # Appending again does not duplicate
        self.run_cli(
            "set", "--global", "bands.routine.prefer", "Gemini Neon (Medium)", "--append"
        )
        show_after_append = json.loads(self.run_cli("show", "--json").stdout)
        self.assertEqual(
            show_after_append["bands"]["routine"]["prefer"],
            ["Gemini Helium (High)", "Gemini Hydrogen (High)", "Gemini Neon (Medium)"],
        )

        self.run_cli(
            "set", "--global", "bands.routine.prefer", "Gemini Neon (Medium)", "--remove"
        )
        show_after_remove = json.loads(self.run_cli("show", "--json").stdout)
        self.assertEqual(
            show_after_remove["bands"]["routine"]["prefer"],
            ["Gemini Helium (High)", "Gemini Hydrogen (High)"],
        )

        # Sparse project --append seeds from lower layers (global < defaults)
        project_file = self.openspec_dir / "model-policy.yaml"
        self.assertFalse(project_file.exists())
        self.run_cli(
            "set", "--project", "bands.routine.prefer", "Gemini Neon (Medium)", "--append"
        )
        p_parsed, _, p_errs = model_policy.parse_policy_yaml(
            project_file.read_text(encoding="utf-8"), source=str(project_file)
        )
        self.assertEqual(p_errs, [])
        self.assertEqual(
            p_parsed,
            {
                "version": 1,
                "bands": {
                    "routine": {
                        "prefer": [
                            "Gemini Helium (High)",
                            "Gemini Hydrogen (High)",
                            "Gemini Neon (Medium)",
                        ]
                    }
                },
            },
        )

        # Removing all entries from prefer fails cleanly without modifying disk
        before_text = project_file.read_text(encoding="utf-8")
        err_empty = self.run_cli(
            "set",
            "--project",
            "bands.routine.prefer",
            "Gemini Helium (High)",
            "Gemini Hydrogen (High)",
            "Gemini Neon (Medium)",
            "--remove",
            expect_ok=False,
        )
        self.assertIn("non-empty", err_empty.stderr)
        self.assertEqual(project_file.read_text(encoding="utf-8"), before_text)

        # Removing last entry from exclude_patterns is allowed (empty list [])
        self.run_cli(
            "set", "--project", "exclude_patterns", r"^Orchestrator\b", "--remove"
        )
        self.assertEqual(
            json.loads(self.run_cli("show", "--json").stdout)["exclude_patterns"],
            [],
        )

        # --append/--remove on scalar key fails cleanly
        self.run_cli(
            "set", "--project", "bands.complex.fallback", "pro", "--append", expect_ok=False
        )

    def test_set_rejects_verifier_floor_and_invalid_inputs_before_write(self) -> None:
        project_file = self.openspec_dir / "model-policy.yaml"

        # Verifier fallback downgrade rejected before write
        bad_fb = self.run_cli(
            "set", "--project", "bands.verifier.fallback", "flash", expect_ok=False
        )
        self.assertIn("Verifier floor violation", bad_fb.stderr)
        self.assertFalse(project_file.exists())

        # Verifier prefer downgrade rejected before write
        bad_pref = self.run_cli(
            "set", "--global", "bands.verifier.prefer", "Gemini Helium (High)", expect_ok=False
        )
        self.assertIn("Verifier floor violation", bad_pref.stderr)
        self.assertFalse(self.global_policy.exists())

        # Invalid regex, invalid bool, invalid int, invalid key
        self.run_cli("set", "--project", "exclude_patterns", "[unclosed", expect_ok=False)
        self.run_cli("set", "--project", "bands.complex.requires_confirmation", "yes", expect_ok=False)
        self.run_cli("set", "--project", "retry_escalation.logic_gap_step_up_after", "0", expect_ok=False)
        self.run_cli("set", "--project", "bands.complex.unknown_field", "x", expect_ok=False)
        self.run_cli("set", "--project", "bands.complex", "pro", expect_ok=False)
        self.assertFalse(project_file.exists())

        # Malformed existing file cannot be silently mutated by set or unset
        project_file.write_text("version: 1\nbands:\n\tcomplex:\n", encoding="utf-8")
        bad_mut = self.run_cli(
            "set", "--project", "bands.complex.fallback", "pro", expect_ok=False
        )
        self.assertIn("Tab", bad_mut.stderr)

    def test_unset_leaf_section_pruning_auto_delete_and_noop(self) -> None:
        project_file = self.openspec_dir / "model-policy.yaml"

        # Unset on missing file -> idempotent no-op
        noop_missing = json.loads(
            self.run_cli("unset", "--project", "bands.complex", "--json").stdout
        )
        self.assertFalse(noop_missing["changed"])
        self.assertFalse(noop_missing["deleted"])
        self.assertEqual(noop_missing["action"], "noop")

        # Populate multiple sparse overrides
        self.run_cli("set", "--project", "bands.complex.prefer", "Gemini Neon (High)")
        self.run_cli("set", "--project", "bands.complex.fallback", "inherit")
        self.run_cli("set", "--project", "retry_escalation.logic_gap_step_up_after", "3")

        # Unset absent key -> idempotent no-op
        noop_absent = json.loads(
            self.run_cli("unset", "--project", "bands.mechanical.fallback", "--json").stdout
        )
        self.assertFalse(noop_absent["changed"])
        self.assertEqual(noop_absent["action"], "noop")

        # Unset leaf key -> keeps sibling prefer
        unset_leaf = json.loads(
            self.run_cli("unset", "--project", "bands.complex.fallback", "--json").stdout
        )
        self.assertTrue(unset_leaf["changed"])
        self.assertFalse(unset_leaf["deleted"])
        self.assertEqual(unset_leaf["action"], "updated")
        parsed, _, _ = model_policy.parse_policy_yaml(project_file.read_text(encoding="utf-8"))
        self.assertNotIn("fallback", parsed["bands"]["complex"])
        self.assertEqual(parsed["bands"]["complex"]["prefer"], ["Gemini Neon (High)"])

        # Unset whole band -> prunes empty bands section, keeps retry_escalation
        self.run_cli("unset", "--project", "bands.complex")
        parsed2, _, _ = model_policy.parse_policy_yaml(project_file.read_text(encoding="utf-8"))
        self.assertNotIn("bands", parsed2)
        self.assertIn("retry_escalation", parsed2)

        # Dry-run final unset reports deletion without unlinking
        dry_final = json.loads(
            self.run_cli("unset", "--project", "retry_escalation", "--dry-run", "--json").stdout
        )
        self.assertTrue(dry_final["changed"])
        self.assertTrue(dry_final["deleted"])
        self.assertTrue(dry_final["dry_run"])
        self.assertEqual(dry_final["action"], "deleted")
        self.assertTrue(project_file.is_file())

        # Real final unset deletes empty sparse file cleanly
        real_final = json.loads(
            self.run_cli("unset", "--project", "retry_escalation", "--json").stdout
        )
        self.assertTrue(real_final["changed"])
        self.assertTrue(real_final["deleted"])
        self.assertFalse(real_final["dry_run"])
        self.assertEqual(real_final["action"], "deleted")
        self.assertFalse(project_file.exists())

        show_after = json.loads(self.run_cli("show", "--json").stdout)
        self.assertFalse(show_after["configured"])

    def test_reset_project_and_global_with_preset_delete_and_dry_run(self) -> None:
        project_file = self.openspec_dir / "model-policy.yaml"

        # Reset project when absent -> no-op
        noop_proj = json.loads(self.run_cli("reset", "--project", "--json").stdout)
        self.assertFalse(noop_proj["changed"])
        self.assertEqual(noop_proj["action"], "noop")

        # Reset project rejects --preset
        bad_proj_preset = self.run_cli(
            "reset", "--project", "--preset", "economy", expect_ok=False
        )
        self.assertIn("init --project --preset", bad_proj_preset.stderr)

        # Create sparse project file, preview reset with --dry-run, then delete
        self.run_cli("set", "--project", "bands.complex.prefer", "Gemini Neon (High)")
        self.assertTrue(project_file.is_file())
        dry_proj = json.loads(
            self.run_cli("reset", "--project", "--dry-run", "--json").stdout
        )
        self.assertTrue(dry_proj["deleted"])
        self.assertTrue(dry_proj["dry_run"])
        self.assertTrue(project_file.is_file())

        real_proj = json.loads(self.run_cli("reset", "--project", "--json").stdout)
        self.assertTrue(real_proj["changed"])
        self.assertTrue(real_proj["deleted"])
        self.assertEqual(real_proj["action"], "deleted")
        self.assertFalse(project_file.exists())

        # Reset global --dry-run previews quality preset without writing
        dry_glob = json.loads(
            self.run_cli("reset", "--global", "--preset", "quality", "--dry-run", "--json").stdout
        )
        self.assertEqual(dry_glob["preset"], "quality")
        self.assertTrue(dry_glob["dry_run"])
        self.assertFalse(self.global_policy.exists())

        # Reset global --preset quality writes quality preset
        real_glob = json.loads(
            self.run_cli("reset", "--global", "--preset", "quality", "--json").stdout
        )
        self.assertEqual(real_glob["preset"], "quality")
        self.assertEqual(real_glob["action"], "reset")
        self.assertTrue(self.global_policy.is_file())
        self.assertEqual(
            json.loads(self.run_cli("show", "--json").stdout)["retry_escalation"][
                "mechanical_miss_step_up_after"
            ],
            1,
        )

        # Reset global default (no --preset) resets back to balanced
        bal_glob = json.loads(self.run_cli("reset", "--global", "--json").stdout)
        self.assertEqual(bal_glob["preset"], "balanced")
        self.assertEqual(
            json.loads(self.run_cli("show", "--json").stdout)["retry_escalation"][
                "mechanical_miss_step_up_after"
            ],
            2,
        )

        # Reset global rejects --delete + --preset
        self.run_cli(
            "reset", "--global", "--delete", "--preset", "economy", expect_ok=False
        )

        # Reset global --delete removes global file cleanly; repeat is no-op
        del_glob = json.loads(self.run_cli("reset", "--global", "--delete", "--json").stdout)
        self.assertTrue(del_glob["changed"])
        self.assertTrue(del_glob["deleted"])
        self.assertFalse(self.global_policy.exists())

        noop_glob = json.loads(self.run_cli("reset", "--global", "--delete", "--json").stdout)
        self.assertFalse(noop_glob["changed"])
        self.assertEqual(noop_glob["action"], "noop")

    def test_show_layers_text_and_json_and_legacy_compatibility(self) -> None:
        live_csv = "Gemini Helium (High),Gemini Neon (Medium),Gemini Neon (High)"
        self.global_policy.parent.mkdir(parents=True, exist_ok=True)
        self.global_policy.write_text(
            "version: 1\n"
            "retry_escalation:\n"
            "  mechanical_miss_step_up_after: 1\n"
            "bands:\n"
            "  complex:\n"
            "    fallback: flash\n",
            encoding="utf-8",
        )
        project_file = self.openspec_dir / "model-policy.yaml"
        project_file.write_text(
            "version: 1\n"
            "bands:\n"
            "  complex:\n"
            '    prefer: ["Gemini Neon (High)"]\n',
            encoding="utf-8",
        )

        # Legacy show (without --layers) stays strictly backward-compatible
        legacy_json = json.loads(self.run_cli("show", "--available", live_csv, "--json").stdout)
        self.assertNotIn("provenance", legacy_json)
        for band_entry in legacy_json["bands"].values():
            self.assertNotIn("field_layers", band_entry)
        legacy_text = self.run_cli("show", "--available", live_csv).stdout
        self.assertNotIn("Layers (prefer/fallback/confirm)", legacy_text)
        self.assertIn("| Band | Selected | Source | Confirm | Next | Fallback |", legacy_text)
        self.assertIn("Retry escalation: logic_gap=1, mechanical_miss=1", legacy_text)

        # show --layers adds full provenance and per-band field_layers in JSON
        layers_json = json.loads(
            self.run_cli("show", "--layers", "--available", live_csv, "--json").stdout
        )
        self.assertIn("provenance", layers_json)
        prov = layers_json["provenance"]
        self.assertEqual(prov["exclude_patterns"], "default")
        self.assertEqual(prov["retry_escalation.logic_gap_step_up_after"], "default")
        self.assertEqual(prov["retry_escalation.mechanical_miss_step_up_after"], "global")
        self.assertEqual(prov["bands.complex.prefer"], "project")
        self.assertEqual(prov["bands.complex.fallback"], "global")
        self.assertEqual(prov["bands.complex.requires_confirmation"], "default")
        self.assertEqual(
            layers_json["bands"]["complex"]["field_layers"],
            {
                "prefer": "project",
                "fallback": "global",
                "requires_confirmation": "default",
            },
        )
        self.assertEqual(layers_json["bands"]["complex"]["selected_model"], "Gemini Neon (High)")

        # show --layers text output renders inline layer tags and the Layers column
        layers_text = self.run_cli("show", "--layers", "--available", live_csv).stdout
        self.assertIn(
            "Retry escalation: logic_gap=1 (default), mechanical_miss=1 (global)",
            layers_text,
        )
        self.assertIn("Exclude patterns: ^Orchestrator\\b (default)", layers_text)
        self.assertIn(
            "| Band | Selected | Source | Confirm | Next | Fallback | Layers (prefer/fallback/confirm) |",
            layers_text,
        )
        self.assertIn(
            "| complex | Gemini Neon (High) | exact | false | complex_high | flash | project/global/default |",
            layers_text,
        )

    def test_diff_unconfigured_balanced_layered_simulation_and_non_mutation(self) -> None:
        live_csv = (
            "Gemini Helium (Medium),Gemini Helium (High),"
            "Gemini Neon (Medium),Gemini Neon (High),Orchestrator (Neon)"
        )
        project_file = self.openspec_dir / "model-policy.yaml"

        # 1. Unconfigured -> 0 changes, no files created
        unconf_json = json.loads(self.run_cli("diff", "--json").stdout)
        self.assertFalse(unconf_json["configured"])
        self.assertEqual(unconf_json["change_count"], 0)
        self.assertEqual(unconf_json["changes"], [])
        self.assertIsNone(unconf_json["simulation"]["live"])
        self.assertEqual(
            unconf_json["simulation"]["fallback_only"]["verifier"]["selected_model"],
            "inherit",
        )
        self.assertEqual(
            unconf_json["simulation"]["fallback_only"]["ceiling"]["requires_confirmation"],
            True,
        )
        unconf_text = self.run_cli("diff").stdout
        self.assertIn("No differences from built-in defaults.", unconf_text)
        self.assertIn("| routine | n/a | flash | false | complex |", unconf_text)
        self.assertFalse(self.global_policy.exists())
        self.assertFalse(project_file.exists())

        # 2. Global initialized to balanced default -> 0 diff entries, but show --layers reports global
        self.run_cli("init", "--global", "--preset", "balanced")
        bal_diff = json.loads(self.run_cli("diff", "--json").stdout)
        self.assertTrue(bal_diff["configured"])
        self.assertEqual(bal_diff["change_count"], 0)
        self.assertEqual(bal_diff["changes"], [])
        bal_layers = json.loads(self.run_cli("show", "--layers", "--json").stdout)
        self.assertEqual(bal_layers["provenance"]["bands.complex.prefer"], "global")

        # 3. Global economy preset + sparse project overrides (including one reverting to default)
        self.run_cli("init", "--global", "--preset", "economy", "--force")
        self.run_cli("set", "--project", "bands.complex.prefer", "Gemini Neon (High)")
        self.run_cli("set", "--project", "bands.routine.fallback", "flash")
        self.run_cli(
            "set", "--project", "bands.complex_high.prefer", "Orchestrator (Neon)", "Gemini Neon (High)"
        )

        # Snapshot contents before running diff to guarantee read-only non-mutation
        global_before = self.global_policy.read_text(encoding="utf-8")
        project_before = project_file.read_text(encoding="utf-8")

        diff_json = json.loads(
            self.run_cli("diff", "--available", live_csv, "--json").stdout
        )
        self.assertTrue(diff_json["configured"])
        by_key = {entry["key"]: entry for entry in diff_json["changes"]}

        # Project override on bands.complex.prefer shows default, global (economy), project, effective
        self.assertIn("bands.complex.prefer", by_key)
        c_pref = by_key["bands.complex.prefer"]
        self.assertEqual(c_pref["layer"], "project")
        self.assertEqual(c_pref["default"], ["Gemini Neon (Medium)"])
        self.assertEqual(
            c_pref["global"],
            ["Gemini Helium (High)", "Gemini Hydrogen (High)", "Gemini Neon (Medium)"],
        )
        self.assertEqual(c_pref["project"], ["Gemini Neon (High)"])
        self.assertEqual(c_pref["effective"], ["Gemini Neon (High)"])

        # Project override reverting bands.routine.fallback to default still appears because global differs
        self.assertIn("bands.routine.fallback", by_key)
        r_fb = by_key["bands.routine.fallback"]
        self.assertEqual(r_fb["layer"], "project")
        self.assertEqual(r_fb["default"], "flash")
        self.assertEqual(r_fb["global"], "flash_lite")
        self.assertEqual(r_fb["project"], "flash")
        self.assertEqual(r_fb["effective"], "flash")

        # Global-only economy difference has project=None
        self.assertIn("bands.routine.prefer", by_key)
        self.assertEqual(by_key["bands.routine.prefer"]["layer"], "global")
        self.assertIsNone(by_key["bands.routine.prefer"]["project"])

        # Simulation compares live enum vs. abstract fallback tiers across all 6 bands
        sim = diff_json["simulation"]
        self.assertEqual(list(sim["live"].keys()), list(model_policy.BAND_ORDER))
        self.assertEqual(list(sim["fallback_only"].keys()), list(model_policy.BAND_ORDER))
        self.assertEqual(sim["live"]["complex"]["selected_model"], "Gemini Neon (High)")
        self.assertEqual(sim["live"]["complex"]["source"], "exact")
        self.assertEqual(sim["fallback_only"]["complex"]["selected_model"], "flash")
        self.assertEqual(sim["fallback_only"]["complex"]["source"], "fallback")
        # Orchestrator excluded by default in simulation
        self.assertEqual(sim["live"]["complex_high"]["selected_model"], "Gemini Neon (High)")

        # --allow-orchestrator applies to live simulation in diff
        diff_orch = json.loads(
            self.run_cli("diff", "--available", live_csv, "--allow-orchestrator", "--json").stdout
        )
        self.assertEqual(
            diff_orch["simulation"]["live"]["complex_high"]["selected_model"],
            "Orchestrator (Neon)",
        )

        # Text output formatting check
        diff_text = self.run_cli("diff", "--available", live_csv).stdout
        self.assertIn("| Key | Layer | Default | Global | Project | Effective |", diff_text)
        self.assertIn("Simulation:", diff_text)
        self.assertIn("| Band | Live | Fallback | Confirm | Next |", diff_text)
        self.assertIn("| complex | Gemini Neon (High) (exact) | flash | false | complex_high |", diff_text)

        # Non-mutation verified
        self.assertEqual(self.global_policy.read_text(encoding="utf-8"), global_before)
        self.assertEqual(project_file.read_text(encoding="utf-8"), project_before)

        # 4. Invalid policy fails diff fast with file:line diagnostic
        project_file.write_text("bands:\n  complex:\n    fallback: bad_tier\n", encoding="utf-8")
        bad_diff_text = self.run_cli("diff", expect_ok=False)
        self.assertEqual(bad_diff_text.returncode, 1)
        self.assertIn("model-policy.yaml:3:", bad_diff_text.stderr)
        bad_diff_json = self.run_cli("diff", "--json", expect_ok=False)
        self.assertEqual(bad_diff_json.returncode, 1)
        self.assertIn("model-policy.yaml:3:", json.loads(bad_diff_json.stderr)["error"])


if __name__ == "__main__":
    unittest.main()
