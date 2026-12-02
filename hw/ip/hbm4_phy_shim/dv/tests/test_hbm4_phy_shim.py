# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Cocotb RTL lockstep for hbm4_phy_shim (TICKET-H06-03).

Requires Verilator + cocotb via ``make -C hw/ip/hbm4_phy_shim/dv sim`` or
``make sim TOP=hbm4_phy_shim``. Hosts without those tools: run
``test_hbm4_phy_shim_decode.py`` (pytest). Full ctrl+DPI E2E is H06-04.
"""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

cocotb = pytest.importorskip("cocotb")
from cocotb.clock import Clock  # noqa: E402
from cocotb.triggers import RisingEdge, Timer  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "env"))
from hbm4_phy_shim_ref import DfiCmd, Hbm4PhyShimRef  # noqa: E402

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
    out = Path(__file__).resolve().parents[1] / "coverage.xml"
    ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)


async def _reset(dut) -> None:
    dut.rst_ni.value = 0
    dut.dfi_address_i.value = 0
    dut.dfi_ras_n_i.value = 1
    dut.dfi_cas_n_i.value = 1
    dut.dfi_we_n_i.value = 1
    dut.dfi_cs_n_i.value = 1
    dut.dfi_bank_group_i.value = 0
    dut.dfi_bank_i.value = 0
    dut.dfi_cke_i.value = 1
    dut.dfi_reset_n_i.value = 1
    dut.dfi_wrdata_i.value = 0
    dut.dfi_wrdata_mask_i.value = 0
    dut.dfi_wrdata_en_i.value = 0
    dut.dfi_rddata_en_i.value = 0
    dut.dfi_ctrlupd_req_i.value = 0
    dut.dfi_phyupd_ack_i.value = 0
    dut.dfi_lp_ctrl_req_i.value = 0
    dut.dfi_lp_ctrl_wakeup_i.value = 0
    dut.dfi_lp_data_req_i.value = 0
    await Timer(20, units="ns")
    await RisingEdge(dut.clk_i)
    dut.rst_ni.value = 1
    await RisingEdge(dut.clk_i)


async def _drive_ca(
    dut,
    m: Hbm4PhyShimRef,
    *,
    cs_n: int,
    ras_n: int,
    cas_n: int,
    we_n: int,
    bg: int = 0,
    ba: int = 0,
    addr: int = 0,
) -> None:
    dut.dfi_cs_n_i.value = cs_n
    dut.dfi_ras_n_i.value = ras_n
    dut.dfi_cas_n_i.value = cas_n
    dut.dfi_we_n_i.value = we_n
    dut.dfi_bank_group_i.value = bg
    dut.dfi_bank_i.value = ba
    dut.dfi_address_i.value = addr
    await RisingEdge(dut.clk_i)
    await Timer(1, unit="ps")
    g = m.step(
        cs_n=cs_n,
        ras_n=ras_n,
        cas_n=cas_n,
        we_n=we_n,
        bg=bg,
        ba=ba,
        addr=addr,
    )
    assert int(dut.bfm_cmd_o.value) == int(g.cmd), (
        f"cmd rtl={int(dut.bfm_cmd_o.value):#05b} m={int(g.cmd):#05b}"
    )
    assert int(dut.bfm_cmd_valid_o.value) == int(g.cmd_valid)
    assert int(dut.bfm_bg_o.value) == g.bg
    assert int(dut.bfm_ba_o.value) == g.ba
    assert int(dut.bfm_addr_o.value) == g.addr


@cocotb.test()
async def test_sc01_act_decode(dut) -> None:
    cocotb.start_soon(Clock(dut.clk_i, 10, units="ns").start())
    m = Hbm4PhyShimRef()
    await _reset(dut)
    m.reset()
    await _drive_ca(
        dut, m, cs_n=0, ras_n=0, cas_n=1, we_n=1, bg=1, ba=2, addr=0x155
    )
    assert int(dut.bfm_cmd_o.value) == int(DfiCmd.DFI_ACT)
    _touch("decode", "act")
    _write_coverage()


@cocotb.test()
async def test_sc02_rd_decode(dut) -> None:
    cocotb.start_soon(Clock(dut.clk_i, 10, units="ns").start())
    m = Hbm4PhyShimRef()
    await _reset(dut)
    m.reset()
    await _drive_ca(
        dut, m, cs_n=0, ras_n=1, cas_n=0, we_n=1, bg=0, ba=1, addr=0x03C
    )
    assert int(dut.bfm_cmd_o.value) == int(DfiCmd.DFI_RD)
    _touch("decode", "rd")
    _write_coverage()


@cocotb.test()
async def test_sc03_pre_decode(dut) -> None:
    cocotb.start_soon(Clock(dut.clk_i, 10, units="ns").start())
    m = Hbm4PhyShimRef()
    await _reset(dut)
    m.reset()
    await _drive_ca(
        dut, m, cs_n=0, ras_n=0, cas_n=1, we_n=0, bg=3, ba=0, addr=0x001
    )
    assert int(dut.bfm_cmd_o.value) == int(DfiCmd.DFI_PRE)
    _touch("decode", "pre")
    _write_coverage()


@cocotb.test()
async def test_sc04_reset_idle_bfm(dut) -> None:
    cocotb.start_soon(Clock(dut.clk_i, 10, units="ns").start())
    await _reset(dut)
    assert int(dut.bfm_cmd_o.value) == int(DfiCmd.DFI_NOP)
    assert int(dut.bfm_cmd_valid_o.value) == 0
    assert int(dut.bfm_tick_o.value) == 0
    _touch("reset", "idle_nop")
    _write_coverage()
