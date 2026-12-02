#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""EPIC-H04 / TICKET-H04-02: leaf IP Diagram sections must link real mermaid.

For each of addr_map, ecc, refresh_mgr, hbm4_ctrl, hbm4_phy_shim:

  1. hw/ip/<ip>/doc/<ip>.md has a Diagram section.
  2. The first docs/diagrams/... path in that section resolves under the
     repo root, exists, and is non-empty.
  3. The file content starts with (or contains as a mermaid opener) a
     flowchart / sequenceDiagram / graph keyword or a %% mermaid header.

Exit non-zero with file + missing rule. No vacuous assert True.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
LEAF_IPS = ("addr_map", "ecc", "refresh_mgr", "hbm4_ctrl", "hbm4_phy_shim")

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
DIAGRAM_HEAD_RE = re.compile(r"^#+\s+diagram\b", re.IGNORECASE)

# Prefer backtick / markdown-link forms; also accept bare repo-relative paths.
DIAGRAM_PATH_RE = re.compile(
    r"`((?:[^`]*?/)?docs/diagrams/[A-Za-z0-9_./\-]+)`|"
    r"\[[^\]]*\]\(((?:[^)]*?/)?docs/diagrams/[^)]+)\)|"
    r"(?<![`/\w])(docs/diagrams/[A-Za-z0-9_./\-]+)"
)

MERMAID_OPEN_RE = re.compile(
    r"(?m)^\s*(?:%%|flowchart\b|sequenceDiagram\b|graph\b)"
)


def split_sections(text: str) -> list[tuple[int, str, str]]:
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


def first_diagram_path(body: str) -> str | None:
    """Return repo-relative docs/diagrams/... path (normalize ../ prefixes)."""
    m = DIAGRAM_PATH_RE.search(body)
    if not m:
        return None
    raw = next(g for g in m.groups() if g)
    raw = raw.strip().strip("\"'")
    # Drop leading ../ junk from relative markdown links.
    while raw.startswith("../"):
        raw = raw[3:]
    idx = raw.find("docs/diagrams/")
    if idx < 0:
        return None
    return raw[idx:]


def check_diagram_file(rel: str) -> list[str]:
    errors: list[str] = []
    path = REPO_ROOT / rel
    if not path.is_file():
        return [f"{rel}: diagram file missing"]
    if path.stat().st_size <= 0:
        return [f"{rel}: diagram file is empty"]
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        return [f"{rel}: diagram file has no content"]
    if not MERMAID_OPEN_RE.search(text):
        errors.append(
            f"{rel}: not mermaid — need flowchart / sequenceDiagram / "
            f"graph opener or %% header"
        )
    return errors


def check_ip(ip: str) -> list[str]:
    rel_doc = f"hw/ip/{ip}/doc/{ip}.md"
    path = REPO_ROOT / rel_doc
    errors: list[str] = []
    if not path.is_file():
        return [f"{rel_doc}: file missing"]

    sections = split_sections(path.read_text(encoding="utf-8"))
    diagram_body = find_section(sections, DIAGRAM_HEAD_RE)
    if diagram_body is None:
        return [f"{rel_doc}: missing Diagram heading"]

    diag_rel = first_diagram_path(diagram_body)
    if diag_rel is None:
        return [
            f"{rel_doc}: Diagram section must name a docs/diagrams/ path "
            f"(backtick, markdown link, or plain path)"
        ]

    allowed = {f"docs/diagrams/{ip}.mmd", f"docs/diagrams/{ip}.md"}
    if diag_rel not in allowed:
        return [
            f"{rel_doc}: Diagram path must be docs/diagrams/{ip}.mmd "
            f"(or .md wrapper); got {diag_rel}"
        ]

    errors.extend(check_diagram_file(diag_rel))
    return errors


def main() -> int:
    errors: list[str] = []
    for ip in LEAF_IPS:
        errors.extend(check_ip(ip))

    if errors:
        for err in errors:
            print(f"[check_ip_diagrams] FAIL: {err}", file=sys.stderr)
        return 1

    print("[check_ip_diagrams] OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
