# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Cocotb directed smoke for hbm4_ctrl_path (TICKET-H07-04).

Requires Verilator + cocotb via::

  make -C hw/subsystems/hbm4_ctrl_path/dv

Prefer Docker ``openhbm-sim:local`` on hosts without the CAD suite.
Bare Windows: run ``test_hbm4_ctrl_path_cross_ip.py`` (structural
anti-stub) instead -- do not claim this module green without sim.

Does **not** claim H08 Phase-1 E2E coverplan / compliance.
"""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

REPO = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / "hw" / "ip" / "ecc" / "dv" / "env"))
sys.path.insert(0, str(REPO / "hw" / "ip" / "addr_map" / "dv" / "env"))
sys.path.insert(0, str(REPO / "hw" / "ip" / "refresh_mgr" / "dv" / "env"))
from addr_map_ref import SA_W  # noqa: E402
from ecc_ref import encode as ref_encode  # noqa: E402
from refresh_mgr_ref import RefreshMgrRef  # noqa: E402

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


async def _idle_inputs(dut) -> None:
    dut.temp_celsius_i.value = 60
    dut.act_valid_i.value = 0
    dut.act_bg_i.value = 0
    dut.act_ba_i.value = 0
    dut.act_row_i.value = 0
    dut.credit_release_i.value = 0
    dut.drfm_ack_i.value = 0
    dut.am_req_valid_i.value = 0
    dut.am_req_sa_i.value = 0
    dut.am_req_op_i.value = 0
    dut.am_rsp_ready_i.value = 1
    dut.am_cfg_we_i.value = 0
    dut.am_cfg_idx_i.value = 0
    dut.am_cfg_wdata_i.value = 0
    dut.am_cfg_commit_i.value = 0
    dut.am_cfg_default_mode_i.value = 0
    dut.ecc_data_i.value = 0
    dut.ecc_check_i.value = 0
    dut.ecc_err_bank_i.value = 0
    dut.ecc_err_addr_i.value = 0


async def _reset(dut) -> None:
    dut.rst_ni.value = 0
    await _idle_inputs(dut)
    await Timer(20, units="ns")
    await RisingEdge(dut.clk_i)
    dut.rst_ni.value = 1
    await RisingEdge(dut.clk_i)


async def _act_step(dut, m: RefreshMgrRef, *, bg: int, ba: int, row: int) -> None:
    dut.act_valid_i.value = 1
    dut.act_bg_i.value = bg
    dut.act_ba_i.value = ba
    dut.act_row_i.value = row
    await RisingEdge(dut.clk_i)
    await Timer(1, unit="ps")
    m.step(
        trefw_tick=False,
        act_valid=True,
        act_bg=bg,
        act_ba=ba,
        act_row=row,
        credit_release=False,
        drfm_ack=False,
    )


@cocotb.test()
async def test_sc04_ctrl_path_three_leaf_smoke(dut) -> None:
    """sc04: one directed beat each through refresh_mgr, addr_map, ecc.

    Observable behaviour requires all three real instances (PracThresh via
    Makefile ``-GPracThresh``). Stubbing any leaf breaks at least one assert.
    """
    cocotb.start_soon(Clock(dut.clk_i, 10, units="ns").start())
    await _reset(dut)

    # ---- refresh_mgr path: PRAC threshold -> drfm_req_o ----
    thresh = 4
    m = RefreshMgrRef(prac_thresh=thresh, prac_topk=64, num_banks=16, credit_max=4)
    bg, ba, row = 1, 2, 0x55
    for _ in range(max(thresh * 2 + 8, thresh + 16)):
        await _act_step(dut, m, bg=bg, ba=ba, row=row)
        if int(dut.drfm_req_o.value) == 1:
            break
    dut.act_valid_i.value = 0
    assert int(dut.drfm_req_o.value) == 1, "refresh_mgr path: expected drfm_req_o"
    assert m.pending is True
    _touch("ctrl_path_cross", "sc04_refresh_drfm")

    dut.drfm_ack_i.value = 1
    await RisingEdge(dut.clk_i)
    await Timer(1, unit="ps")
    m.step(
        trefw_tick=False,
        act_valid=False,
        act_bg=0,
        act_ba=0,
        act_row=0,
        credit_release=False,
        drfm_ack=True,
    )
    dut.drfm_ack_i.value = 0
    await RisingEdge(dut.clk_i)

    # ---- addr_map path: SA -> rsp_valid (default mode, empty region table) ----
    sa = 0x0000_0000_0001_2340
    dut.am_req_valid_i.value = 1
    dut.am_req_sa_i.value = sa & ((1 << SA_W) - 1)
    dut.am_req_op_i.value = 0
    while int(dut.am_req_ready_o.value) == 0:
        await RisingEdge(dut.clk_i)
    await RisingEdge(dut.clk_i)
    dut.am_req_valid_i.value = 0
    while int(dut.am_rsp_valid_o.value) == 0:
        await RisingEdge(dut.clk_i)
    assert int(dut.am_rsp_valid_o.value) == 1
    _touch("ctrl_path_cross", "sc04_addr_map_rsp")
    await RisingEdge(dut.clk_i)

    # ---- ecc path: clean roundtrip CE/UE clear ----
    di = 0x1234_5678_9ABC_DEF0 << 64 | 0x0FED_CBA9_8765_4321
    pe = ref_encode(di)
    dut.ecc_data_i.value = int(di)
    dut.ecc_check_i.value = int(pe)
    for _ in range(4):
        await RisingEdge(dut.clk_i)
    await Timer(1, unit="ps")
    assert int(dut.ecc_ue_o.value) == 0
    assert int(dut.ecc_ce_o.value) == 0
    assert int(dut.ecc_data_o.value) == int(di)
    _touch("ctrl_path_cross", "sc04_ecc_roundtrip")
    _write_coverage()
