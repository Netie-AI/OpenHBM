# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Directed ctrl <-> phy_shim <-> DRAMsim4 DPI bridge smoke (TICKET-H06-04).

Names all three surfaces without H07 leaf wiring:

1. **ctrl** -- frozen DFI pin vocabulary from ``hbm4_ctrl_dfi_pkg`` /
   ``dfi_boundary_contract.md`` (ACT/RD CA encoding).
2. **phy_shim** -- Python golden mirroring ``rtl/hbm4_phy_shim.sv`` decode
   (DFI in -> BFM cmd/tick out). Not a stub-as-DPI claim.
3. **DRAMsim4 DPI** -- ctypes ``libdramsim4_dpi`` tick/ACT/RD when the
   shared library loads.

If the shared lib cannot load on the host (``shared_lib_linked=0``, no
g++/clang++), surface asserts still run, then ``pytest.skip`` with an
explicit H06-04 residual. Stub backend is never the claimed pass path.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[5]
SHIM_RTL = REPO_ROOT / "hw" / "ip" / "hbm4_phy_shim" / "rtl" / "hbm4_phy_shim.sv"
CTRL_DFI_PKG = REPO_ROOT / "hw" / "ip" / "hbm4_ctrl" / "rtl" / "hbm4_ctrl_dfi_pkg.sv"
CTRL_DFI_DOC = REPO_ROOT / "hw" / "ip" / "hbm4_ctrl" / "doc" / "dfi_boundary_contract.md"
DPI_DIR = REPO_ROOT / "hw" / "vip" / "dramsim4" / "dpi"
VIP_DIR = REPO_ROOT / "hw" / "vip" / "dramsim4"
CFG = VIP_DIR / "cfg" / "hbm4_8gbps.ini"
PY_WRAP = VIP_DIR / "python" / "dramsim4_dpi.py"
SHIM_ENV = Path(__file__).resolve().parents[1] / "env"

_RESIDUAL = (
    "TICKET-H06-04 residual: libdramsim4_dpi not loadable "
    "(shared_lib_linked=0; no g++/clang++ on PATH). "
    "Build: make -C hw/vip/dramsim4/dpi. "
    "Surfaces (ctrl DFI pkg, phy_shim RTL, DPI sources) asserted present. "
    "Stub backend is not the claimed DPI pass path. "
    "Follow-up: install a C++ toolchain, build the shared lib, re-run "
    "test_sc10_ctrl_shim_dramsim4_bridge."
)


def _assert_bridge_surfaces() -> None:
    """Non-vacuous: ctrl + phy_shim + DPI sources must be in tree."""
    for path in (
        CTRL_DFI_PKG,
        CTRL_DFI_DOC,
        SHIM_RTL,
        DPI_DIR / "dramsim4_dpi.cc",
        DPI_DIR / "dramsim4_dpi.h",
        DPI_DIR / "Makefile",
        PY_WRAP,
        CFG,
    ):
        assert path.is_file(), f"missing bridge surface: {path}"

    rtl = SHIM_RTL.read_text(encoding="utf-8")
    assert "module hbm4_phy_shim" in rtl
    assert "bfm_cmd_o" in rtl and "bfm_tick_o" in rtl

    pkg = CTRL_DFI_PKG.read_text(encoding="utf-8")
    assert "DFI_ACT" in pkg and "dfi_cmd_e" in pkg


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
    # ch/pch default 0 -- single-channel YAGNI (RTL comment; no H07 multi-ch).
    if out.cmd == DfiCmd.DFI_ACT:
        bfm.cmd_act(ch=0, pch=0, bg=out.bg, ba=out.ba, row=out.addr)
    elif out.cmd == DfiCmd.DFI_RD:
        bfm.cmd_rd(ch=0, pch=0, bg=out.bg, ba=out.ba, col=out.addr)
    elif out.cmd == DfiCmd.DFI_WR:
        bfm.cmd_wr(ch=0, pch=0, bg=out.bg, ba=out.ba, col=out.addr)
    elif out.cmd == DfiCmd.DFI_PRE:
        bfm.cmd_pre(ch=0, pch=0, bg=out.bg, ba=out.ba)
    return out


def test_sc10_ctrl_shim_dramsim4_bridge() -> None:
    """sc10: ctrl DFI CA -> phy_shim decode -> DPI tick/ACT/RD (or honest skip)."""
    _assert_bridge_surfaces()

    DfiCmd, Hbm4PhyShimRef = _load_shim_ref()
    bfm, lib_path = _load_bfm()
    try:
        if bfm.backend != "dpi":
            if lib_path is not None:
                pytest.fail(
                    f"shared lib present at {lib_path} but backend="
                    f"{bfm.backend!r}; stub must not be the claimed DPI pass path"
                )
            pytest.skip(_RESIDUAL)

        shim = Hbm4PhyShimRef()
        shim.reset()

        # Deselect idle beat (ctrl would hold cs_n high).
        _drive_shim_to_dpi(
            shim, DfiCmd, bfm, cs_n=1, ras_n=1, cas_n=1, we_n=1, bg=0, ba=0, addr=0
        )

        cycle0 = int(bfm.cycle)
        # ACT: ctrl DFI {ras,cas,we}=011, cs_n=0 (pkg / contract freeze).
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
        assert out_act.cmd_valid == 1
        assert out_act.addr == row

        # Advance one more tick opportunity (shim tick on every cke/reset_n beat).
        _drive_shim_to_dpi(
            shim, DfiCmd, bfm, cs_n=1, ras_n=1, cas_n=1, we_n=1, bg=0, ba=0, addr=0
        )
        assert int(bfm.cycle) > cycle0, "DPI cycle did not advance via shim tick path"

        # RD: ctrl {ras,cas,we}=101.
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
        assert out_rd.cmd_valid == 1

        got = None
        for _ in range(bfm.cl + 8):
            _drive_shim_to_dpi(
                shim, DfiCmd, bfm, cs_n=1, ras_n=1, cas_n=1, we_n=1, bg=0, ba=0, addr=0
            )
            got = bfm.poll_read(ch=0, pch=0)
            if got is not None:
                break
        assert got is not None, "DPI poll_read returned nothing after shim ACT+RD+CL"
        assert got[0] == 0 and got[1] == 0
        assert got[5] == row, f"open-row observe mismatch after shim path: {got!r}"
    finally:
        bfm.shutdown()
