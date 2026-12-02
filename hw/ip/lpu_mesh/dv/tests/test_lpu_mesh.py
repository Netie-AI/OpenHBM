# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""TICKET-H10-04: mesh coverplan + scNN proving mesh->Port-1 via lpu_mesh_top.

Structural RTL/coverplan gates are always runnable on bare Windows without
Verilator. Directed ``LpuMeshRef`` proves soft-cmd on EDGE_TILE drives the
Port-1 edge AXI bundle; non-edge tiles do not (F8 stall). This is **not**
H09 TB-only Port-1 poke and does **not** claim RedMulE.

Prefer Docker ``openhbm-sim:local`` for full cocotb/Verilator when available
(see ``dv/README.md``). Do not treat coverplan_qos.txt as mesh proof.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[5]
MESH_ROOT = REPO_ROOT / "hw" / "ip" / "lpu_mesh"
MESH_TOP = MESH_ROOT / "rtl" / "lpu_mesh_top.sv"
STUB_SV = MESH_ROOT / "rtl" / "lpu_stub_master.sv"
COVERPLAN = MESH_ROOT / "dv" / "coverplan.txt"
THIS_TEST = Path(__file__).resolve()

# Import env golden without requiring package install.
_ENV = MESH_ROOT / "dv" / "env"
if str(_ENV) not in sys.path:
    sys.path.insert(0, str(_ENV))
from lpu_mesh_ref import LpuMeshRef, SoftCmd  # noqa: E402


def _read(path: Path) -> str:
    assert path.is_file(), f"missing {path}"
    return path.read_text(encoding="utf-8", errors="replace")


def _active_bins(coverplan_text: str) -> list[str]:
    return [
        ln.strip()
        for ln in coverplan_text.splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]


def _no_assert_true_statements(path: Path) -> None:
    """Fail if any test line is a bare ``assert True`` false-green."""
    for i, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        line = raw.strip()
        if line.startswith("#"):
            continue
        # Statement form only; do not match comments about the ban.
        if re.match(r"assert\s+True\b", line):
            raise AssertionError(f"assert True false-green at {path.name}:{i}")


def test_sc50_two_tile_elaborate() -> None:
    """sc50 / mesh.sc50_two_tile_elaborate: N_TILE>=2 generate + coverplan bin."""
    cp = _read(COVERPLAN)
    bins = _active_bins(cp)
    assert "mesh.sc50_two_tile_elaborate" in bins
    assert "mesh.sc51_tile_drives_port1" in bins
    # Honesty: H09 QoS bins are not mesh proof (active bins only).
    assert all(b.startswith("mesh.") for b in bins)
    assert not any(b.startswith("qos.") for b in bins)
    # Honesty banner must refuse RedMulE claim (comment), not invent a bin.
    assert "Do NOT claim RedMulE" in cp

    top = _read(MESH_TOP)
    stub = _read(STUB_SV)
    assert "module lpu_mesh_top" in top
    assert "module lpu_stub_master" in stub
    assert re.search(r"parameter\s+int\s+unsigned\s+N_TILE\s*=\s*2", top)
    assert re.search(r"for\s*\(.*begin\s*:\s*g_tile", top)
    assert "lpu_stub_master" in top
    # At least two tile instances via generate of N_TILE (default 2).
    n_m = re.search(r"N_TILE\s*=\s*(\d+)", top)
    assert n_m is not None and int(n_m.group(1)) >= 2

    _no_assert_true_statements(THIS_TEST)


def test_sc51_tile_drives_port1() -> None:
    """sc51 / mesh.sc51_tile_drives_port1: stub soft-cmd reaches Port-1 via mesh."""
    cp = _read(COVERPLAN)
    bins = _active_bins(cp)
    assert "mesh.sc51_tile_drives_port1" in bins

    top = _read(MESH_TOP)
    # Edge mux binds EDGE_TILE AXI toward Port-1 master bundle (not TB poke).
    assert "EDGE_TILE" in top
    assert "awvalid_o" in top and "arvalid_o" in top
    assert re.search(r"assign\s+awvalid_o\s*=\s*t_awvalid\[EDGE_TILE\]", top)
    assert re.search(r"assign\s+arvalid_o\s*=\s*t_arvalid\[EDGE_TILE\]", top)
    # F8: non-edge stalls (ready low) -- no silent overwrite between tiles.
    assert "g_stall" in top
    assert "t_awready[gi] = 1'b0" in top or "t_awready[gi]=1'b0" in top.replace(" ", "")
    # Port-1 attach honesty in comments / ports (lpu_* naming at ctrl boundary).
    assert "Port-1" in top or "lpu_" in top

    # Directed model: EDGE_TILE soft write/read exercises Port-1 edge.
    ref = LpuMeshRef(n_tile=2, edge_tile=0)
    wr = ref.drive_soft_cmd(
        SoftCmd(tile=0, we=True, addr=0x1000, wdata=0xDEAD, qos=1, axi_id=3)
    )
    assert wr.awvalid and wr.wvalid
    assert wr.awaddr == 0x1000 and wr.wdata == 0xDEAD
    assert wr.awqos == 1 and wr.awid == 3
    assert not wr.arvalid

    rd = ref.drive_soft_cmd(SoftCmd(tile=0, we=False, addr=0x2000, qos=2, axi_id=1))
    assert rd.arvalid and rd.araddr == 0x2000
    assert rd.arqos == 2 and rd.arid == 1
    assert not rd.awvalid

    # Non-edge tile does not drive Port-1 (mesh path, not TB Port-1 poke).
    stall = ref.drive_soft_cmd(SoftCmd(tile=1, we=True, addr=0x3000, wdata=1))
    assert not stall.awvalid and not stall.arvalid and not stall.wvalid

    _no_assert_true_statements(THIS_TEST)
