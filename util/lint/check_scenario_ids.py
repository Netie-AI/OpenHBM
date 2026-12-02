#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""EPIC-H03: cocotb leaf tests must carry a scenario ID token (_scNN_).

Scans hw/ip/*/dv/tests/test_*.py for def/async def test_* names. A name is
compliant if it matches _scNN_ or starts with test_scNN_ (NN = two+ digits).
Non-compliant names must appear in util/lint/scenario_id_allowlist.txt as
path::test_name (repo-relative posix). Allowlist entries that are already
compliant fail (stale allowlist).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ALLOWLIST_PATH = REPO_ROOT / "util" / "lint" / "scenario_id_allowlist.txt"
TESTS_GLOB = "hw/ip/*/dv/tests/test_*.py"

DEF_RE = re.compile(r"^(?:async\s+)?def\s+(test_\w+)\s*\(")
SCENARIO_RE = re.compile(r"(?:^test_sc\d{2,}_|_sc\d{2,}_)")


def is_compliant(name: str) -> bool:
    return SCENARIO_RE.search(name) is not None


def load_allowlist(path: Path) -> set[str]:
    entries: set[str] = set()
    if not path.is_file():
        return entries
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        entries.add(line)
    return entries


def iter_tests() -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for path in sorted(REPO_ROOT.glob(TESTS_GLOB)):
        rel = path.relative_to(REPO_ROOT).as_posix()
        for raw in path.read_text(encoding="utf-8").splitlines():
            m = DEF_RE.match(raw.strip())
            if m is None:
                continue
            found.append((rel, m.group(1)))
    return found


def main() -> int:
    allow = load_allowlist(ALLOWLIST_PATH)
    errors: list[str] = []
    seen_keys: set[str] = set()

    for rel, name in iter_tests():
        key = f"{rel}::{name}"
        seen_keys.add(key)
        compliant = is_compliant(name)
        if key in allow:
            if compliant:
                errors.append(
                    f"stale allowlist entry (already compliant): {key}"
                )
            continue
        if not compliant:
            errors.append(f"missing scenario ID token: {key}")

    for key in sorted(allow - seen_keys):
        # Orphan allowlist rows are debt noise; fail so the list stays tight.
        errors.append(f"allowlist entry not found in scanned tests: {key}")

    if errors:
        for err in errors:
            print(f"[check_scenario_ids] FAIL: {err}", file=sys.stderr)
        return 1

    print("[check_scenario_ids] OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
