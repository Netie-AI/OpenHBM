#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Assert hbm4_ctrl AXI4 front-end contract doc stays published and non-vacuous."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = (
    REPO_ROOT / "hw" / "ip" / "hbm4_ctrl" / "doc" / "axi4_frontend_contract.md"
)

FREEZE_RE = re.compile(
    r"published\s+AXI|frozen\s+AXI|AXI4\s+front-end\s+wire",
    re.IGNORECASE,
)

PARAM_NAMES = ("AXI_ID_W", "AXI_ADDR_W", "AXI_DATA_W")

PORT_NAMES = (
    "awvalid_i",
    "awready_o",
    "wvalid_i",
    "wready_o",
    "bvalid_o",
    "arvalid_i",
    "rvalid_o",
    "rdata_o",
)

SUBSET_MARKERS = ("INCR", "DECERR")


def main() -> int:
    if not CONTRACT.is_file():
        print(f"[check_axi_contract] missing: {CONTRACT}", file=sys.stderr)
        return 1

    text = CONTRACT.read_text(encoding="utf-8")
    errors: list[str] = []
    rel = CONTRACT.relative_to(REPO_ROOT).as_posix()

    if not FREEZE_RE.search(text):
        errors.append(
            f"{rel}: missing freeze phrase matching "
            "'published AXI' / 'frozen AXI' / 'AXI4 front-end wire'"
        )

    for name in PARAM_NAMES:
        if name not in text:
            errors.append(f"{rel}: missing parameter name {name}")

    for name in PORT_NAMES:
        if name not in text:
            errors.append(f"{rel}: missing port signal name {name}")

    for marker in SUBSET_MARKERS:
        if marker not in text:
            errors.append(f"{rel}: missing subset marker {marker}")

    has_depth = bool(re.search(r"depth", text, re.IGNORECASE))
    has_fifo = bool(re.search(r"FIFO", text, re.IGNORECASE))
    has_four = "4" in text
    if not (has_depth or has_fifo) or not has_four:
        errors.append(
            f"{rel}: missing FIFO depth-4 subset marker "
            "(need 'depth' or 'FIFO', and '4')"
        )

    if errors:
        for err in errors:
            print(f"[check_axi_contract] FAIL: {err}", file=sys.stderr)
        return 1

    print("[check_axi_contract] OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
