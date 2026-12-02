# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Cross-IP anti-stub + integration surface tests for hbm4_ctrl_path (H07-04).

Always runnable on bare Windows (no Verilator). Exercises that
`addr_map`, `ecc`, and `refresh_mgr` are real instances on the subsystem
top; a deliberate stub mutation must fail. Full Verilator cocotb lives in
``test_hbm4_ctrl_path_sim.py`` (Docker ``openhbm-sim:local``); host
residual is documented in ``dv/README.md`` -- this file does not claim
H08 E2E coverplan green.
"""

from __future__ import annotations

import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

DV_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = DV_DIR.parents[3]
RTL_PATH = REPO_ROOT / "hw" / "subsystems" / "hbm4_ctrl_path" / "rtl" / "hbm4_ctrl_path.sv"
CHECKER = DV_DIR / "check_anti_stub.py"

sys.path.insert(0, str(DV_DIR))
from check_anti_stub import (  # noqa: E402
    REQUIRED_INSTANCES,
    check_file,
    check_text,
    mutate_stub_out,
)

COV: dict[str, dict[str, int]] = {}


def _touch(cp: str, bn: str) -> None:
    if cp not in COV:
        COV[cp] = {}
    COV[cp].setdefault(bn, 0)
    COV[cp][bn] += 1


def _write_coverage() -> None:
    root = ET.Element("coverage")
    for cp_name, bins in COV.items():
        cp_el = ET.SubElement(root, "coverpoint", name=cp_name)
        for bn, hits in bins.items():
            ET.SubElement(cp_el, "bin", name=bn, hits=str(hits))
    out = DV_DIR / "coverage.xml"
    ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)


def test_sc01_ctrl_path_anti_stub_instances() -> None:
    """sc01: live RTL must instantiate addr_map, ecc, refresh_mgr."""
    assert RTL_PATH.is_file(), f"missing {RTL_PATH}"
    text = RTL_PATH.read_text(encoding="utf-8", errors="replace")
    # Named leafs must appear as real integration vocabulary (acceptance scan).
    for leaf in ("addr_map", "ecc", "refresh_mgr"):
        assert leaf in text, f"leaf name missing from RTL: {leaf}"

    errors = check_file(RTL_PATH)
    assert not errors, "anti-stub failed:\n  " + "\n  ".join(errors)

    # CLI entry must also exit 0 (paired checker invoked by the suite).
    proc = subprocess.run(
        [sys.executable, str(CHECKER), "--rtl", str(RTL_PATH)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr or proc.stdout

    _touch("ctrl_path_cross", "sc01_anti_stub_instances")
    _write_coverage()


@pytest.mark.parametrize(
    "inst",
    [name for _, name in REQUIRED_INSTANCES],
    ids=[name for _, name in REQUIRED_INSTANCES],
)
def test_sc02_ctrl_path_anti_stub_negative(inst: str) -> None:
    """sc02: commenting out any one leaf instance must refuse green."""
    text = RTL_PATH.read_text(encoding="utf-8", errors="replace")
    mutated = mutate_stub_out(text, inst)
    assert mutated != text, f"mutation did not touch {inst}"
    errors = check_text(mutated)
    assert errors, f"stubbing {inst} still passed (false-green)"

    proc = subprocess.run(
        [
            sys.executable,
            str(CHECKER),
            "--rtl",
            str(RTL_PATH),
            "--mutate-stub",
            inst,
        ],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    # --mutate-stub expects failure of the mutated design -> checker exit 0
    # when the negative path works (documented in check_anti_stub.main).
    assert proc.returncode == 0, proc.stderr or proc.stdout

    _touch("ctrl_path_cross", "sc02_anti_stub_negative")
    _write_coverage()


def test_sc03_ctrl_path_integration_port_hooks() -> None:
    """sc03: observable hooks depend on all three leafs (not silent tie-offs).

    Refresh: drfm_req_o <- refresh_mgr.drfm_pending_o
    Addr map: am_rsp_valid_o <- addr_map.rsp_valid_o
    ECC: ecc_ce_o / ecc_ue_o <- ecc.ce_o / ue_o
    """
    body = RTL_PATH.read_text(encoding="utf-8", errors="replace")
    # Strip comments so a commented hook cannot satisfy the gate.
    no_block = re.sub(r"/\*.*?\*/", "", body, flags=re.DOTALL)
    clean = re.sub(r"//.*?$", "", no_block, flags=re.MULTILINE)

    hooks = {
        "refresh_mgr->drfm": r"\.drfm_pending_o\s*\(\s*drfm_req_o\s*\)",
        "addr_map->am_rsp": r"\.rsp_valid_o\s*\(\s*am_rsp_valid_o\s*\)",
        "ecc->ce": r"\.ce_o\s*\(\s*ecc_ce_o\s*\)",
        "ecc->ue": r"\.ue_o\s*\(\s*ecc_ue_o\s*\)",
    }
    for label, pat in hooks.items():
        assert re.search(pat, clean), f"missing live hook {label}: {pat}"

    # Forbidden silent zeros on the same surface.
    for pat in (
        r"assign\s+drfm_req_o\s*=\s*1'b0\b",
        r"assign\s+ecc_ce_o\s*=\s*1'b0\b",
        r"assign\s+am_rsp_valid_o\s*=\s*1'b0\b",
    ):
        assert re.search(pat, clean) is None, f"tie-off present: {pat}"

    _touch("ctrl_path_cross", "sc03_integration_port_hooks")
    _write_coverage()
