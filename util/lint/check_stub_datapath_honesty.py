#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Assert RFC 0003 stub-datapath honesty stays published and non-vacuous."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
RFC = REPO_ROOT / "docs" / "rfcs" / "0003-axi-dfi-stub-datapath.md"

# Each entry: (label, compiled regex). All must match (case-insensitive).
REQUIRED = (
    (
        "not forwarded / not forward (write path)",
        re.compile(r"not\s+forward(?:ed)?", re.IGNORECASE),
    ),
    (
        "fabricat (read path)",
        re.compile(r"fabricat", re.IGNORECASE),
    ),
    (
        "dfi_wrdata_o",
        re.compile(r"dfi_wrdata_o"),
    ),
    (
        "hbm4_ctrl_dfi_bridge",
        re.compile(r"hbm4_ctrl_dfi_bridge"),
    ),
    (
        "hbm4_ctrl_axi4_slave",
        re.compile(r"hbm4_ctrl_axi4_slave"),
    ),
)


def main() -> int:
    if not RFC.is_file():
        print(f"[check_stub_datapath_honesty] missing: {RFC}", file=sys.stderr)
        return 1

    text = RFC.read_text(encoding="utf-8")
    rel = RFC.relative_to(REPO_ROOT).as_posix()
    errors: list[str] = []

    for label, pattern in REQUIRED:
        if not pattern.search(text):
            errors.append(f"{rel}: missing required token/phrase: {label}")

    if errors:
        for err in errors:
            print(f"[check_stub_datapath_honesty] FAIL: {err}", file=sys.stderr)
        return 1

    print("[check_stub_datapath_honesty] OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
