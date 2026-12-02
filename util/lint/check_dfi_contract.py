#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Assert hbm4_ctrl DFI boundary contract doc stays published and non-vacuous."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = (
    REPO_ROOT / "hw" / "ip" / "hbm4_ctrl" / "doc" / "dfi_boundary_contract.md"
)

HOME_MARKERS = ("hbm4_ctrl_dfi_pkg", "phy_shim")

PARAM_NAMES = (
    "DFI_ADDR_W",
    "DFI_DATA_W",
    "DFI_BG_W",
    "DFI_BANK_W",
    "T_DFI_RDDATA_EN",
    "T_DFI_WRDATA_EN",
)

PORT_NAMES = (
    "dfi_ras_n_o",
    "dfi_cas_n_o",
    "dfi_we_n_o",
    "dfi_wrdata_o",
    "dfi_rddata_i",
    "dfi_ctrlupd_req_o",
)

NO_PHY_SHIM_RE = re.compile(
    r"no phy_shim|not implement phy_shim|until phy_shim",
    re.IGNORECASE,
)


def main() -> int:
    if not CONTRACT.is_file():
        print(f"[check_dfi_contract] missing: {CONTRACT}", file=sys.stderr)
        return 1

    text = CONTRACT.read_text(encoding="utf-8")
    errors: list[str] = []
    rel = CONTRACT.relative_to(REPO_ROOT).as_posix()

    for marker in HOME_MARKERS:
        if marker not in text:
            errors.append(f"{rel}: missing home-of-types marker {marker}")

    for name in PARAM_NAMES:
        if name not in text:
            errors.append(f"{rel}: missing parameter name {name}")

    for name in PORT_NAMES:
        if name not in text:
            errors.append(f"{rel}: missing port signal name {name}")

    if not NO_PHY_SHIM_RE.search(text):
        errors.append(
            f"{rel}: missing phrase matching "
            "'no phy_shim' / 'not implement phy_shim' / 'until phy_shim'"
        )

    if errors:
        for err in errors:
            print(f"[check_dfi_contract] FAIL: {err}", file=sys.stderr)
        return 1

    print("[check_dfi_contract] OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
