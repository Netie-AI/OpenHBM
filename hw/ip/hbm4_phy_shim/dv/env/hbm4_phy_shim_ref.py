# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Pure-Python golden for hbm4_phy_shim DFI CA -> BFM cmd decode.

Mirrors ``rtl/hbm4_phy_shim.sv`` and ``hbm4_ctrl_dfi_pkg`` encodings.
Used by directed pytest (host without Verilator) and cocotb RTL lockstep.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class DfiCmd(IntEnum):
    """Matches hbm4_ctrl_dfi_pkg::dfi_cmd_e bit values."""

    DFI_NOP = 0b111
    DFI_ACT = 0b011
    DFI_RD = 0b101
    DFI_WR = 0b100
    DFI_PRE = 0b010
    DFI_REF = 0b001


# Packed {ras_n, cas_n, we_n} -> cmd (when cs_n==0).
_CA_TO_CMD: dict[int, DfiCmd] = {
    0b011: DfiCmd.DFI_ACT,
    0b101: DfiCmd.DFI_RD,
    0b100: DfiCmd.DFI_WR,
    0b010: DfiCmd.DFI_PRE,
    0b001: DfiCmd.DFI_REF,
    0b111: DfiCmd.DFI_NOP,
}


def decode_dfi_cmd(*, cs_n: int, ras_n: int, cas_n: int, we_n: int) -> DfiCmd:
    """Combinational decode matching RTL ``g_cmd_decode``."""
    if int(cs_n) & 1:
        return DfiCmd.DFI_NOP
    key = ((int(ras_n) & 1) << 2) | ((int(cas_n) & 1) << 1) | (int(we_n) & 1)
    return _CA_TO_CMD.get(key, DfiCmd.DFI_NOP)


@dataclass
class BfmOut:
    tick: int = 0
    cmd_valid: int = 0
    cmd: DfiCmd = DfiCmd.DFI_NOP
    bg: int = 0
    ba: int = 0
    addr: int = 0
    wrdata_valid: int = 0
    wrdata: int = 0
    wrdata_mask: int = 0


class Hbm4PhyShimRef:
    """One-cycle registered BFM surface (same timing as RTL ``g_bfm_reg``)."""

    def __init__(self) -> None:
        self.out = BfmOut()

    def reset(self) -> None:
        self.out = BfmOut()

    def step(
        self,
        *,
        cke: int = 1,
        reset_n: int = 1,
        cs_n: int = 1,
        ras_n: int = 1,
        cas_n: int = 1,
        we_n: int = 1,
        bg: int = 0,
        ba: int = 0,
        addr: int = 0,
        wrdata_en: int = 0,
        wrdata: int = 0,
        wrdata_mask: int = 0,
    ) -> BfmOut:
        cmd = decode_dfi_cmd(cs_n=cs_n, ras_n=ras_n, cas_n=cas_n, we_n=we_n)
        cmd_sel = 0 if (int(cs_n) & 1) else 1
        nxt = BfmOut(
            tick=1 if (int(cke) & int(reset_n) & 1) else 0,
            cmd=cmd,
            cmd_valid=1 if (cmd_sel and cmd != DfiCmd.DFI_NOP) else 0,
            bg=int(bg) & 0x3,
            ba=int(ba) & 0x3,
            addr=int(addr) & 0x3FF,
            wrdata_valid=1 if int(wrdata_en) else 0,
            wrdata=self.out.wrdata,
            wrdata_mask=self.out.wrdata_mask,
        )
        if int(wrdata_en):
            nxt.wrdata = int(wrdata) & ((1 << 128) - 1)
            nxt.wrdata_mask = int(wrdata_mask) & 0xFFFF
        self.out = nxt
        return self.out
