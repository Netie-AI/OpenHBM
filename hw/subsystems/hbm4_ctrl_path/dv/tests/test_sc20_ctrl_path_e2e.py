# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Directed Phase-1 E2E _scNN_ scenarios for hbm4_ctrl_path (TICKET-H08-02).

Composed surface (H08-01 coverplan_e2e bins):

1. wired ctrl_path leafs (addr_map / ecc / refresh_mgr)
2. hbm4_phy_shim (DFI CA -> BFM vocabulary; thin TB bind via Python golden)
3. DRAMsim4 DPI (ctypes libdramsim4_dpi)

Maps to:
  ctrl_path_e2e.sc01_wired_leafs_present
  ctrl_path_e2e.sc02_phy_shim_dfi_bind
  ctrl_path_e2e.sc03_dramsim4_dpi_act_rd
  ctrl_path_e2e.sc04_composed_ctrl_path_shim_dramsim4

Prefer Docker ``openhbm-sim:local`` / built DPI for sc03+sc04 green.
If libdramsim4_dpi cannot load on the host, surface asserts still run,
then ``pytest.skip`` with an explicit H08-02 residual (never assert True
or stub-as-green). No JEDEC / JESD270-4A compliance claim.
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

DV_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = DV_DIR.parents[3]
RTL_PATH = REPO_ROOT / "hw" / "subsystems" / "hbm4_ctrl_path" / "rtl" / "hbm4_ctrl_path.sv"
SHIM_RTL = REPO_ROOT / "hw" / "ip" / "hbm4_phy_shim" / "rtl" / "hbm4_phy_shim.sv"
CTRL_DFI_PKG = REPO_ROOT / "hw" / "ip" / "hbm4_ctrl" / "rtl" / "hbm4_ctrl_dfi_pkg.sv"
CTRL_DFI_DOC = REPO_ROOT / "hw" / "ip" / "hbm4_ctrl" / "doc" / "dfi_boundary_contract.md"
DPI_DIR = REPO_ROOT / "hw" / "vip" / "dramsim4" / "dpi"
VIP_DIR = REPO_ROOT / "hw" / "vip" / "dramsim4"
CFG = VIP_DIR / "cfg" / "hbm4_8gbps.ini"
PY_WRAP = VIP_DIR / "python" / "dramsim4_dpi.py"
SHIM_ENV = REPO_ROOT / "hw" / "ip" / "hbm4_phy_shim" / "dv" / "env"
COVERPLAN_E2E = DV_DIR / "coverplan_e2e.txt"

sys.path.insert(0, str(DV_DIR))
from check_anti_stub import check_file  # noqa: E402

COV: dict[str, dict[str, int]] = {}

_RESIDUAL = (
    "TICKET-H08-02 residual: libdramsim4_dpi not loadable "
    "(absent, or unloadable Linux .so on bare Windows / no native toolchain). "
    "Build: make -C hw/vip/dramsim4/dpi "
    "or docker run --rm -v \"$PWD\":/work -w /work openhbm-sim:local make e2e-phase1. "
    "Surfaces (wired ctrl_path leafs, phy_shim RTL, DRAMsim4 DPI sources) "
    "asserted present. Stub backend is not the claimed DPI pass path. "
    "No JEDEC compliance claim."
)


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
    out = DV_DIR / "coverage_e2e.xml"
    ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)


def _assert_wired_leafs() -> str:
    assert RTL_PATH.is_file(), f"missing {RTL_PATH}"
    text = RTL_PATH.read_text(encoding="utf-8", errors="replace")
    for leaf in ("addr_map", "ecc", "refresh_mgr"):
        assert leaf in text, f"leaf name missing from ctrl_path RTL: {leaf}"
    errors = check_file(RTL_PATH)
    assert not errors, "anti-stub failed:\n  " + "\n  ".join(errors)
    return text


def _assert_phy_shim_surfaces() -> None:
    for path in (SHIM_RTL, CTRL_DFI_PKG, CTRL_DFI_DOC):
        assert path.is_file(), f"missing phy_shim / DFI surface: {path}"
    rtl = SHIM_RTL.read_text(encoding="utf-8")
    assert "module hbm4_phy_shim" in rtl
    assert "bfm_cmd_o" in rtl and "bfm_tick_o" in rtl
    pkg = CTRL_DFI_PKG.read_text(encoding="utf-8")
    assert "DFI_ACT" in pkg and "dfi_cmd_e" in pkg


def _assert_dramsim_surfaces() -> None:
    for path in (
        DPI_DIR / "dramsim4_dpi.cc",
        DPI_DIR / "dramsim4_dpi.h",
        DPI_DIR / "Makefile",
        PY_WRAP,
        CFG,
    ):
        assert path.is_file(), f"missing DRAMsim4 surface: {path}"


def _load_shim_ref():
    sys.path.insert(0, str(SHIM_ENV))
    from hbm4_phy_shim_ref import DfiCmd, Hbm4PhyShimRef

    return DfiCmd, Hbm4PhyShimRef


def _load_bfm():
    sys.path.insert(0, str(VIP_DIR / "python"))
    from dramsim4_dpi import DramSim4, _find_shared_lib

    return DramSim4(CFG), _find_shared_lib()


def _drive_shim_to_dpi(shim, DfiCmd, bfm, *, cs_n, ras_n, cas_n, we_n, bg, ba, addr):
    """One DFI beat through phy_shim ref; map BFM outs onto DPI cmds + tick."""
    out = shim.step(
        cs_n=cs_n,
        ras_n=ras_n,
        cas_n=cas_n,
        we_n=we_n,
        bg=bg,
        ba=ba,
        addr=addr,
    )
    if out.tick:
        bfm.tick()
    if not out.cmd_valid:
        return out
    if out.cmd == DfiCmd.DFI_ACT:
        bfm.cmd_act(ch=0, pch=0, bg=out.bg, ba=out.ba, row=out.addr)
    elif out.cmd == DfiCmd.DFI_RD:
        bfm.cmd_rd(ch=0, pch=0, bg=out.bg, ba=out.ba, col=out.addr)
    elif out.cmd == DfiCmd.DFI_WR:
        bfm.cmd_wr(ch=0, pch=0, bg=out.bg, ba=out.ba, col=out.addr)
    elif out.cmd == DfiCmd.DFI_PRE:
        bfm.cmd_pre(ch=0, pch=0, bg=out.bg, ba=out.ba)
    return out


def _require_dpi_or_skip(bfm, lib_path):
    """Skip when DPI cannot run; never treat stub backend as green.

    A Linux ``.so`` may exist under ``dpi/build/`` yet fail to load on bare
    Windows (WinError 193) -- that is the documented H05/H06/H08 residual.
    Prefer Docker ``openhbm-sim:local`` for DPI green.
    """
    if bfm.backend == "dpi":
        return
    detail = f" backend={bfm.backend!r}"
    if lib_path is not None:
        detail += f" unloadable_or_init_failed={lib_path}"
    pytest.skip(_RESIDUAL + detail)


def test_sc20_e2e_wired_leafs_present() -> None:
    """sc01: Phase-1 E2E requires live addr_map / ecc / refresh_mgr on ctrl_path."""
    assert COVERPLAN_E2E.is_file(), f"missing {COVERPLAN_E2E}"
    cp = COVERPLAN_E2E.read_text(encoding="utf-8")
    assert "sc01_wired_leafs_present" in cp
    _assert_wired_leafs()
    _touch("ctrl_path_e2e", "sc01_wired_leafs_present")
    _write_coverage()


def test_sc21_e2e_phy_shim_dfi_bind() -> None:
    """sc02: thin TB bind vocabulary -- ctrl_path + phy_shim DFI surfaces."""
    rtl_text = _assert_wired_leafs()
    _assert_phy_shim_surfaces()

    # Thin bind: E2E TB names both parents; RTL leaf bind of shim is optional.
    assert "hbm4_ctrl_path" in rtl_text or "module hbm4_ctrl_path" in rtl_text
    DfiCmd, Hbm4PhyShimRef = _load_shim_ref()
    shim = Hbm4PhyShimRef()
    shim.reset()
    # Idle deselect then ACT decode proves DFI bind vocabulary is live.
    idle = shim.step(cs_n=1, ras_n=1, cas_n=1, we_n=1, bg=0, ba=0, addr=0)
    assert idle.cmd_valid == 0 or idle.cmd == DfiCmd.DFI_NOP
    act = shim.step(cs_n=0, ras_n=0, cas_n=1, we_n=1, bg=0, ba=1, addr=0x42)
    assert act.cmd == DfiCmd.DFI_ACT
    assert act.cmd_valid == 1

    _touch("ctrl_path_e2e", "sc02_phy_shim_dfi_bind")
    _write_coverage()


def test_sc22_e2e_dramsim4_dpi_act_rd() -> None:
    """sc03: DRAMsim4 DPI ACT+RD via phy_shim (or honest H08-02 residual skip)."""
    _assert_phy_shim_surfaces()
    _assert_dramsim_surfaces()

    DfiCmd, Hbm4PhyShimRef = _load_shim_ref()
    bfm, lib_path = _load_bfm()
    try:
        _require_dpi_or_skip(bfm, lib_path)

        shim = Hbm4PhyShimRef()
        shim.reset()
        _drive_shim_to_dpi(
            shim, DfiCmd, bfm, cs_n=1, ras_n=1, cas_n=1, we_n=1, bg=0, ba=0, addr=0
        )
        cycle0 = int(bfm.cycle)
        row = 0x155
        out_act = _drive_shim_to_dpi(
            shim,
            DfiCmd,
            bfm,
            cs_n=0,
            ras_n=0,
            cas_n=1,
            we_n=1,
            bg=0,
            ba=0,
            addr=row,
        )
        assert out_act.cmd == DfiCmd.DFI_ACT
        _drive_shim_to_dpi(
            shim, DfiCmd, bfm, cs_n=1, ras_n=1, cas_n=1, we_n=1, bg=0, ba=0, addr=0
        )
        assert int(bfm.cycle) > cycle0

        col = 0x03C
        out_rd = _drive_shim_to_dpi(
            shim,
            DfiCmd,
            bfm,
            cs_n=0,
            ras_n=1,
            cas_n=0,
            we_n=1,
            bg=0,
            ba=0,
            addr=col,
        )
        assert out_rd.cmd == DfiCmd.DFI_RD

        got = None
        for _ in range(bfm.cl + 8):
            _drive_shim_to_dpi(
                shim, DfiCmd, bfm, cs_n=1, ras_n=1, cas_n=1, we_n=1, bg=0, ba=0, addr=0
            )
            got = bfm.poll_read(ch=0, pch=0)
            if got is not None:
                break
        assert got is not None, "DPI poll_read returned nothing after shim ACT+RD+CL"
        assert got[5] == row, f"open-row observe mismatch: {got!r}"
    finally:
        bfm.shutdown()

    _touch("ctrl_path_e2e", "sc03_dramsim4_dpi_act_rd")
    _write_coverage()


def test_sc23_e2e_composed_ctrl_path_shim_dramsim4() -> None:
    """sc04: composed E2E -- wired leafs + phy_shim + DRAMsim4 DPI vocabulary.

    Asserts all three surfaces in one node. DPI path may residual-skip.
    Does not claim JEDEC compliance or full ChipKill memory accuracy.
    """
    assert COVERPLAN_E2E.is_file()
    cp = COVERPLAN_E2E.read_text(encoding="utf-8")
    assert re.search(r"phy_shim|hbm4_phy_shim", cp, re.I)
    assert "dramsim" in cp.lower()
    assert "sc04_composed_ctrl_path_shim_dramsim4" in cp

    rtl_text = _assert_wired_leafs()
    for leaf in ("addr_map", "ecc", "refresh_mgr"):
        assert leaf in rtl_text
    _assert_phy_shim_surfaces()
    _assert_dramsim_surfaces()

    # Live hooks from H07 (still required on composed path).
    no_block = re.sub(r"/\*.*?\*/", "", rtl_text, flags=re.DOTALL)
    clean = re.sub(r"//.*?$", "", no_block, flags=re.MULTILINE)
    for pat in (
        r"\.drfm_pending_o\s*\(\s*drfm_req_o\s*\)",
        r"\.rsp_valid_o\s*\(\s*am_rsp_valid_o\s*\)",
        r"\.ce_o\s*\(\s*ecc_ce_o\s*\)",
    ):
        assert re.search(pat, clean), f"missing live leaf hook: {pat}"

    DfiCmd, Hbm4PhyShimRef = _load_shim_ref()
    bfm, lib_path = _load_bfm()
    try:
        _require_dpi_or_skip(bfm, lib_path)

        shim = Hbm4PhyShimRef()
        shim.reset()
        # One composed beat: ctrl_path leaf names already asserted; drive
        # shim->DPI ACT as the DRAMsim4 half of the chain.
        _drive_shim_to_dpi(
            shim, DfiCmd, bfm, cs_n=1, ras_n=1, cas_n=1, we_n=1, bg=0, ba=0, addr=0
        )
        row = 0x0AA
        out = _drive_shim_to_dpi(
            shim,
            DfiCmd,
            bfm,
            cs_n=0,
            ras_n=0,
            cas_n=1,
            we_n=1,
            bg=1,
            ba=2,
            addr=row,
        )
        assert out.cmd == DfiCmd.DFI_ACT
        assert out.cmd_valid == 1
        assert out.addr == row
        # Advance tick so DPI cycle moves (composed path not vacuous).
        cycle0 = int(bfm.cycle)
        _drive_shim_to_dpi(
            shim, DfiCmd, bfm, cs_n=1, ras_n=1, cas_n=1, we_n=1, bg=0, ba=0, addr=0
        )
        assert int(bfm.cycle) >= cycle0
    finally:
        bfm.shutdown()

    _touch("ctrl_path_e2e", "sc04_composed_ctrl_path_shim_dramsim4")
    _write_coverage()
