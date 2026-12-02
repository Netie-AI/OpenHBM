#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""EPIC-H04 / TICKET-H04-01: leaf IP docs must carry port table + cycle narrative.

For each of addr_map, ecc, refresh_mgr, hbm4_ctrl, hbm4_phy_shim, require
hw/ip/<ip>/doc/<ip>.md to exist and contain:

  1. A Port / Ports / Port and parameter (or Port/parameter) section with a
     markdown table whose header includes `name` and `dir`.
  2. A Cycle section with at least three numbered/bulleted happy-path steps.
  3. A Diagram section naming a docs/diagrams/ path (file need not exist yet).

Exit non-zero with file + missing rule. No vacuous assert True.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
LEAF_IPS = ("addr_map", "ecc", "refresh_mgr", "hbm4_ctrl", "hbm4_phy_shim")

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
PORT_HEAD_RE = re.compile(
    r"^#+\s+port(?:s|/parameter|\s+and\s+parameter)?\b",
    re.IGNORECASE,
)
CYCLE_HEAD_RE = re.compile(r"^#+\s+cycle\b", re.IGNORECASE)
DIAGRAM_HEAD_RE = re.compile(r"^#+\s+diagram\b", re.IGNORECASE)
TABLE_SEP_RE = re.compile(r"^\|?\s*:?-{3,}")
STEP_RE = re.compile(
    r"^(?:\s*(?:\d+[.)]\s+|\-\s+cycle\b|\*\s+cycle\b))",
    re.IGNORECASE,
)
DIAGRAM_PATH_RE = re.compile(
    r"`[^`]*docs/diagrams/[^`]+`|\[[^\]]*\]\([^)]*docs/diagrams/[^)]+\)|"
    r"(?<![`/\w])docs/diagrams/[A-Za-z0-9_./\-]+"
)


def split_sections(text: str) -> list[tuple[int, str, str]]:
    """Return (level, heading_line, body) pairs; body excludes nested heads."""
    lines = text.splitlines()
    sections: list[tuple[int, str, str]] = []
    cur_level = 0
    cur_head = ""
    cur_body: list[str] = []
    for line in lines:
        m = HEADING_RE.match(line)
        if m:
            if cur_head or cur_body:
                sections.append((cur_level, cur_head, "\n".join(cur_body)))
            cur_level = len(m.group(1))
            cur_head = line
            cur_body = []
        else:
            cur_body.append(line)
    if cur_head or cur_body:
        sections.append((cur_level, cur_head, "\n".join(cur_body)))
    return sections


def find_section(
    sections: list[tuple[int, str, str]], head_re: re.Pattern[str]
) -> str | None:
    """Body of matching section including nested deeper headings until same level."""
    for i, (level, head, body) in enumerate(sections):
        if not head or not head_re.match(head.strip()):
            continue
        parts = [body]
        for j in range(i + 1, len(sections)):
            nest_level, nest_head, nest_body = sections[j]
            if nest_level <= level:
                break
            parts.append(nest_head)
            parts.append(nest_body)
        return "\n".join(parts)
    return None


def port_table_ok(body: str) -> bool:
    lines = body.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("|") and "name" in line.lower() and "dir" in line.lower():
            # Prefer width / clock / reset columns when present; require name+dir.
            if i + 1 < len(lines) and TABLE_SEP_RE.search(lines[i + 1].strip()):
                # At least one data row after separator.
                if i + 2 < len(lines) and lines[i + 2].strip().startswith("|"):
                    return True
        i += 1
    return False


def cycle_steps_ok(body: str) -> bool:
    count = 0
    for raw in body.splitlines():
        if STEP_RE.match(raw):
            count += 1
            if count >= 3:
                return True
    return False


def diagram_path_ok(body: str) -> bool:
    return DIAGRAM_PATH_RE.search(body) is not None


def check_doc(ip: str) -> list[str]:
    rel = f"hw/ip/{ip}/doc/{ip}.md"
    path = REPO_ROOT / rel
    errors: list[str] = []
    if not path.is_file():
        return [f"{rel}: file missing"]

    text = path.read_text(encoding="utf-8")
    sections = split_sections(text)

    port_body = find_section(sections, PORT_HEAD_RE)
    if port_body is None:
        errors.append(f"{rel}: missing Port / Ports / Port and parameter heading")
    elif not port_table_ok(port_body):
        errors.append(
            f"{rel}: Port section needs a markdown table with name+dir "
            f"(prefer width/clock/reset) and at least one data row"
        )

    cycle_body = find_section(sections, CYCLE_HEAD_RE)
    if cycle_body is None:
        errors.append(f"{rel}: missing Cycle narrative heading")
    elif not cycle_steps_ok(cycle_body):
        errors.append(
            f"{rel}: Cycle section needs >=3 numbered steps "
            f"(1. / 1) / '- cycle ...')"
        )

    diagram_body = find_section(sections, DIAGRAM_HEAD_RE)
    if diagram_body is None:
        errors.append(f"{rel}: missing Diagram heading")
    elif not diagram_path_ok(diagram_body):
        errors.append(
            f"{rel}: Diagram section must name a docs/diagrams/ path "
            f"(backtick, markdown link, or plain path)"
        )

    return errors


def main() -> int:
    errors: list[str] = []
    for ip in LEAF_IPS:
        errors.extend(check_doc(ip))

    if errors:
        for err in errors:
            print(f"[check_ip_doc_skeleton] FAIL: {err}", file=sys.stderr)
        return 1

    print("[check_ip_doc_skeleton] OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
