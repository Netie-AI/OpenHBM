#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Require cycle-stub labels on hbm4_ctrl_pkg bring-up timing parameters."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PKG = REPO_ROOT / "hw" / "ip" / "hbm4_ctrl" / "rtl" / "hbm4_ctrl_pkg.sv"

STUB_PARAMS = ("T_RCD", "T_RAS", "T_RP", "T_RC")
PARAM_RE = re.compile(
    r"^\s*parameter\s+int\s+unsigned\s+("
    + "|".join(STUB_PARAMS)
    + r")\b"
)
STUB_RE = re.compile(r"cycle\s+stub|\bSTUB\b", re.IGNORECASE)
LOOKBACK = 8


def main() -> int:
    if not PKG.is_file():
        print(f"[check_cycle_stub_labels] missing: {PKG}", file=sys.stderr)
        return 1

    lines = PKG.read_text(encoding="utf-8").splitlines()
    found: dict[str, int] = {}
    errors: list[str] = []

    for idx, line in enumerate(lines):
        m = PARAM_RE.match(line)
        if not m:
            continue
        name = m.group(1)
        if name in found:
            errors.append(f"{PKG}:{idx + 1}: duplicate parameter {name}")
            continue
        found[name] = idx + 1
        window = lines[max(0, idx - LOOKBACK) : idx + 1]
        if not any(STUB_RE.search(w) for w in window):
            errors.append(
                f"{PKG}:{idx + 1}: {name} missing nearby "
                f"'cycle stub' or 'STUB' marker (within {LOOKBACK} preceding lines)"
            )

    for name in STUB_PARAMS:
        if name not in found:
            errors.append(f"{PKG}:1: missing parameter {name}")

    if errors:
        for err in errors:
            print(f"[check_cycle_stub_labels] FAIL: {err}", file=sys.stderr)
        return 1

    print("[check_cycle_stub_labels] OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
