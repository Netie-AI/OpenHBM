#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""EPIC-H02/H06 contract freeze: AXI + DFI + stub docs; phy_shim must adopt H02 DFI."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
LINT_DIR = Path(__file__).resolve().parent

AXI_CONTRACT = (
    REPO_ROOT / "hw" / "ip" / "hbm4_ctrl" / "doc" / "axi4_frontend_contract.md"
)
DFI_CONTRACT = (
    REPO_ROOT / "hw" / "ip" / "hbm4_ctrl" / "doc" / "dfi_boundary_contract.md"
)
STUB_RFC = REPO_ROOT / "docs" / "rfcs" / "0003-axi-dfi-stub-datapath.md"
PHY_SHIM_DIR = REPO_ROOT / "hw" / "ip" / "hbm4_phy_shim"
PHY_SHIM_DOC = PHY_SHIM_DIR / "doc" / "hbm4_phy_shim.md"

CHECKERS = (
    "check_axi_contract.py",
    "check_dfi_contract.py",
    "check_stub_datapath_honesty.py",
)

H02_CITATION_MARKERS = ("hbm4_ctrl_dfi_pkg", "dfi_boundary_contract")
H02_WIDTH_MARKERS = ("DFI_ADDR_W", "DFI_DATA_W")


def _run_checker(name: str) -> int:
    script = LINT_DIR / name
    if not script.is_file():
        print(f"[check_contract_freeze] missing checker: {script}", file=sys.stderr)
        return 1
    proc = subprocess.run(
        [sys.executable, str(script)],
        cwd=str(REPO_ROOT),
    )
    if proc.returncode != 0:
        print(
            f"[check_contract_freeze] FAIL: {name} exited {proc.returncode}",
            file=sys.stderr,
        )
    return proc.returncode


def _check_phy_shim_adoption() -> int:
    if not PHY_SHIM_DIR.is_dir():
        print(
            f"[check_contract_freeze] FAIL: {PHY_SHIM_DIR.relative_to(REPO_ROOT).as_posix()} "
            "must exist (EPIC-H06 adopts H02 DFI)",
            file=sys.stderr,
        )
        return 1

    if not PHY_SHIM_DOC.is_file():
        print(
            f"[check_contract_freeze] FAIL: missing "
            f"{PHY_SHIM_DOC.relative_to(REPO_ROOT).as_posix()}",
            file=sys.stderr,
        )
        return 1

    text = PHY_SHIM_DOC.read_text(encoding="utf-8")
    if not any(marker in text for marker in H02_CITATION_MARKERS):
        print(
            f"[check_contract_freeze] FAIL: "
            f"{PHY_SHIM_DOC.relative_to(REPO_ROOT).as_posix()} must cite "
            "hbm4_ctrl_dfi_pkg or dfi_boundary_contract (H02 DFI adoption)",
            file=sys.stderr,
        )
        return 1

    missing_widths = [m for m in H02_WIDTH_MARKERS if m not in text]
    if missing_widths:
        print(
            f"[check_contract_freeze] FAIL: "
            f"{PHY_SHIM_DOC.relative_to(REPO_ROOT).as_posix()} must name "
            f"{', '.join(missing_widths)} (H02 widths)",
            file=sys.stderr,
        )
        return 1

    return 0


def main() -> int:
    rc = _check_phy_shim_adoption()
    if rc != 0:
        return rc

    for name in CHECKERS:
        rc = _run_checker(name)
        if rc != 0:
            return rc

    paths = (
        AXI_CONTRACT.relative_to(REPO_ROOT).as_posix(),
        DFI_CONTRACT.relative_to(REPO_ROOT).as_posix(),
        STUB_RFC.relative_to(REPO_ROOT).as_posix(),
        PHY_SHIM_DOC.relative_to(REPO_ROOT).as_posix(),
    )
    print("[check_contract_freeze] OK")
    print(f"[check_contract_freeze] surfaces: {', '.join(paths)}")
    print(
        "[check_contract_freeze] phy_shim: present; "
        "doc cites H02 DFI adoption (hbm4_ctrl_dfi_pkg / dfi_boundary_contract)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
