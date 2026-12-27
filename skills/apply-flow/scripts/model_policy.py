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

PRESET_ORDER = ("economy", "balanced", "quality")

PRESET_DESCRIPTIONS: dict[str, str] = {
    "economy": (
        "Lower-cost implementation bands with auto-dispatch; "
        "flagship verifier floor and ceiling confirmation preserved."
    ),
    "balanced": "Default balanced Approach 1 routing across all six capability bands.",
    "quality": (
        "Higher-capability implementation bands with 1-fail mechanical retry step-up; "
        "flagship verifier floor preserved."
    ),
}

PRESETS: dict[str, dict[str, Any]] = {
    "economy": {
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
                "prefer": ["Gemini Helium (Medium)", "Gemini Hydrogen (Medium)"],
                "fallback": "flash_lite",
                "requires_confirmation": False,
            },
            "complex": {
                "prefer": [
                    "Gemini Helium (High)",
                    "Gemini Hydrogen (High)",
                    "Gemini Neon (Medium)",
                ],
                "fallback": "flash",
                "requires_confirmation": False,
            },
            "complex_high": {
                "prefer": ["Gemini Neon (Medium)", "Gemini Neon (High)"],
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
    },
    "balanced": copy.deepcopy(DEFAULT_POLICY),
    "quality": {
        "version": SCHEMA_VERSION,
        "exclude_patterns": [r"^Orchestrator\b"],
        "retry_escalation": {
            "logic_gap_step_up_after": 1,
            "mechanical_miss_step_up_after": 1,
        },
        "bands": {
            "mechanical": {
                "prefer": ["Gemini Helium (High)", "Gemini Hydrogen (High)"],
                "fallback": "flash",
                "requires_confirmation": False,
            },
            "routine": {
                "prefer": [
                    "Gemini Neon (Medium)",
                    "Gemini Helium (High)",
                    "Gemini Hydrogen (High)",
                ],
                "fallback": "pro",
                "requires_confirmation": False,
            },
            "complex": {
                "prefer": ["Gemini Neon (High)", "Gemini Neon (Medium)"],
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
    provenance: dict[str, str] = field(default_factory=dict)
    global_layer: dict[str, Any] | None = None
    project_layer: dict[str, Any] | None = None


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


def get_preset(name: str) -> dict[str, Any]:
    """Return a deep copy of a built-in named preset or raise PolicyError."""
    if name not in PRESETS:
        raise PolicyError(
            f"Unknown preset '{name}'; valid presets are: {', '.join(PRESET_ORDER)}"
        )
    return copy.deepcopy(PRESETS[name])


def _escape_double_quoted(value: str) -> str:
    """Escape a string for strict 2-space double-quoted YAML serialization."""
    return (
        value.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\b", "\\b")
        .replace("\f", "\\f")
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )


def render_policy_yaml(
    data: dict[str, Any],
    *,
    sparse: bool = False,
    preset_name: str | None = None,
) -> str:
    """Render a full or sparse policy mapping as canonical 2-space YAML."""
    lines: list[str] = []
    if sparse:
        lines.extend(
            [
                "# openspec-flow sparse project model routing overrides (schema v1)",
                "# Precedence: built-in defaults < global (~/.config/openspec-flow/model-policy.yaml) < project (openspec/model-policy.yaml)",
                "# Only explicitly overridden keys are stored here; omitted fields inherit from lower layers.",
                "",
            ]
        )
    else:
        lines.append("# openspec-flow model routing policy (schema v1)")
        if preset_name:
            lines.append(f"# Preset: {preset_name}")
        lines.extend(
            [
                "# Precedence: built-in defaults < global (~/.config/openspec-flow/model-policy.yaml) < project (openspec/model-policy.yaml)",
                "# Overrides merge per field inside each band; omitted fields inherit from lower layers.",
                "",
            ]
        )

    if "version" in data:
        lines.append(f"version: {data['version']}")
    elif not sparse:
        lines.append(f"version: {SCHEMA_VERSION}")

    if "exclude_patterns" in data:
        patterns = data["exclude_patterns"]
        if lines and lines[-1] != "":
            lines.append("")
        if not sparse:
            lines.extend(
                [
                    "# Regex patterns matching model names to exclude from automatic dispatch",
                    "# (unless --allow-orchestrator is passed explicitly).",
                ]
            )
        if not patterns:
            lines.append("exclude_patterns: []")
        else:
            lines.append("exclude_patterns:")
            for pattern in patterns:
                lines.append(f'  - "{_escape_double_quoted(str(pattern))}"')

    if "retry_escalation" in data and isinstance(data["retry_escalation"], dict) and data["retry_escalation"]:
        retry = data["retry_escalation"]
        if lines and lines[-1] != "":
            lines.append("")
        if not sparse:
            lines.append(
                "# Automatic retry escalation thresholds (failed attempts before stepping up one band)."
            )
        lines.append("retry_escalation:")
        for key in sorted(retry.keys()):
            lines.append(f"  {key}: {retry[key]}")

    if "bands" in data and isinstance(data["bands"], dict) and data["bands"]:
        bands = data["bands"]
        present_bands = [b for b in BAND_ORDER if b in bands]
        extra_bands = [b for b in bands.keys() if b not in BAND_ORDER]
        ordered_bands = present_bands + extra_bands
        if ordered_bands:
            if lines and lines[-1] != "":
                lines.append("")
            if not sparse:
                lines.extend(
                    [
                        "# Capability bands in ascending order.",
                        "# Allowed fallback tiers: flash_lite, flash, pro, inherit.",
                        "# Note: verifier band cannot use flash/flash_lite fallback or Helium/Hydrogen/Flash models.",
                    ]
                )
            lines.append("bands:")
            for idx, band_name in enumerate(ordered_bands):
                cfg = bands[band_name]
                lines.append(f"  {band_name}:")
                if "prefer" in cfg:
                    prefer_list = cfg["prefer"]
                    if not prefer_list:
                        lines.append("    prefer: []")
                    else:
                        lines.append("    prefer:")
                        for model_name in prefer_list:
                            lines.append(f'      - "{_escape_double_quoted(str(model_name))}"')
                if "fallback" in cfg:
                    lines.append(f"    fallback: {cfg['fallback']}")
                if "requires_confirmation" in cfg:
                    confirm_str = "true" if cfg["requires_confirmation"] else "false"
                    lines.append(f"    requires_confirmation: {confirm_str}")
                if idx != len(ordered_bands) - 1:
                    lines.append("")

    return "\n".join(lines) + "\n"


def render_default_yaml() -> str:
    """Render the commented balanced Approach 1 default policy YAML."""
    return render_policy_yaml(DEFAULT_POLICY, sparse=False)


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


def _iter_tracked_keys() -> tuple[str, ...]:
    """Return canonical ordered dotted policy keys tracked for provenance and diff."""
    keys: list[str] = [
        "exclude_patterns",
        "retry_escalation.logic_gap_step_up_after",
        "retry_escalation.mechanical_miss_step_up_after",
    ]
    for band_name in BAND_ORDER:
        keys.append(f"bands.{band_name}.prefer")
        keys.append(f"bands.{band_name}.fallback")
        keys.append(f"bands.{band_name}.requires_confirmation")
    return tuple(keys)


def load_effective_policy(openspec_dir: Path | None = None) -> EffectivePolicy:
    """Discover, validate, and merge built-in defaults < global < project policies."""
    global_path = resolve_global_policy_path()
    project_path = resolve_project_policy_path(openspec_dir)

    candidates: list[Path] = [global_path]
    if project_path is not None:
        candidates.append(project_path)

    tracked_keys = _iter_tracked_keys()
    active_sources: list[Path] = [p for p in candidates if p.is_file()]
    merged = copy.deepcopy(DEFAULT_POLICY)
    errors: list[str] = []
    provenance: dict[str, str] = {key: "default" for key in tracked_keys}
    global_layer: dict[str, Any] | None = None
    project_layer: dict[str, Any] | None = None

    for path in active_sources:
        layer_data, layer_errors = _load_and_validate_file(path)
        if layer_errors:
            errors.extend(layer_errors)
        elif layer_data is not None:
            merged = merge_policies(merged, layer_data)
            if path == global_path:
                global_layer = copy.deepcopy(layer_data)
                for key in tracked_keys:
                    found, _ = _get_nested(layer_data, tuple(key.split(".")))
                    if found:
                        provenance[key] = "global"
            if project_path is not None and path == project_path:
                project_layer = copy.deepcopy(layer_data)
                for key in tracked_keys:
                    found, _ = _get_nested(layer_data, tuple(key.split(".")))
                    if found:
                        provenance[key] = "project"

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
        provenance=provenance,
        global_layer=global_layer,
        project_layer=project_layer,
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


def _resolve_scope_target(
    is_project: bool, openspec_dir: Path | None
) -> tuple[str, Path]:
    if is_project:
        if openspec_dir is None:
            raise PolicyError(
                "Could not discover an 'openspec/' directory for --project. "
                "Pass --openspec-dir or run inside an OpenSpec repo."
            )
        target = resolve_project_policy_path(openspec_dir)
        assert target is not None
        return "project", target
    return "global", resolve_global_policy_path()


def _parse_policy_key(
    key: str, *, allow_sections: bool = False
) -> tuple[str, tuple[str, ...]]:
    """Validate and classify a dotted policy key path."""
    if not key or key != key.strip():
        raise PolicyError(f"Invalid policy key {key!r}: key must be non-empty without surrounding whitespace.")

    parts = tuple(key.split("."))
    if any(not p for p in parts):
        raise PolicyError(f"Invalid policy key '{key}': empty path segment.")

    if parts == ("exclude_patterns",):
        return "list_regex", parts

    if parts == ("retry_escalation",):
        if allow_sections:
            return "section", parts
        raise PolicyError(
            "Key 'retry_escalation' is a section and cannot be set directly; "
            f"use one of: {', '.join(f'retry_escalation.{k}' for k in sorted(ALLOWED_RETRY_KEYS))}."
        )

    if len(parts) == 2 and parts[0] == "retry_escalation":
        if parts[1] in ALLOWED_RETRY_KEYS:
            return "pos_int", parts
        raise PolicyError(
            f"Unknown retry_escalation field '{parts[1]}'; "
            f"expected one of {', '.join(sorted(ALLOWED_RETRY_KEYS))}."
        )

    if parts == ("bands",):
        if allow_sections:
            return "section", parts
        raise PolicyError(
            "Key 'bands' is a section and cannot be set directly; "
            "use 'bands.<band>.(prefer|fallback|requires_confirmation)'."
        )

    if len(parts) >= 2 and parts[0] == "bands":
        band_name = parts[1]
        if band_name not in BAND_ORDER:
            raise PolicyError(
                f"Unknown band '{band_name}'; expected one of {', '.join(BAND_ORDER)}."
            )
        if len(parts) == 2:
            if allow_sections:
                return "section", parts
            raise PolicyError(
                f"Key 'bands.{band_name}' is a section and cannot be set directly; "
                f"use 'bands.{band_name}.(prefer|fallback|requires_confirmation)'."
            )
        if len(parts) == 3:
            field_name = parts[2]
            if field_name == "prefer":
                return "list_model", parts
            if field_name == "fallback":
                return "fallback", parts
            if field_name == "requires_confirmation":
                return "bool", parts
            raise PolicyError(
                f"Unknown field '{field_name}' in band '{band_name}'; "
                f"expected one of {', '.join(sorted(ALLOWED_BAND_KEYS))}."
            )

    allowed_hint = (
        "bands.<band>.(prefer|fallback|requires_confirmation), "
        "retry_escalation.<field>, exclude_patterns"
    )
    if allow_sections:
        allowed_hint += ", bands.<band>, bands, retry_escalation"
    raise PolicyError(f"Unknown policy key '{key}'; expected one of: {allowed_hint}.")


def _expand_list_values(key: str, values: list[str], *, allow_empty_literal: bool) -> list[str]:
    if allow_empty_literal and len(values) == 1 and values[0].strip() == "[]":
        return []
    if len(values) == 1 and "," in values[0]:
        items = [part.strip() for part in values[0].split(",")]
    else:
        items = [part.strip() for part in values]
    if not items or any(not item for item in items):
        raise PolicyError(f"Empty list item in value for '{key}'.")
    return items


def _get_nested(data: dict[str, Any], parts: tuple[str, ...]) -> tuple[bool, Any]:
    cur: Any = data
    for part in parts:
        if not isinstance(cur, dict) or part not in cur:
            return False, None
        cur = cur[part]
    return True, cur


def _set_nested(data: dict[str, Any], parts: tuple[str, ...], value: Any) -> None:
    cur = data
    for part in parts[:-1]:
        nxt = cur.get(part)
        if not isinstance(nxt, dict):
            nxt = {}
            cur[part] = nxt
        cur = nxt
    cur[parts[-1]] = value


def _delete_nested_and_prune(data: dict[str, Any], parts: tuple[str, ...]) -> bool:
    """Delete a nested key/section and prune empty parent maps. Return True if removed."""
    trail: list[tuple[dict[str, Any], str]] = []
    cur: Any = data
    for part in parts[:-1]:
        if not isinstance(cur, dict) or part not in cur:
            return False
        trail.append((cur, part))
        cur = cur[part]
    if not isinstance(cur, dict) or parts[-1] not in cur:
        return False
    del cur[parts[-1]]
    for parent, parent_key in reversed(trail):
        child = parent.get(parent_key)
        if isinstance(child, dict) and not child:
            del parent[parent_key]
    return True


def _seed_lower_list_value(
    scope: str,
    parts: tuple[str, ...],
    openspec_dir: Path | None,
) -> list[str]:
    """Return the effective list value from layers below `scope`."""
    base = copy.deepcopy(DEFAULT_POLICY)
    if scope == "project":
        global_path = resolve_global_policy_path()
        if global_path.is_file():
            global_layer, global_errors = _load_and_validate_file(global_path)
            if global_errors:
                raise PolicyError(
                    "Invalid global policy:\n- " + "\n- ".join(global_errors)
                )
            if global_layer is not None:
                base = merge_policies(base, global_layer)
    found, val = _get_nested(base, parts)
    if found and isinstance(val, list):
        return list(val)
    return []


def _parse_mutation_value(
    key: str,
    kind: str,
    parts: tuple[str, ...],
    values: list[str],
    *,
    append: bool,
    remove: bool,
    scope: str,
    candidate: dict[str, Any],
    openspec_dir: Path | None,
) -> Any:
    if kind in ("fallback", "bool", "pos_int"):
        if append or remove:
            raise PolicyError(
                f"--append/--remove can only be used with list keys "
                f"('bands.<band>.prefer', 'exclude_patterns'), not '{key}'."
            )
        if len(values) != 1:
            raise PolicyError(
                f"Scalar key '{key}' expects exactly 1 value, got {len(values)}."
            )
        raw = values[0].strip()
        if kind == "fallback":
            if raw not in VALID_FALLBACKS:
                raise PolicyError(
                    f"Invalid fallback '{raw}' for '{key}'; expected one of {', '.join(VALID_FALLBACKS)}."
                )
            return raw
        if kind == "bool":
            lowered = raw.lower()
            if lowered == "true":
                return True
            if lowered == "false":
                return False
            raise PolicyError(
                f"Invalid boolean '{raw}' for '{key}'; expected 'true' or 'false'."
            )
        if kind == "pos_int":
            if not re.fullmatch(r"[0-9]+", raw) or int(raw) < 1:
                raise PolicyError(
                    f"Invalid integer '{raw}' for '{key}'; expected an integer >= 1."
                )
            return int(raw)

    # List keys: list_model (bands.<band>.prefer) or list_regex (exclude_patterns)
    items = _expand_list_values(
        key,
        values,
        allow_empty_literal=(not append and not remove),
    )

    if not append and not remove:
        new_list = list(items)
    else:
        found, existing = _get_nested(candidate, parts)
        if found and isinstance(existing, list):
            current = list(existing)
        else:
            current = _seed_lower_list_value(scope, parts, openspec_dir)

        if append:
            new_list = list(current)
            for item in items:
                if item not in new_list:
                    new_list.append(item)
        else:
            remove_set = set(items)
            new_list = [item for item in current if item not in remove_set]
            if kind == "list_model" and not new_list:
                raise PolicyError(
                    f"Cannot remove all entries from '{key}'; 'prefer' must remain a non-empty list."
                )

    return new_list


def _validate_candidate_layer_and_merge(
    scope: str,
    target_path: Path,
    candidate_layer: dict[str, Any] | None,
    openspec_dir: Path | None,
    *,
    sparse: bool,
    preset_name: str | None = None,
) -> str | None:
    """Render (if present), round-trip parse, validate layer, and validate merged policy."""
    rendered_yaml: str | None = None
    parsed_candidate: dict[str, Any] | None = None

    if candidate_layer is not None:
        rendered_yaml = render_policy_yaml(
            candidate_layer,
            sparse=sparse,
            preset_name=preset_name,
        )
        parsed, line_map, parse_errors = parse_policy_yaml(
            rendered_yaml, source=str(target_path)
        )
        if parse_errors:
            raise PolicyError(
                "Rendered policy parse error:\n- " + "\n- ".join(parse_errors)
            )
        layer_errors = validate_policy_layer(
            parsed, source=str(target_path), line_map=line_map
        )
        if layer_errors:
            raise PolicyError(
                "Policy validation failed:\n- " + "\n- ".join(layer_errors)
            )
        parsed_candidate = parsed

    global_path = resolve_global_policy_path()
    project_path = resolve_project_policy_path(openspec_dir)

    if scope == "global":
        global_layer = parsed_candidate
    elif global_path.is_file():
        global_layer, global_errors = _load_and_validate_file(global_path)
        if global_errors:
            raise PolicyError(
                "Existing global policy is invalid:\n- " + "\n- ".join(global_errors)
            )
    else:
        global_layer = None

    if scope == "project":
        project_layer = parsed_candidate
    elif project_path is not None and project_path.is_file():
        project_layer, project_errors = _load_and_validate_file(project_path)
        if project_errors:
            raise PolicyError(
                "Existing project policy is invalid:\n- " + "\n- ".join(project_errors)
            )
    else:
        project_layer = None

    merged = copy.deepcopy(DEFAULT_POLICY)
    if global_layer is not None:
        merged = merge_policies(merged, global_layer)
    if project_layer is not None:
        merged = merge_policies(merged, project_layer)

    merged_errors = validate_merged_policy(merged, source="<merged>")
    if merged_errors:
        raise PolicyError(
            "Merged policy validation failed:\n- " + "\n- ".join(merged_errors)
        )

    return rendered_yaml


def cmd_presets(args: argparse.Namespace, openspec_dir: Path | None, as_json: bool) -> int:
    available = parse_available_models(args.available)
    allow_orchestrator = bool(args.allow_orchestrator)
    global_path = resolve_global_policy_path()
    project_path = resolve_project_policy_path(openspec_dir)

    presets_payload: dict[str, dict[str, Any]] = {}
    text_blocks: list[str] = []

    for preset_name in PRESET_ORDER:
        preset_data = get_preset(preset_name)
        synth = EffectivePolicy(
            policy=preset_data,
            configured=False,
            active_sources=[],
            global_path=global_path,
            project_path=project_path,
        )
        bands_payload: dict[str, dict[str, Any]] = {}
        for band_name in BAND_ORDER:
            resolved = resolve_band(
                synth,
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

        retry = dict(preset_data["retry_escalation"])
        excludes = list(preset_data["exclude_patterns"])
        presets_payload[preset_name] = {
            "description": PRESET_DESCRIPTIONS[preset_name],
            "retry_escalation": retry,
            "exclude_patterns": excludes,
            "bands": bands_payload,
        }

        lines = [
            f"Preset: {preset_name}",
            f"Description: {PRESET_DESCRIPTIONS[preset_name]}",
            (
                "Retry escalation: "
                f"logic_gap={retry['logic_gap_step_up_after']}, "
                f"mechanical_miss={retry['mechanical_miss_step_up_after']}"
            ),
            "| Band | Selected | Source | Confirm | Fallback |",
            "| --- | --- | --- | --- | --- |",
        ]
        for band_name in BAND_ORDER:
            entry = bands_payload[band_name]
            confirm_str = "true" if entry["requires_confirmation"] else "false"
            lines.append(
                f"| {band_name} | {entry['selected_model']} | {entry['source']} | "
                f"{confirm_str} | {entry['fallback']} |"
            )
        text_blocks.append("\n".join(lines))

    payload = {
        "preset_order": list(PRESET_ORDER),
        "presets": presets_payload,
    }
    emit_output(payload, "\n\n".join(text_blocks), as_json)
    return 0


def cmd_init(args: argparse.Namespace, openspec_dir: Path | None, as_json: bool) -> int:
    scope, target = _resolve_scope_target(bool(args.project), openspec_dir)
    preset_name = args.preset or "balanced"
    preset_data = get_preset(preset_name)

    if target.exists() and not args.force:
        raise PolicyError(
            f"Policy file already exists at {target}. Pass --force to overwrite."
        )

    content = render_policy_yaml(preset_data, sparse=False, preset_name=preset_name)
    parsed, line_map, parse_errors = parse_policy_yaml(content, source=str(target))
    if parse_errors:
        raise PolicyError("Internal preset template parse error:\n- " + "\n- ".join(parse_errors))
    schema_errors = validate_merged_policy(parsed, source=str(target), line_map=line_map)
    if schema_errors:
        raise PolicyError("Internal preset template validation error:\n- " + "\n- ".join(schema_errors))

    if args.dry_run:
        payload = {
            "path": str(target),
            "scope": scope,
            "preset": preset_name,
            "dry_run": True,
            "created": False,
            "valid": True,
            "yaml": content,
        }
        text = f"[dry-run] Would initialize {scope} model policy ({preset_name}) at {target}\n\n{content.rstrip()}"
        emit_output(payload, text, as_json)
        return 0

    atomic_write_text(target, content)

    payload = {
        "path": str(target),
        "scope": scope,
        "preset": preset_name,
        "created": True,
        "valid": True,
    }
    text = f"Initialized {scope} model policy ({preset_name}) at {target}"
    emit_output(payload, text, as_json)
    return 0


def cmd_set(args: argparse.Namespace, openspec_dir: Path | None, as_json: bool) -> int:
    scope, target = _resolve_scope_target(bool(args.project), openspec_dir)
    kind, parts = _parse_policy_key(args.key, allow_sections=False)

    if target.is_file():
        existing, existing_errors = _load_and_validate_file(target)
        if existing_errors:
            raise PolicyError(
                "Cannot mutate malformed policy file:\n- " + "\n- ".join(existing_errors)
            )
        candidate = copy.deepcopy(existing) if existing is not None else {"version": SCHEMA_VERSION}
        candidate.setdefault("version", SCHEMA_VERSION)
    elif scope == "project":
        candidate = {"version": SCHEMA_VERSION}
    else:
        candidate = copy.deepcopy(DEFAULT_POLICY)

    new_value = _parse_mutation_value(
        args.key,
        kind,
        parts,
        list(args.values),
        append=bool(args.append),
        remove=bool(args.remove),
        scope=scope,
        candidate=candidate,
        openspec_dir=openspec_dir,
    )
    _set_nested(candidate, parts, new_value)

    sparse = scope == "project"
    rendered_yaml = _validate_candidate_layer_and_merge(
        scope,
        target,
        candidate,
        openspec_dir,
        sparse=sparse,
    )
    assert rendered_yaml is not None

    dry_run = bool(args.dry_run)
    action = "created" if not target.is_file() else "updated"
    if not dry_run:
        atomic_write_text(target, rendered_yaml)

    payload = {
        "path": str(target),
        "scope": scope,
        "key": args.key,
        "value": new_value,
        "action": action,
        "dry_run": dry_run,
        "valid": True,
        "yaml": rendered_yaml,
    }
    if dry_run:
        text = f"[dry-run] Would set {args.key} in {scope} policy at {target}\n\n{rendered_yaml.rstrip()}"
    else:
        text = f"Updated {args.key} in {scope} policy at {target}"
    emit_output(payload, text, as_json)
    return 0


def cmd_unset(args: argparse.Namespace, openspec_dir: Path | None, as_json: bool) -> int:
    scope, target = _resolve_scope_target(bool(args.project), openspec_dir)
    _, parts = _parse_policy_key(args.key, allow_sections=True)
    dry_run = bool(args.dry_run)

    if not target.is_file():
        payload = {
            "path": str(target),
            "scope": scope,
            "key": args.key,
            "changed": False,
            "deleted": False,
            "dry_run": dry_run,
            "action": "noop",
            "valid": True,
        }
        text = f"No change: {scope} policy file does not exist at {target}"
        emit_output(payload, text, as_json)
        return 0

    existing, existing_errors = _load_and_validate_file(target)
    if existing_errors:
        raise PolicyError(
            "Cannot mutate malformed policy file:\n- " + "\n- ".join(existing_errors)
        )
    candidate = copy.deepcopy(existing) if existing is not None else {}

    removed = _delete_nested_and_prune(candidate, parts)
    if not removed:
        payload = {
            "path": str(target),
            "scope": scope,
            "key": args.key,
            "changed": False,
            "deleted": False,
            "dry_run": dry_run,
            "action": "noop",
            "valid": True,
        }
        text = f"No change: key '{args.key}' is not set in {scope} policy at {target}"
        emit_output(payload, text, as_json)
        return 0

    remaining_override_keys = [k for k in candidate.keys() if k != "version"]
    if not remaining_override_keys:
        _validate_candidate_layer_and_merge(
            scope,
            target,
            None,
            openspec_dir,
            sparse=(scope == "project"),
        )
        if not dry_run:
            target.unlink()
        payload = {
            "path": str(target),
            "scope": scope,
            "key": args.key,
            "changed": True,
            "deleted": True,
            "dry_run": dry_run,
            "action": "deleted",
            "valid": True,
        }
        if dry_run:
            text = (
                f"[dry-run] Would unset '{args.key}' and remove empty {scope} policy file at {target}"
            )
        else:
            text = f"Unset '{args.key}' and removed empty {scope} policy file at {target}"
        emit_output(payload, text, as_json)
        return 0

    candidate.setdefault("version", SCHEMA_VERSION)
    rendered_yaml = _validate_candidate_layer_and_merge(
        scope,
        target,
        candidate,
        openspec_dir,
        sparse=(scope == "project"),
    )
    assert rendered_yaml is not None

    if not dry_run:
        atomic_write_text(target, rendered_yaml)

    payload = {
        "path": str(target),
        "scope": scope,
        "key": args.key,
        "changed": True,
        "deleted": False,
        "dry_run": dry_run,
        "action": "updated",
        "valid": True,
        "yaml": rendered_yaml,
    }
    if dry_run:
        text = f"[dry-run] Would unset '{args.key}' in {scope} policy at {target}\n\n{rendered_yaml.rstrip()}"
    else:
        text = f"Unset '{args.key}' in {scope} policy at {target}"
    emit_output(payload, text, as_json)
    return 0


def cmd_reset(args: argparse.Namespace, openspec_dir: Path | None, as_json: bool) -> int:
    scope, target = _resolve_scope_target(bool(args.project), openspec_dir)
    dry_run = bool(args.dry_run)

    if scope == "project":
        if args.preset is not None:
            raise PolicyError(
                "Cannot combine --preset with 'reset --project'. "
                "Use 'init --project --preset <name> --force' to write a full project preset, "
                "or 'reset --project' to remove project overrides."
            )
        if not target.is_file():
            payload = {
                "path": str(target),
                "scope": scope,
                "changed": False,
                "deleted": False,
                "dry_run": dry_run,
                "action": "noop",
                "valid": True,
            }
            text = f"No change: project policy file does not exist at {target}"
            emit_output(payload, text, as_json)
            return 0

        _validate_candidate_layer_and_merge(
            scope,
            target,
            None,
            openspec_dir,
            sparse=True,
        )
        if not dry_run:
            target.unlink()
        payload = {
            "path": str(target),
            "scope": scope,
            "changed": True,
            "deleted": True,
            "dry_run": dry_run,
            "action": "deleted",
            "valid": True,
        }
        if dry_run:
            text = f"[dry-run] Would delete project policy file at {target}"
        else:
            text = f"Deleted project policy file at {target}"
        emit_output(payload, text, as_json)
        return 0

    # scope == "global"
    if args.delete and args.preset is not None:
        raise PolicyError("Cannot combine --delete with --preset on 'reset --global'.")

    if args.delete:
        if not target.is_file():
            payload = {
                "path": str(target),
                "scope": scope,
                "changed": False,
                "deleted": False,
                "dry_run": dry_run,
                "action": "noop",
                "valid": True,
            }
            text = f"No change: global policy file does not exist at {target}"
            emit_output(payload, text, as_json)
            return 0

        _validate_candidate_layer_and_merge(
            scope,
            target,
            None,
            openspec_dir,
            sparse=False,
        )
        if not dry_run:
            target.unlink()
        payload = {
            "path": str(target),
            "scope": scope,
            "changed": True,
            "deleted": True,
            "dry_run": dry_run,
            "action": "deleted",
            "valid": True,
        }
        if dry_run:
            text = f"[dry-run] Would delete global policy file at {target}"
        else:
            text = f"Deleted global policy file at {target}"
        emit_output(payload, text, as_json)
        return 0

    preset_name = args.preset or "balanced"
    preset_data = get_preset(preset_name)
    rendered_yaml = _validate_candidate_layer_and_merge(
        scope,
        target,
        preset_data,
        openspec_dir,
        sparse=False,
        preset_name=preset_name,
    )
    assert rendered_yaml is not None

    if not dry_run:
        atomic_write_text(target, rendered_yaml)

    payload = {
        "path": str(target),
        "scope": scope,
        "preset": preset_name,
        "changed": True,
        "deleted": False,
        "dry_run": dry_run,
        "action": "reset",
        "valid": True,
        "yaml": rendered_yaml,
    }
    if dry_run:
        text = f"[dry-run] Would reset global policy to preset '{preset_name}' at {target}\n\n{rendered_yaml.rstrip()}"
    else:
        text = f"Reset global policy to preset '{preset_name}' at {target}"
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


def _format_diff_value(value: Any) -> str:
    """Format a policy value compactly for diff table output."""
    if value is None:
        return "-"
    return json.dumps(value)


def _summarize_simulation_band(resolved: dict[str, Any]) -> dict[str, Any]:
    return {
        "selected_model": resolved["selected_model"],
        "source": resolved["source"],
        "requires_confirmation": resolved["requires_confirmation"],
        "next_band": resolved["next_band"],
    }


def cmd_show(args: argparse.Namespace, openspec_dir: Path | None, as_json: bool) -> int:
    effective = load_effective_policy(openspec_dir)
    if effective.errors:
        raise PolicyError(
            "Invalid active policy:\n- " + "\n- ".join(effective.errors)
        )

    available = parse_available_models(args.available)
    allow_orchestrator = bool(args.allow_orchestrator)
    show_layers = bool(args.layers)
    provenance = dict(effective.provenance)

    bands_payload: dict[str, dict[str, Any]] = {}
    for band_name in BAND_ORDER:
        resolved = resolve_band(
            effective,
            band_name,
            available=available,
            allow_orchestrator=allow_orchestrator,
        )
        entry: dict[str, Any] = {
            "selected_model": resolved["selected_model"],
            "source": resolved["source"],
            "prefer": resolved["prefer"],
            "fallback": resolved["fallback"],
            "requires_confirmation": resolved["requires_confirmation"],
            "next_band": resolved["next_band"],
        }
        if show_layers:
            entry["field_layers"] = {
                "prefer": provenance.get(f"bands.{band_name}.prefer", "default"),
                "fallback": provenance.get(f"bands.{band_name}.fallback", "default"),
                "requires_confirmation": provenance.get(
                    f"bands.{band_name}.requires_confirmation", "default"
                ),
            }
        bands_payload[band_name] = entry

    sources = [str(p) for p in effective.active_sources]
    project_path_str = str(effective.project_path) if effective.project_path is not None else None
    exclude_patterns = list(effective.policy["exclude_patterns"])
    retry_escalation = dict(effective.policy["retry_escalation"])

    payload: dict[str, Any] = {
        "configured": effective.configured,
        "sources": sources,
        "global_path": str(effective.global_path),
        "project_path": project_path_str,
        "exclude_patterns": exclude_patterns,
        "retry_escalation": retry_escalation,
        "bands": bands_payload,
    }
    if show_layers:
        payload["provenance"] = provenance

    status_label = "configured" if effective.configured else "unconfigured (built-in defaults preview)"
    sources_label = ", ".join(sources) if sources else "none"
    excludes_label = ", ".join(exclude_patterns) if exclude_patterns else "none"
    if show_layers:
        retry_line = (
            "Retry escalation: "
            f"logic_gap={retry_escalation['logic_gap_step_up_after']} "
            f"({provenance.get('retry_escalation.logic_gap_step_up_after', 'default')}), "
            f"mechanical_miss={retry_escalation['mechanical_miss_step_up_after']} "
            f"({provenance.get('retry_escalation.mechanical_miss_step_up_after', 'default')})"
        )
        exclude_line = (
            f"Exclude patterns: {excludes_label} "
            f"({provenance.get('exclude_patterns', 'default')})"
        )
    else:
        retry_line = (
            "Retry escalation: "
            f"logic_gap={retry_escalation['logic_gap_step_up_after']}, "
            f"mechanical_miss={retry_escalation['mechanical_miss_step_up_after']}"
        )
        exclude_line = f"Exclude patterns: {excludes_label}"

    lines = [
        f"Status: {status_label}",
        f"Active sources: {sources_label}",
        f"Global path: {effective.global_path}",
        f"Project path: {project_path_str if project_path_str is not None else 'none'}",
        retry_line,
        exclude_line,
        "",
    ]
    if show_layers:
        lines.extend(
            [
                "| Band | Selected | Source | Confirm | Next | Fallback | Layers (prefer/fallback/confirm) |",
                "| --- | --- | --- | --- | --- | --- | --- |",
            ]
        )
    else:
        lines.extend(
            [
                "| Band | Selected | Source | Confirm | Next | Fallback |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        )

    for band_name in BAND_ORDER:
        entry = bands_payload[band_name]
        confirm_str = "true" if entry["requires_confirmation"] else "false"
        next_str = entry["next_band"] if entry["next_band"] is not None else "none"
        if show_layers:
            fl = entry["field_layers"]
            layers_str = f"{fl['prefer']}/{fl['fallback']}/{fl['requires_confirmation']}"
            lines.append(
                f"| {band_name} | {entry['selected_model']} | {entry['source']} | "
                f"{confirm_str} | {next_str} | {entry['fallback']} | {layers_str} |"
            )
        else:
            lines.append(
                f"| {band_name} | {entry['selected_model']} | {entry['source']} | "
                f"{confirm_str} | {next_str} | {entry['fallback']} |"
            )

    emit_output(payload, "\n".join(lines), as_json)
    return 0


def cmd_diff(args: argparse.Namespace, openspec_dir: Path | None, as_json: bool) -> int:
    effective = load_effective_policy(openspec_dir)
    if effective.errors:
        raise PolicyError(
            "Invalid active policy:\n- " + "\n- ".join(effective.errors)
        )

    available = parse_available_models(args.available)
    allow_orchestrator = bool(args.allow_orchestrator)

    changes: list[dict[str, Any]] = []
    for key in _iter_tracked_keys():
        parts = tuple(key.split("."))
        _, default_val = _get_nested(DEFAULT_POLICY, parts)
        if effective.global_layer is not None:
            has_global, global_val = _get_nested(effective.global_layer, parts)
        else:
            has_global, global_val = False, None
        if effective.project_layer is not None:
            has_project, project_val = _get_nested(effective.project_layer, parts)
        else:
            has_project, project_val = False, None
        _, effective_val = _get_nested(effective.policy, parts)

        if (
            (has_global and global_val != default_val)
            or (has_project and project_val != default_val)
            or effective_val != default_val
        ):
            changes.append(
                {
                    "key": key,
                    "layer": effective.provenance.get(key, "default"),
                    "default": copy.deepcopy(default_val),
                    "global": copy.deepcopy(global_val) if has_global else None,
                    "project": copy.deepcopy(project_val) if has_project else None,
                    "effective": copy.deepcopy(effective_val),
                }
            )

    fallback_sim: dict[str, dict[str, Any]] = {}
    live_sim: dict[str, dict[str, Any]] | None = {} if available else None
    for band_name in BAND_ORDER:
        fallback_sim[band_name] = _summarize_simulation_band(
            resolve_band(
                effective,
                band_name,
                available=[],
                allow_orchestrator=allow_orchestrator,
            )
        )
        if live_sim is not None:
            live_sim[band_name] = _summarize_simulation_band(
                resolve_band(
                    effective,
                    band_name,
                    available=available,
                    allow_orchestrator=allow_orchestrator,
                )
            )

    sources = [str(p) for p in effective.active_sources]
    project_path_str = str(effective.project_path) if effective.project_path is not None else None
    payload = {
        "configured": effective.configured,
        "sources": sources,
        "global_path": str(effective.global_path),
        "project_path": project_path_str,
        "change_count": len(changes),
        "changes": changes,
        "simulation": {
            "live": live_sim,
            "fallback_only": fallback_sim,
        },
    }

    status_label = "configured" if effective.configured else "unconfigured (built-in defaults)"
    sources_label = ", ".join(sources) if sources else "none"
    lines = [
        f"Status: {status_label}",
        f"Active sources: {sources_label}",
        f"Differences from built-in defaults: {len(changes)}",
        "",
    ]
    if not changes:
        lines.append("No differences from built-in defaults.")
    else:
        lines.extend(
            [
                "| Key | Layer | Default | Global | Project | Effective |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        )
        for ch in changes:
            lines.append(
                f"| {ch['key']} | {ch['layer']} | "
                f"{_format_diff_value(ch['default'])} | "
                f"{_format_diff_value(ch['global'])} | "
                f"{_format_diff_value(ch['project'])} | "
                f"{_format_diff_value(ch['effective'])} |"
            )

    lines.extend(
        [
            "",
            "Simulation:",
            "| Band | Live | Fallback | Confirm | Next |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for band_name in BAND_ORDER:
        fb = fallback_sim[band_name]
        if live_sim is not None:
            lv = live_sim[band_name]
            live_str = f"{lv['selected_model']} ({lv['source']})"
            confirm_val = lv["requires_confirmation"]
            next_val = lv["next_band"]
        else:
            live_str = "n/a"
            confirm_val = fb["requires_confirmation"]
            next_val = fb["next_band"]
        confirm_str = "true" if confirm_val else "false"
        next_str = next_val if next_val is not None else "none"
        lines.append(
            f"| {band_name} | {live_str} | {fb['selected_model']} | {confirm_str} | {next_str} |"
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

    # presets
    p_presets = subparsers.add_parser(
        "presets",
        help="List built-in named presets with resolved band previews.",
    )
    add_common_flags(p_presets, suppress_defaults=True)
    p_presets.add_argument(
        "--available",
        default=None,
        help="Comma-separated list of live available models.",
    )
    p_presets.add_argument(
        "--allow-orchestrator",
        action="store_true",
        help="Allow Orchestrator (*) models otherwise excluded by exclude_patterns.",
    )

    # init
    p_init = subparsers.add_parser("init", help="Write a commented default or preset model-policy.yaml.")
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
        "--preset",
        default="balanced",
        help=f"Named preset to write ({', '.join(PRESET_ORDER)}; default: balanced).",
    )
    p_init.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing policy file.",
    )
    p_init.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview rendered YAML without modifying disk.",
    )

    # set
    p_set = subparsers.add_parser(
        "set",
        help="Set, append to, or remove from a policy field with strict pre-write validation.",
    )
    add_common_flags(p_set, suppress_defaults=True)
    set_scope = p_set.add_mutually_exclusive_group(required=True)
    set_scope.add_argument(
        "--global",
        dest="global_scope",
        action="store_true",
        help="Mutate the user-global policy file.",
    )
    set_scope.add_argument(
        "--project",
        action="store_true",
        help="Mutate the sparse project openspec/model-policy.yaml file.",
    )
    set_mode = p_set.add_mutually_exclusive_group()
    set_mode.add_argument(
        "--append",
        action="store_true",
        help="Append unique value(s) to a list key instead of replacing it.",
    )
    set_mode.add_argument(
        "--remove",
        action="store_true",
        help="Remove matching value(s) from a list key.",
    )
    p_set.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview rendered YAML without modifying disk.",
    )
    p_set.add_argument(
        "key",
        help="Dotted leaf key (bands.<band>.prefer|fallback|requires_confirmation, retry_escalation.<field>, exclude_patterns).",
    )
    p_set.add_argument(
        "values",
        nargs="+",
        help="Value(s) to assign, append, or remove.",
    )

    # unset
    p_unset = subparsers.add_parser(
        "unset",
        help="Remove a leaf key or section override, pruning empty parents and deleting empty files.",
    )
    add_common_flags(p_unset, suppress_defaults=True)
    unset_scope = p_unset.add_mutually_exclusive_group(required=True)
    unset_scope.add_argument(
        "--global",
        dest="global_scope",
        action="store_true",
        help="Unset key in the user-global policy file.",
    )
    unset_scope.add_argument(
        "--project",
        action="store_true",
        help="Unset key in the project openspec/model-policy.yaml file.",
    )
    p_unset.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview the unset operation without modifying disk.",
    )
    p_unset.add_argument(
        "key",
        help="Dotted leaf key or section (bands.<band>, bands, retry_escalation, exclude_patterns).",
    )

    # reset
    p_reset = subparsers.add_parser(
        "reset",
        help="Reset global policy to a preset (or delete it), or delete project overrides.",
    )
    add_common_flags(p_reset, suppress_defaults=True)
    reset_scope = p_reset.add_mutually_exclusive_group(required=True)
    reset_scope.add_argument(
        "--global",
        dest="global_scope",
        action="store_true",
        help="Reset or delete the user-global policy file.",
    )
    reset_scope.add_argument(
        "--project",
        action="store_true",
        help="Delete the project openspec/model-policy.yaml override file.",
    )
    p_reset.add_argument(
        "--preset",
        default=None,
        help=f"Preset to write when resetting global ({', '.join(PRESET_ORDER)}; default: balanced).",
    )
    p_reset.add_argument(
        "--delete",
        action="store_true",
        help="Delete the global policy file instead of rewriting a preset.",
    )
    p_reset.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview the reset operation without modifying disk.",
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
    p_show.add_argument(
        "--layers",
        action="store_true",
        help="Include per-field layer attribution (default, global, project).",
    )

    # diff
    p_diff = subparsers.add_parser(
        "diff",
        help="Show keys differing from built-in defaults and simulate live vs. fallback resolution.",
    )
    add_common_flags(p_diff, suppress_defaults=True)
    p_diff.add_argument(
        "--available",
        default=None,
        help="Comma-separated list of live available models.",
    )
    p_diff.add_argument(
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
        if args.command == "presets":
            return cmd_presets(args, openspec_dir, as_json)
        if args.command == "init":
            return cmd_init(args, openspec_dir, as_json)
        if args.command == "set":
            return cmd_set(args, openspec_dir, as_json)
        if args.command == "unset":
            return cmd_unset(args, openspec_dir, as_json)
        if args.command == "reset":
            return cmd_reset(args, openspec_dir, as_json)
        if args.command == "validate":
            return cmd_validate(args, openspec_dir, as_json)
        if args.command == "resolve":
            return cmd_resolve(args, openspec_dir, as_json)
        if args.command == "show":
            return cmd_show(args, openspec_dir, as_json)
        if args.command == "diff":
            return cmd_diff(args, openspec_dir, as_json)
        raise PolicyError(f"Unknown command: {args.command}")
    except PolicyError as exc:
        if as_json:
            print(json.dumps({"error": str(exc)}, indent=2), file=sys.stderr)
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
