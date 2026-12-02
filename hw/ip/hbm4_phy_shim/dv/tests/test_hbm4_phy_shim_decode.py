# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Directed pytest: DFI CA -> BFM cmd decode (TICKET-H06-03).

Runnable without Verilator / GNU make. Locks the Python golden that mirrors
``rtl/hbm4_phy_shim.sv`` decode. RTL lockstep lives in
``test_hbm4_phy_shim.py`` (cocotb); host residual for that path is H06-04 /
``make sim TOP=hbm4_phy_shim``.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "env"))
from hbm4_phy_shim_ref import DfiCmd, Hbm4PhyShimRef, decode_dfi_cmd


def test_sc01_act_decode() -> None:
    """sc01: chip-select + {ras,cas,we}=011 -> ACT on next BFM beat."""
    # Combinational table (pkg comments / RTL g_cmd_decode).
    assert decode_dfi_cmd(cs_n=0, ras_n=0, cas_n=1, we_n=1) == DfiCmd.DFI_ACT
    assert decode_dfi_cmd(cs_n=1, ras_n=0, cas_n=1, we_n=1) == DfiCmd.DFI_NOP

    m = Hbm4PhyShimRef()
    m.reset()
    out = m.step(cs_n=0, ras_n=0, cas_n=1, we_n=1, bg=1, ba=2, addr=0x155)
    assert out.cmd == DfiCmd.DFI_ACT
    assert out.cmd_valid == 1
    assert out.bg == 1 and out.ba == 2 and out.addr == 0x155
    assert out.tick == 1


def test_sc02_rd_decode() -> None:
    """sc02: {ras,cas,we}=101 -> RD; deselect stays NOP."""
    assert decode_dfi_cmd(cs_n=0, ras_n=1, cas_n=0, we_n=1) == DfiCmd.DFI_RD

    m = Hbm4PhyShimRef()
    m.reset()
    out = m.step(cs_n=0, ras_n=1, cas_n=0, we_n=1, bg=0, ba=1, addr=0x03C)
    assert out.cmd == DfiCmd.DFI_RD
    assert out.cmd_valid == 1
    assert out.ba == 1 and out.addr == 0x03C


def test_sc03_pre_decode() -> None:
    """sc03: {ras,cas,we}=010 -> PRE."""
    assert decode_dfi_cmd(cs_n=0, ras_n=0, cas_n=1, we_n=0) == DfiCmd.DFI_PRE

    m = Hbm4PhyShimRef()
    m.reset()
    out = m.step(cs_n=0, ras_n=0, cas_n=1, we_n=0, bg=3, ba=0, addr=0x001)
    assert out.cmd == DfiCmd.DFI_PRE
    assert out.cmd_valid == 1
    assert out.bg == 3


def test_sc04_reset_idle_bfm() -> None:
    """sc04: after reset, BFM surface is idle/NOP (formal twin)."""
    m = Hbm4PhyShimRef()
    m.reset()
    assert m.out.cmd == DfiCmd.DFI_NOP
    assert m.out.cmd_valid == 0
    assert m.out.tick == 0
    # One deselect beat still leaves valid low.
    out = m.step(cs_n=1, ras_n=1, cas_n=1, we_n=1)
    assert out.cmd == DfiCmd.DFI_NOP
    assert out.cmd_valid == 0
