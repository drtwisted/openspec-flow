#!/usr/bin/env python3
"""Portable, zero-dependency OpenSpec model routing policy schema, parser, and CLI."""

from __future__ import annotations

import argparse
import copy
from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any

SCHEMA_VERSION = 1

BAND_ORDER = (
    "mechanical",
    "routine",
    "complex",
    "complex_high",
    "verifier",
    "ceiling",
)

BAND_NEXT: dict[str, str | None] = {
    "mechanical": "routine",
    "routine": "complex",
    "complex": "complex_high",
    "complex_high": "ceiling",
    "verifier": "ceiling",
    "ceiling": None,
}

VALID_FALLBACKS = ("flash_lite", "flash", "pro", "inherit")
VERIFIER_ALLOWED_FALLBACKS = ("inherit", "pro")
VERIFIER_FORBIDDEN_MODEL_RE = re.compile(r"(?i)\b(?:helium|hydrogen|flash)\b")

ALLOWED_TOP_KEYS = frozenset({"version", "exclude_patterns", "retry_escalation", "bands"})
ALLOWED_RETRY_KEYS = frozenset({"logic_gap_step_up_after", "mechanical_miss_step_up_after"})
ALLOWED_BAND_KEYS = frozenset({"prefer", "fallback", "requires_confirmation"})

DEFAULT_POLICY: dict[str, Any] = {
    "version": SCHEMA_VERSION,
    "exclude_patterns": [r"^Orchestrator\b"],
    "retry_escalation": {
        "logic_gap_step_up_after": 1,
        "mechanical_miss_step_up_after": 2,
    },
    "bands": {
        "mechanical": {
            "prefer": ["Gemini Helium (Medium)", "Gemini Hydrogen (Medium)"],
            "fallback": "flash_lite",
            "requires_confirmation": False,
        },
        "routine": {
            "prefer": ["Gemini Helium (High)", "Gemini Hydrogen (High)"],
            "fallback": "flash",
            "requires_confirmation": False,
        },
        "complex": {
            "prefer": ["Gemini Neon (Medium)"],
            "fallback": "pro",
            "requires_confirmation": False,
        },
        "complex_high": {
            "prefer": ["Gemini Neon (High)"],
            "fallback": "pro",
            "requires_confirmation": False,
        },
        "verifier": {
            "prefer": ["Gemini Neon (High)"],
            "fallback": "inherit",
            "requires_confirmation": False,
        },
        "ceiling": {
            "prefer": [
                "Gemini Neon (XHigh)",
                "Gemini Carbon (High)",
                "Gemini Carbon (Medium)",
            ],
            "fallback": "pro",
            "requires_confirmation": True,
        },
    },
}

_DOUBLE_QUOTE_ESCAPES = {
    "\\": "\\",
    '"': '"',
    "'": "'",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}


class PolicyError(Exception):
    """Domain or CLI usage error with a user-facing message."""


@dataclass
class EffectivePolicy:
    policy: dict[str, Any]
    configured: bool
    active_sources: list[Path]
    global_path: Path
    project_path: Path | None
    errors: list[str] = field(default_factory=list)
    checked_paths: list[Path] = field(default_factory=list)


@dataclass
class _MapFrame:
    indent: int
    mapping: dict[str, Any]
    path_prefix: str
    pending_key: str | None = None
    pending_line: int = 0
    pending_path: str = ""
    last_scalar_key: str | None = None


@dataclass
class _ListFrame:
    indent: int
    items: list[Any]
    path_prefix: str
    flush: bool = False


def render_default_yaml() -> str:
    """Render the commented balanced Approach 1 default policy YAML."""
    bands = DEFAULT_POLICY["bands"]
    retry = DEFAULT_POLICY["retry_escalation"]
    lines = [
        "# openspec-flow model routing policy (schema v1)",
        "# Precedence: built-in defaults < global (~/.config/openspec-flow/model-policy.yaml) < project (openspec/model-policy.yaml)",
        "# Overrides merge per field inside each band; omitted fields inherit from lower layers.",
        "",
        f"version: {SCHEMA_VERSION}",
        "",
        "# Regex patterns matching model names to exclude from automatic dispatch",
        "# (unless --allow-orchestrator is passed explicitly).",
        "exclude_patterns:",
    ]
    for pattern in DEFAULT_POLICY["exclude_patterns"]:
        escaped = pattern.replace("\\", "\\\\").replace('"', '\\"')
        lines.append(f'  - "{escaped}"')

    lines.extend(
        [
            "",
            "# Automatic retry escalation thresholds (failed attempts before stepping up one band).",
            "retry_escalation:",
            f"  logic_gap_step_up_after: {retry['logic_gap_step_up_after']}",
            f"  mechanical_miss_step_up_after: {retry['mechanical_miss_step_up_after']}",
            "",
            "# Capability bands in ascending order.",
            "# Allowed fallback tiers: flash_lite, flash, pro, inherit.",
            "# Note: verifier band cannot use flash/flash_lite fallback or Helium/Hydrogen/Flash models.",
            "bands:",
        ]
    )

    for band_name in BAND_ORDER:
        cfg = bands[band_name]
        lines.append(f"  {band_name}:")
        lines.append("    prefer:")
        for model_name in cfg["prefer"]:
            escaped_model = model_name.replace("\\", "\\\\").replace('"', '\\"')
            lines.append(f'      - "{escaped_model}"')
        lines.append(f"    fallback: {cfg['fallback']}")
        confirm_str = "true" if cfg["requires_confirmation"] else "false"
        lines.append(f"    requires_confirmation: {confirm_str}")
        if band_name != BAND_ORDER[-1]:
            lines.append("")

    return "\n".join(lines) + "\n"


def _join_path(prefix: str, key: str) -> str:
    return f"{prefix}.{key}" if prefix else key


def _strip_comment_and_validate_quotes(
    raw: str, source: str, line_no: int
) -> tuple[str, str | None]:
    """Strip outside-quote `#` comments and verify quote balance on a line."""
    in_single = False
    in_double = False
    escaped = False
    out: list[str] = []

    i = 0
    length = len(raw)
    while i < length:
        ch = raw[i]
        if in_double:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_double = False
        elif in_single:
            out.append(ch)
            if ch == "'":
                if i + 1 < length and raw[i + 1] == "'":
                    out.append("'")
                    i += 1
                else:
                    in_single = False
        else:
            if ch == "#":
                if i == 0 or raw[i - 1].isspace():
                    break
                out.append(ch)
            elif ch == '"':
                in_double = True
                out.append(ch)
            elif ch == "'":
                in_single = True
                out.append(ch)
            else:
                out.append(ch)
        i += 1

    if in_double or in_single:
        return "", f"{source}:{line_no}: Unclosed quote on line"
    return "".join(out).rstrip(), None


def _parse_double_quoted(raw: str, source: str, line_no: int) -> tuple[str, str | None]:
    """Parse a complete double-quoted string with standard escapes."""
    if len(raw) < 2 or raw[0] != '"' or raw[-1] != '"':
        return "", f"{source}:{line_no}: Malformed double-quoted string"
    chars: list[str] = []
    i = 1
    end = len(raw) - 1
    while i < end:
        ch = raw[i]
        if ch == "\\":
            i += 1
            if i >= end:
                return "", f"{source}:{line_no}: Dangling escape in double-quoted string"
            esc = raw[i]
            if esc in _DOUBLE_QUOTE_ESCAPES:
                chars.append(_DOUBLE_QUOTE_ESCAPES[esc])
            else:
                return "", f"{source}:{line_no}: Unsupported escape '\\{esc}' in double-quoted string"
        else:
            chars.append(ch)
        i += 1
    return "".join(chars), None


def _parse_single_quoted(raw: str, source: str, line_no: int) -> tuple[str, str | None]:
    """Parse a complete single-quoted string (`''` -> `'`)."""
    if len(raw) < 2 or raw[0] != "'" or raw[-1] != "'":
        return "", f"{source}:{line_no}: Malformed single-quoted string"
    inner = raw[1:-1]
    return inner.replace("''", "'"), None


def _consume_quoted_token(raw: str, start: int, source: str, line_no: int) -> tuple[str, int, str | None]:
    """Consume a single- or double-quoted token starting at `start`."""
    quote = raw[start]
    i = start + 1
    length = len(raw)
    if quote == '"':
        escaped = False
        while i < length:
            ch = raw[i]
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                val, err = _parse_double_quoted(raw[start : i + 1], source, line_no)
                return val, i + 1, err
            i += 1
        return "", length, f"{source}:{line_no}: Unclosed double quote"

    while i < length:
        if raw[i] == "'":
            if i + 1 < length and raw[i + 1] == "'":
                i += 2
                continue
            val, err = _parse_single_quoted(raw[start : i + 1], source, line_no)
            return val, i + 1, err
        i += 1
    return "", length, f"{source}:{line_no}: Unclosed single quote"


def _parse_scalar(raw: str, source: str, line_no: int) -> tuple[Any, str | None]:
    """Parse a quoted or plain scalar value."""
    token = raw.strip()
    if not token:
        return "", f"{source}:{line_no}: Empty scalar value"

    if token[0] in ('"', "'"):
        val, next_idx, err = _consume_quoted_token(token, 0, source, line_no)
        if err:
            return None, err
        if token[next_idx:].strip():
            return None, f"{source}:{line_no}: Unexpected trailing characters after quoted string"
        return val, None

    if token.startswith(("&", "*")):
        return None, f"{source}:{line_no}: YAML anchors and aliases ('&'/'*') are not supported"
    if token.startswith("!"):
        return None, f"{source}:{line_no}: YAML tags ('!') are not supported"
    if token.startswith("{"):
        return None, f"{source}:{line_no}: Inline mappings '{{...}}' are not supported; use 2-space blocks"
    if '"' in token or "'" in token:
        return None, f"{source}:{line_no}: Unexpected quote inside unquoted scalar"

    if token == "true":
        return True, None
    if token == "false":
        return False, None
    if re.fullmatch(r"-?[0-9]+", token):
        return int(token), None
    return token, None


def _parse_inline_list(raw: str, source: str, line_no: int) -> tuple[list[Any], str | None]:
    """Parse a single-line `[item1, item2]` bracket list."""
    text = raw.strip()
    if not text.startswith("["):
        return [], f"{source}:{line_no}: Expected '[' to start inline list"

    items: list[Any] = []
    i = 1
    length = len(text)

    while i < length and text[i].isspace():
        i += 1
    if i < length and text[i] == "]":
        if text[i + 1 :].strip():
            return [], f"{source}:{line_no}: Unexpected trailing characters after inline list"
        return [], None

    expect_item = True
    while i < length:
        while i < length and text[i].isspace():
            i += 1
        if i >= length:
            return [], f"{source}:{line_no}: Unclosed inline list '['"

        if expect_item:
            ch = text[i]
            if ch in (",", "]"):
                return [], f"{source}:{line_no}: Empty element in inline list"
            if ch in ('"', "'"):
                val, next_idx, err = _consume_quoted_token(text, i, source, line_no)
                if err:
                    return [], err
                items.append(val)
                i = next_idx
            else:
                start = i
                while i < length and text[i] not in (",", "]"):
                    if text[i] in ('"', "'"):
                        return [], f"{source}:{line_no}: Unexpected quote in unquoted inline list item"
                    i += 1
                piece = text[start:i].strip()
                if not piece:
                    return [], f"{source}:{line_no}: Empty element in inline list"
                val, err = _parse_scalar(piece, source, line_no)
                if err:
                    return [], err
                items.append(val)
            expect_item = False
        else:
            if text[i] == ",":
                i += 1
                expect_item = True
            elif text[i] == "]":
                if text[i + 1 :].strip():
                    return [], f"{source}:{line_no}: Unexpected trailing characters after inline list"
                return items, None
            else:
                return [], f"{source}:{line_no}: Expected ',' or ']' in inline list"

    return [], f"{source}:{line_no}: Unclosed inline list '['"


def _split_mapping_entry(content: str, source: str, line_no: int) -> tuple[str, str, str | None]:
    """Split `key: value` or `key:` outside quotes."""
    if content.startswith('"') or content.startswith("'"):
        key, idx, err = _consume_quoted_token(content, 0, source, line_no)
        if err:
            return "", "", err
        rest = content[idx:].lstrip()
        if not rest.startswith(":"):
            return "", "", f"{source}:{line_no}: Expected ':' after mapping key"
        after_colon = rest[1:]
        if after_colon and not after_colon[0].isspace():
            return "", "", f"{source}:{line_no}: Expected whitespace after ':'"
        return key, after_colon.strip(), None

    colon_idx = content.find(":")
    if colon_idx == -1:
        return "", "", f"{source}:{line_no}: Expected 'key: value' mapping entry"
    key = content[:colon_idx].strip()
    after_colon = content[colon_idx + 1 :]
    if after_colon and not after_colon[0].isspace():
        return "", "", f"{source}:{line_no}: Expected whitespace after ':' in '{key}:'"
    if not key:
        return "", "", f"{source}:{line_no}: Empty mapping key"
    if key == "<<":
        return "", "", f"{source}:{line_no}: YAML merge keys ('<<') are not supported"
    if key.startswith(("&", "*")):
        return "", "", f"{source}:{line_no}: YAML anchors and aliases ('&'/'*') are not supported"
    return key, after_colon.strip(), None


def parse_policy_yaml(
    text: str, source: str = "<memory>"
) -> tuple[dict[str, Any], dict[str, int], list[str]]:
    """Parse strict 2-space YAML subset with exact `file:line` error diagnostics."""
    errors: list[str] = []
    line_map: dict[str, int] = {}
    root: dict[str, Any] = {}
    stack: list[_MapFrame | _ListFrame] = [_MapFrame(indent=0, mapping=root, path_prefix="")]

    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        if "\t" in raw_line:
            errors.append(f"{source}:{line_no}: Tab characters are not allowed; use 2-space indentation")
            continue

        stripped_comment, quote_err = _strip_comment_and_validate_quotes(raw_line, source, line_no)
        if quote_err:
            errors.append(quote_err)
            continue

        if not stripped_comment.strip():
            continue

        indent = len(stripped_comment) - len(stripped_comment.lstrip(" "))
        content = stripped_comment[indent:]

        if content in ("---", "..."):
            errors.append(f"{source}:{line_no}: YAML document markers ('{content}') are not supported")
            continue

        if indent % 2 != 0:
            errors.append(
                f"{source}:{line_no}: Invalid indentation ({indent} spaces; expected multiple of 2)"
            )
            continue

        is_list_item = content == "-" or content.startswith("- ")

        # Resolve stack position relative to current line's indentation
        while len(stack) > 1:
            top = stack[-1]
            if isinstance(top, _MapFrame) and top.pending_key is not None and indent > top.indent:
                break
            if isinstance(top, _ListFrame) and top.flush and indent == top.indent and not is_list_item:
                stack.pop()
                continue
            if indent < top.indent:
                if isinstance(top, _MapFrame) and top.pending_key is not None:
                    top.mapping[top.pending_key] = None
                    top.pending_key = None
                stack.pop()
                continue
            break

        top = stack[-1]

        # Handle pending nested block under a `key:` line
        if isinstance(top, _MapFrame) and top.pending_key is not None:
            if indent == top.indent + 2 or (indent == top.indent and is_list_item):
                child_path = top.pending_path
                if is_list_item:
                    list_frame = _ListFrame(
                        indent=indent,
                        items=[],
                        path_prefix=child_path,
                        flush=(indent == top.indent),
                    )
                    top.mapping[top.pending_key] = list_frame.items
                    top.pending_key = None
                    stack.append(list_frame)
                    top = list_frame
                else:
                    child_map: dict[str, Any] = {}
                    map_frame = _MapFrame(
                        indent=indent,
                        mapping=child_map,
                        path_prefix=child_path,
                    )
                    top.mapping[top.pending_key] = child_map
                    top.pending_key = None
                    stack.append(map_frame)
                    top = map_frame
            elif indent > top.indent + 2:
                errors.append(
                    f"{source}:{line_no}: Unexpected indentation jump (expected {top.indent + 2} spaces, got {indent})"
                )
                continue
            else:
                # Sibling or lower line right after an empty `key:` -> treat pending_key as null
                top.mapping[top.pending_key] = None
                top.pending_key = None

        # Verify current frame matches line indentation
        if indent > top.indent:
            if isinstance(top, _ListFrame):
                errors.append(
                    f"{source}:{line_no}: Nested blocks inside list items are not supported"
                )
            elif top.last_scalar_key is not None:
                errors.append(
                    f"{source}:{line_no}: Unexpected indentation under scalar key '{top.last_scalar_key}'"
                )
            else:
                errors.append(
                    f"{source}:{line_no}: Unexpected indentation (expected {top.indent} spaces, got {indent})"
                )
            continue

        if indent != top.indent:
            errors.append(
                f"{source}:{line_no}: Misaligned indentation (expected {top.indent} spaces, got {indent})"
            )
            continue

        if isinstance(top, _ListFrame):
            if not is_list_item:
                errors.append(f"{source}:{line_no}: Expected list item '- <value>'")
                continue
            item_raw = content[1:].strip()
            if not item_raw:
                errors.append(f"{source}:{line_no}: Empty list item")
                continue
            val, err = _parse_scalar(item_raw, source, line_no)
            if err:
                errors.append(err)
                continue
            item_idx = len(top.items)
            top.items.append(val)
            line_map[f"{top.path_prefix}[{item_idx}]"] = line_no
            continue

        # Inside a mapping frame
        if is_list_item:
            errors.append(
                f"{source}:{line_no}: Unexpected list item without a parent list key"
            )
            continue

        key, raw_val, map_err = _split_mapping_entry(content, source, line_no)
        if map_err:
            errors.append(map_err)
            continue

        if key in top.mapping:
            errors.append(f"{source}:{line_no}: Duplicate key '{key}'")
            continue

        dotted = _join_path(top.path_prefix, key)
        line_map[dotted] = line_no

        if raw_val == "":
            top.pending_key = key
            top.pending_line = line_no
            top.pending_path = dotted
            top.last_scalar_key = None
        elif raw_val.startswith("["):
            items, list_err = _parse_inline_list(raw_val, source, line_no)
            if list_err:
                errors.append(list_err)
                continue
            top.mapping[key] = items
            for idx in range(len(items)):
                line_map[f"{dotted}[{idx}]"] = line_no
            top.last_scalar_key = key
        else:
            val, val_err = _parse_scalar(raw_val, source, line_no)
            if val_err:
                errors.append(val_err)
                continue
            top.mapping[key] = val
            top.last_scalar_key = key

    # Finalize any trailing empty `key:` at EOF
    for frame in stack:
        if isinstance(frame, _MapFrame) and frame.pending_key is not None:
            frame.mapping[frame.pending_key] = None
            frame.pending_key = None

    return root, line_map, errors


def _lookup_line(line_map: dict[str, int] | None, path: str) -> int:
    if not line_map:
        return 1
    if path in line_map:
        return line_map[path]
    # Walk upward through dotted prefixes / array indices
    probe = path
    while probe:
        if probe in line_map:
            return line_map[probe]
        if "[" in probe:
            probe = probe.rsplit("[", 1)[0]
        elif "." in probe:
            probe = probe.rsplit(".", 1)[0]
        else:
            break
    return 1


def _is_strict_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_policy_layer(
    data: dict[str, Any],
    source: str = "<memory>",
    line_map: dict[str, int] | None = None,
) -> list[str]:
    """Validate a single policy layer (full or partial override) with file:line diagnostics."""
    errors: list[str] = []

    def diag(path: str, msg: str) -> str:
        return f"{source}:{_lookup_line(line_map, path)}: {msg}"

    if not isinstance(data, dict):
        return [f"{source}:1: Top-level YAML value must be a mapping"]

    if not data:
        return [f"{source}:1: Policy file is empty; expected at least one policy key"]

    for key in data:
        if key not in ALLOWED_TOP_KEYS:
            errors.append(diag(key, f"Unknown top-level key '{key}'"))

    if "version" in data:
        ver = data["version"]
        if not _is_strict_int(ver) or ver != SCHEMA_VERSION:
            errors.append(diag("version", f"Invalid 'version' {ver!r}; expected integer {SCHEMA_VERSION}"))

    if "exclude_patterns" in data:
        patterns = data["exclude_patterns"]
        if not isinstance(patterns, list):
            errors.append(diag("exclude_patterns", "Field 'exclude_patterns' must be a list of regex strings"))
        else:
            for idx, pattern in enumerate(patterns):
                item_path = f"exclude_patterns[{idx}]"
                if not isinstance(pattern, str) or not pattern.strip():
                    errors.append(diag(item_path, f"Entry '{item_path}' must be a non-empty regex string"))
                    continue
                try:
                    re.compile(pattern)
                except re.error as exc:
                    errors.append(diag(item_path, f"Invalid regex in '{item_path}' ({pattern!r}): {exc}"))

    if "retry_escalation" in data:
        retry = data["retry_escalation"]
        if not isinstance(retry, dict) or not retry:
            errors.append(diag("retry_escalation", "Field 'retry_escalation' must be a non-empty mapping"))
        else:
            for key, val in retry.items():
                field_path = f"retry_escalation.{key}"
                if key not in ALLOWED_RETRY_KEYS:
                    errors.append(diag(field_path, f"Unknown key '{key}' in 'retry_escalation'"))
                elif not _is_strict_int(val) or val < 1:
                    errors.append(
                        diag(field_path, f"Field '{field_path}' must be an integer >= 1, got {val!r}")
                    )

    if "bands" in data:
        bands = data["bands"]
        if not isinstance(bands, dict) or not bands:
            errors.append(diag("bands", "Field 'bands' must be a non-empty mapping"))
        else:
            for band_name, band_cfg in bands.items():
                band_path = f"bands.{band_name}"
                if band_name not in BAND_ORDER:
                    errors.append(
                        diag(
                            band_path,
                            f"Unknown band '{band_name}'; expected one of {', '.join(BAND_ORDER)}",
                        )
                    )
                    continue
                if not isinstance(band_cfg, dict) or not band_cfg:
                    errors.append(diag(band_path, f"Band '{band_name}' must be a non-empty mapping"))
                    continue

                for field_name, val in band_cfg.items():
                    field_path = f"{band_path}.{field_name}"
                    if field_name not in ALLOWED_BAND_KEYS:
                        errors.append(diag(field_path, f"Unknown key '{field_name}' in band '{band_name}'"))
                        continue

                    if field_name == "prefer":
                        if not isinstance(val, list) or len(val) == 0:
                            errors.append(
                                diag(
                                    field_path,
                                    f"Field '{field_path}' must be a non-empty list of model strings",
                                )
                            )
                        else:
                            for idx, model_name in enumerate(val):
                                item_path = f"{field_path}[{idx}]"
                                if not isinstance(model_name, str) or not model_name.strip():
                                    errors.append(
                                        diag(
                                            item_path,
                                            f"Model entry in '{item_path}' must be a non-empty string",
                                        )
                                    )
                                elif band_name == "verifier" and VERIFIER_FORBIDDEN_MODEL_RE.search(model_name):
                                    errors.append(
                                        diag(
                                            item_path,
                                            f"Verifier floor violation: 'bands.verifier.prefer' cannot include lower-tier model '{model_name}'",
                                        )
                                    )
                    elif field_name == "fallback":
                        if not isinstance(val, str) or val not in VALID_FALLBACKS:
                            errors.append(
                                diag(
                                    field_path,
                                    f"Invalid fallback '{val}' in band '{band_name}'; expected one of {', '.join(VALID_FALLBACKS)}",
                                )
                            )
                        elif band_name == "verifier" and val not in VERIFIER_ALLOWED_FALLBACKS:
                            errors.append(
                                diag(
                                    field_path,
                                    f"Verifier floor violation: 'bands.verifier.fallback' must be one of {', '.join(VERIFIER_ALLOWED_FALLBACKS)}, got '{val}'",
                                )
                            )
                    elif field_name == "requires_confirmation":
                        if not isinstance(val, bool):
                            errors.append(
                                diag(
                                    field_path,
                                    f"Field '{field_path}' must be a boolean (true/false), got {val!r}",
                                )
                            )

    return errors


def validate_merged_policy(
    policy: dict[str, Any],
    source: str = "<merged>",
    line_map: dict[str, int] | None = None,
) -> list[str]:
    """Validate that a merged policy is complete, schema-valid, and upholds the verifier floor."""
    errors = validate_policy_layer(policy, source=source, line_map=line_map)
    if not isinstance(policy, dict):
        return errors

    def diag(path: str, msg: str) -> str:
        return f"{source}:{_lookup_line(line_map, path)}: {msg}"

    if "version" not in policy:
        errors.append(diag("version", "Missing required top-level field 'version'"))
    if "exclude_patterns" not in policy:
        errors.append(diag("exclude_patterns", "Missing required top-level field 'exclude_patterns'"))

    retry = policy.get("retry_escalation")
    if not isinstance(retry, dict):
        if "retry_escalation" not in policy:
            errors.append(diag("retry_escalation", "Missing required top-level field 'retry_escalation'"))
    else:
        for req_key in sorted(ALLOWED_RETRY_KEYS):
            if req_key not in retry:
                errors.append(diag(f"retry_escalation.{req_key}", f"Missing required field 'retry_escalation.{req_key}'"))

    bands = policy.get("bands")
    if not isinstance(bands, dict):
        if "bands" not in policy:
            errors.append(diag("bands", "Missing required top-level field 'bands'"))
    else:
        for band_name in BAND_ORDER:
            band_path = f"bands.{band_name}"
            if band_name not in bands:
                errors.append(diag(band_path, f"Missing required band '{band_name}'"))
                continue
            band_cfg = bands[band_name]
            if isinstance(band_cfg, dict):
                for req_field in ("prefer", "fallback", "requires_confirmation"):
                    if req_field not in band_cfg:
                        errors.append(
                            diag(f"{band_path}.{req_field}", f"Missing required field '{band_path}.{req_field}'")
                        )

    return errors


def resolve_global_policy_path() -> Path:
    """Resolve user-global policy path honoring OPENSPEC_FLOW_POLICY_PATH and XDG_CONFIG_HOME."""
    explicit = os.environ.get("OPENSPEC_FLOW_POLICY_PATH", "").strip()
    if explicit:
        return Path(explicit).expanduser().resolve()
    xdg_home = os.environ.get("XDG_CONFIG_HOME", "").strip()
    if xdg_home:
        return Path(xdg_home).expanduser().resolve() / "openspec-flow" / "model-policy.yaml"
    return Path.home() / ".config" / "openspec-flow" / "model-policy.yaml"


def discover_openspec_dir(explicit: str | None = None, cwd: Path | None = None) -> Path | None:
    """Locate openspec/ directory explicitly or by walking upward; return None if absent."""
    if explicit is not None:
        candidate = Path(explicit).expanduser().resolve()
        if not candidate.exists():
            raise PolicyError(f"OpenSpec directory does not exist: {candidate}")
        if not candidate.is_dir():
            raise PolicyError(f"OpenSpec path is not a directory: {candidate}")
        nested = candidate / "openspec"
        if nested.is_dir():
            return nested
        return candidate

    start = (cwd or Path.cwd()).resolve()
    for directory in (start, *start.parents):
        nested = directory / "openspec"
        if nested.is_dir():
            return nested
    return None


def resolve_project_policy_path(openspec_dir: Path | None) -> Path | None:
    """Return <openspec_dir>/model-policy.yaml when openspec_dir is known."""
    if openspec_dir is None:
        return None
    return openspec_dir / "model-policy.yaml"


def merge_policies(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Merge an override layer onto base per field inside bands and retry_escalation."""
    merged = copy.deepcopy(base)

    if "version" in override:
        merged["version"] = override["version"]

    if "exclude_patterns" in override:
        merged["exclude_patterns"] = list(override["exclude_patterns"])

    if "retry_escalation" in override and isinstance(override["retry_escalation"], dict):
        target_retry = merged.setdefault("retry_escalation", {})
        for key, val in override["retry_escalation"].items():
            target_retry[key] = val

    if "bands" in override and isinstance(override["bands"], dict):
        target_bands = merged.setdefault("bands", {})
        for band_name, band_cfg in override["bands"].items():
            if not isinstance(band_cfg, dict):
                continue
            target_band = target_bands.setdefault(band_name, {})
            for field_name, val in band_cfg.items():
                target_band[field_name] = list(val) if isinstance(val, list) else val

    return merged


def _load_and_validate_file(path: Path) -> tuple[dict[str, Any] | None, list[str]]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return None, [f"{path}:1: Failed to read policy file: {exc}"]

    data, line_map, parse_errors = parse_policy_yaml(text, source=str(path))
    if parse_errors:
        return None, parse_errors

    schema_errors = validate_policy_layer(data, source=str(path), line_map=line_map)
    if schema_errors:
        return None, schema_errors

    return data, []


def load_effective_policy(openspec_dir: Path | None = None) -> EffectivePolicy:
    """Discover, validate, and merge built-in defaults < global < project policies."""
    global_path = resolve_global_policy_path()
    project_path = resolve_project_policy_path(openspec_dir)

    candidates: list[Path] = [global_path]
    if project_path is not None:
        candidates.append(project_path)

    active_sources: list[Path] = [p for p in candidates if p.is_file()]
    merged = copy.deepcopy(DEFAULT_POLICY)
    errors: list[str] = []

    for path in active_sources:
        layer_data, layer_errors = _load_and_validate_file(path)
        if layer_errors:
            errors.extend(layer_errors)
        elif layer_data is not None:
            merged = merge_policies(merged, layer_data)

    if not errors:
        errors.extend(validate_merged_policy(merged, source="<merged>"))

    return EffectivePolicy(
        policy=merged,
        configured=len(active_sources) > 0,
        active_sources=active_sources,
        global_path=global_path,
        project_path=project_path,
        errors=errors,
        checked_paths=list(active_sources),
    )


def atomic_write_text(path: Path, content: str) -> None:
    """Atomically write UTF-8 text to `path`, creating parent directories as needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            prefix=f".{path.name}.tmp-",
            delete=False,
        ) as handle:
            tmp_path = Path(handle.name)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise


def parse_available_models(raw: str | None) -> list[str]:
    """Parse comma-separated live model names, trimming whitespace and preserving order."""
    if not raw:
        return []
    seen: set[str] = set()
    models: list[str] = []
    for part in raw.split(","):
        cleaned = part.strip()
        if not cleaned or cleaned in seen:
            continue
        seen.add(cleaned)
        models.append(cleaned)
    return models


def _is_orchestrator_exclude_pattern(pattern: str) -> bool:
    """Return True if a compiled/validated regex targets Orchestrator entries."""
    if re.search(pattern, "Orchestrator", re.IGNORECASE) is not None:
        return True
    return "orchestrator" in pattern.lower() and (
        re.search(pattern, "Orchestrator ()", re.IGNORECASE) is not None
    )


def is_model_excluded(
    model_name: str,
    exclude_patterns: list[str],
    allow_orchestrator: bool = False,
) -> bool:
    """Return True if model_name matches any active exclude_patterns regex."""
    for pattern in exclude_patterns:
        try:
            compiled = re.compile(pattern)
        except re.error as exc:
            raise PolicyError(f"Invalid exclude pattern {pattern!r}: {exc}") from exc
        if allow_orchestrator and _is_orchestrator_exclude_pattern(pattern):
            continue
        if compiled.search(model_name):
            return True
    return False


def resolve_band(
    effective: EffectivePolicy,
    band: str,
    available: list[str] | None = None,
    allow_orchestrator: bool = False,
) -> dict[str, Any]:
    """Resolve the model for a band using live available models with fallback tier."""
    if band not in BAND_ORDER:
        raise PolicyError(
            f"Unknown band '{band}'; expected one of {', '.join(BAND_ORDER)}"
        )
    if effective.errors:
        raise PolicyError(
            "Invalid active policy:\n- " + "\n- ".join(effective.errors)
        )

    band_cfg = effective.policy["bands"][band]
    exclude_patterns = list(effective.policy.get("exclude_patterns", []))
    prefer = list(band_cfg["prefer"])
    fallback = str(band_cfg["fallback"])
    requires_confirmation = bool(band_cfg["requires_confirmation"])

    allowed_candidates: set[str] = set()
    if available:
        for candidate in available:
            cleaned = candidate.strip()
            if cleaned and not is_model_excluded(
                cleaned,
                exclude_patterns,
                allow_orchestrator=allow_orchestrator,
            ):
                allowed_candidates.add(cleaned)

    selected_model = fallback
    source = "fallback"
    for preferred in prefer:
        if preferred in allowed_candidates:
            selected_model = preferred
            source = "exact"
            break

    return {
        "band": band,
        "selected_model": selected_model,
        "source": source,
        "requires_confirmation": requires_confirmation,
        "next_band": BAND_NEXT[band],
        "fallback": fallback,
        "prefer": prefer,
        "configured": effective.configured,
        "sources": [str(p) for p in effective.active_sources],
    }


def emit_output(payload: Any, text: str, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(text)


def cmd_init(args: argparse.Namespace, openspec_dir: Path | None, as_json: bool) -> int:
    if args.project:
        scope = "project"
        if openspec_dir is None:
            raise PolicyError(
                "Could not discover an 'openspec/' directory for --project. "
                "Pass --openspec-dir or run inside an OpenSpec repo."
            )
        target = resolve_project_policy_path(openspec_dir)
        assert target is not None
    else:
        scope = "global"
        target = resolve_global_policy_path()

    if target.exists() and not args.force:
        raise PolicyError(
            f"Policy file already exists at {target}. Pass --force to overwrite."
        )

    content = render_default_yaml()
    parsed, line_map, parse_errors = parse_policy_yaml(content, source=str(target))
    if parse_errors:
        raise PolicyError("Internal default template parse error:\n- " + "\n- ".join(parse_errors))
    schema_errors = validate_merged_policy(parsed, source=str(target), line_map=line_map)
    if schema_errors:
        raise PolicyError("Internal default template validation error:\n- " + "\n- ".join(schema_errors))

    atomic_write_text(target, content)

    payload = {
        "path": str(target),
        "scope": scope,
        "created": True,
        "valid": True,
    }
    text = f"Initialized {scope} model policy at {target}"
    emit_output(payload, text, as_json)
    return 0


def cmd_validate(args: argparse.Namespace, openspec_dir: Path | None, as_json: bool) -> int:
    errors: list[str] = []
    checked_paths: list[str] = []
    configured = False

    if args.path is not None:
        target = Path(args.path).expanduser()
        checked_paths.append(str(target))
        if not target.exists() or not target.is_file():
            errors.append(f"{target}:1: Policy file not found")
        else:
            configured = True
            _, file_errors = _load_and_validate_file(target)
            errors.extend(file_errors)
    else:
        effective = load_effective_policy(openspec_dir)
        checked_paths = [str(p) for p in effective.checked_paths]
        configured = effective.configured
        errors.extend(effective.errors)

    ok = len(errors) == 0
    payload = {
        "ok": ok,
        "errors": errors,
        "checked_paths": checked_paths,
        "configured": configured,
    }

    if ok:
        if checked_paths:
            text = f"Validation passed ({len(checked_paths)} policy file(s) checked)."
        else:
            text = "Validation passed (built-in default policy; no config files on disk)."
    else:
        lines = [f"Validation failed with {len(errors)} error(s):"]
        for err in errors:
            lines.append(f"- {err}")
        text = "\n".join(lines)

    emit_output(payload, text, as_json)
    return 0 if ok else 1


def cmd_resolve(args: argparse.Namespace, openspec_dir: Path | None, as_json: bool) -> int:
    effective = load_effective_policy(openspec_dir)
    available = parse_available_models(args.available)
    result = resolve_band(
        effective,
        args.band,
        available=available,
        allow_orchestrator=bool(args.allow_orchestrator),
    )
    confirm_str = "true" if result["requires_confirmation"] else "false"
    next_str = result["next_band"] if result["next_band"] is not None else "none"
    text = (
        f"{result['band']}: {result['selected_model']} "
        f"(source={result['source']}, confirm={confirm_str}, next={next_str})"
    )
    emit_output(result, text, as_json)
    return 0


def cmd_show(args: argparse.Namespace, openspec_dir: Path | None, as_json: bool) -> int:
    effective = load_effective_policy(openspec_dir)
    if effective.errors:
        raise PolicyError(
            "Invalid active policy:\n- " + "\n- ".join(effective.errors)
        )

    available = parse_available_models(args.available)
    allow_orchestrator = bool(args.allow_orchestrator)

    bands_payload: dict[str, dict[str, Any]] = {}
    for band_name in BAND_ORDER:
        resolved = resolve_band(
            effective,
            band_name,
            available=available,
            allow_orchestrator=allow_orchestrator,
        )
        bands_payload[band_name] = {
            "selected_model": resolved["selected_model"],
            "source": resolved["source"],
            "prefer": resolved["prefer"],
            "fallback": resolved["fallback"],
            "requires_confirmation": resolved["requires_confirmation"],
            "next_band": resolved["next_band"],
        }

    sources = [str(p) for p in effective.active_sources]
    project_path_str = str(effective.project_path) if effective.project_path is not None else None
    exclude_patterns = list(effective.policy["exclude_patterns"])
    retry_escalation = dict(effective.policy["retry_escalation"])

    payload = {
        "configured": effective.configured,
        "sources": sources,
        "global_path": str(effective.global_path),
        "project_path": project_path_str,
        "exclude_patterns": exclude_patterns,
        "retry_escalation": retry_escalation,
        "bands": bands_payload,
    }

    status_label = "configured" if effective.configured else "unconfigured (built-in defaults preview)"
    sources_label = ", ".join(sources) if sources else "none"
    excludes_label = ", ".join(exclude_patterns) if exclude_patterns else "none"
    lines = [
        f"Status: {status_label}",
        f"Active sources: {sources_label}",
        f"Global path: {effective.global_path}",
        f"Project path: {project_path_str if project_path_str is not None else 'none'}",
        (
            "Retry escalation: "
            f"logic_gap={retry_escalation['logic_gap_step_up_after']}, "
            f"mechanical_miss={retry_escalation['mechanical_miss_step_up_after']}"
        ),
        f"Exclude patterns: {excludes_label}",
        "",
        "| Band | Selected | Source | Confirm | Next | Fallback |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for band_name in BAND_ORDER:
        entry = bands_payload[band_name]
        confirm_str = "true" if entry["requires_confirmation"] else "false"
        next_str = entry["next_band"] if entry["next_band"] is not None else "none"
        lines.append(
            f"| {band_name} | {entry['selected_model']} | {entry['source']} | "
            f"{confirm_str} | {next_str} | {entry['fallback']} |"
        )

    emit_output(payload, "\n".join(lines), as_json)
    return 0


def add_common_flags(parser: argparse.ArgumentParser, suppress_defaults: bool = False) -> None:
    default_dir: Any = argparse.SUPPRESS if suppress_defaults else None
    default_json: Any = argparse.SUPPRESS if suppress_defaults else False
    parser.add_argument(
        "--openspec-dir",
        default=default_dir,
        help="Explicit path to openspec/ directory (or repo root containing openspec/).",
    )
    parser.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        default=default_json,
        help="Emit machine-readable JSON output.",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="model_policy.py",
        description="Portable, zero-dependency OpenSpec model routing policy CLI.",
    )
    add_common_flags(parser, suppress_defaults=False)

    subparsers = parser.add_subparsers(dest="command", required=True)

    # init
    p_init = subparsers.add_parser("init", help="Write a commented default model-policy.yaml.")
    add_common_flags(p_init, suppress_defaults=True)
    scope_group = p_init.add_mutually_exclusive_group()
    scope_group.add_argument(
        "--global",
        dest="global_scope",
        action="store_true",
        help="Initialize the user-global policy file (default).",
    )
    scope_group.add_argument(
        "--project",
        action="store_true",
        help="Initialize the project-level openspec/model-policy.yaml file.",
    )
    p_init.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing policy file.",
    )

    # validate
    p_validate = subparsers.add_parser("validate", help="Validate policy file(s) and verifier floor.")
    add_common_flags(p_validate, suppress_defaults=True)
    target_group = p_validate.add_mutually_exclusive_group()
    target_group.add_argument(
        "--path",
        default=None,
        help="Validate a specific policy YAML file.",
    )
    target_group.add_argument(
        "--all",
        action="store_true",
        help="Validate all active layers and the merged policy (default).",
    )
    p_validate.add_argument(
        "--strict",
        action="store_true",
        help="Enforce strict schema and verifier-floor validation.",
    )

    # resolve
    p_resolve = subparsers.add_parser(
        "resolve",
        help="Resolve a band against live available models with fallback.",
    )
    add_common_flags(p_resolve, suppress_defaults=True)
    p_resolve.add_argument(
        "--band",
        required=True,
        help=f"Capability band to resolve ({', '.join(BAND_ORDER)}).",
    )
    p_resolve.add_argument(
        "--available",
        default=None,
        help="Comma-separated list of live available models.",
    )
    p_resolve.add_argument(
        "--allow-orchestrator",
        action="store_true",
        help="Allow Orchestrator (*) models otherwise excluded by exclude_patterns.",
    )

    # show
    p_show = subparsers.add_parser(
        "show",
        help="Show effective policy state, active sources, and resolved band table.",
    )
    add_common_flags(p_show, suppress_defaults=True)
    p_show.add_argument(
        "--available",
        default=None,
        help="Comma-separated list of live available models.",
    )
    p_show.add_argument(
        "--allow-orchestrator",
        action="store_true",
        help="Allow Orchestrator (*) models otherwise excluded by exclude_patterns.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    as_json = bool(getattr(args, "as_json", False))
    try:
        openspec_dir = discover_openspec_dir(getattr(args, "openspec_dir", None))
        if args.command == "init":
            return cmd_init(args, openspec_dir, as_json)
        if args.command == "validate":
            return cmd_validate(args, openspec_dir, as_json)
        if args.command == "resolve":
            return cmd_resolve(args, openspec_dir, as_json)
        if args.command == "show":
            return cmd_show(args, openspec_dir, as_json)
        raise PolicyError(f"Unknown command: {args.command}")
    except PolicyError as exc:
        if as_json:
            print(json.dumps({"error": str(exc)}, indent=2), file=sys.stderr)
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
