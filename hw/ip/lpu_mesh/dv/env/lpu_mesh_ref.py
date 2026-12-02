# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Directed golden for LPU mesh MVP edge path (H10-04).

Models soft-cmd -> EDGE_TILE stub -> Port-1 AXI valids without claiming
full FSM lockstep or RedMulE fabric. Enough to scoreboard that traffic
reaches the edge via the mesh top, not a TB-only Port-1 poke.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SoftCmd:
    tile: int
    we: bool
    addr: int
    wdata: int = 0
    qos: int = 0
    axi_id: int = 0


@dataclass
class EdgeAxiSnapshot:
    """Port-1 edge master bundle after one soft cmd is accepted on EDGE_TILE."""

    awvalid: bool = False
    arvalid: bool = False
    awaddr: int = 0
    araddr: int = 0
    awqos: int = 0
    arqos: int = 0
    awid: int = 0
    arid: int = 0
    wvalid: bool = False
    wdata: int = 0


class LpuMeshRef:
    """YAGNI mesh edge mux: only EDGE_TILE drives Port-1; others stall."""

    def __init__(self, n_tile: int = 2, edge_tile: int = 0) -> None:
        if n_tile < 2:
            raise ValueError("MVP mesh requires N_TILE >= 2")
        if not (0 <= edge_tile < n_tile):
            raise ValueError("EDGE_TILE must be in [0, N_TILE)")
        self.n_tile = n_tile
        self.edge_tile = edge_tile

    def drive_soft_cmd(self, cmd: SoftCmd) -> EdgeAxiSnapshot:
        """Accept one soft cmd; non-edge tiles never assert edge AXI valids."""
        if not (0 <= cmd.tile < self.n_tile):
            raise ValueError(f"tile {cmd.tile} out of range")
        snap = EdgeAxiSnapshot()
        if cmd.tile != self.edge_tile:
            # F8: stall path -- soft cmd may be held by stub, but edge mux
            # does not forward non-edge AXI (ready forced low in RTL).
            return snap
        if cmd.we:
            snap.awvalid = True
            snap.wvalid = True
            snap.awaddr = cmd.addr
            snap.awqos = cmd.qos & 0xF
            snap.awid = cmd.axi_id
            snap.wdata = cmd.wdata
        else:
            snap.arvalid = True
            snap.araddr = cmd.addr
            snap.arqos = cmd.qos & 0xF
            snap.arid = cmd.axi_id
        return snap
