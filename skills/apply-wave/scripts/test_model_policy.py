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


if __name__ == "__main__":
    unittest.main()
