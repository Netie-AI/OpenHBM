# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Directed DRAMsim4 DPI smoke under hbm4_ctrl DV (TICKET-H05-04).

Exercises the H05-03 shared-lib / DPI bridge from a pytest-importable node
bound to the controller testbench context narrative. Command vocabulary
mirrors the frozen DFI ACT/RD path in ``hbm4_ctrl_dfi_pkg`` /
``dfi_boundary_contract.md`` (``dfi_ras_n_o`` / ``dfi_cas_n_o`` /
``dfi_address_o`` / bank selects).

Ctrl <-> phy_shim <-> DPI bridge smoke lives under
``hw/ip/hbm4_phy_shim/dv/tests/`` (TICKET-H06-04); this node remains the
ctrl-side DPI peer check.

Pass path is the real DPI backend only. Missing shared lib -> honest
``pytest.skip`` residual (host C++ toolchain / ``make -C hw/vip/dramsim4/dpi``;
``make sim TOP=hbm4_ctrl`` may also be host-blocked per H02-04). Stub must
never count as the claimed DPI pass.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[5]
DPI_DIR = REPO_ROOT / "hw" / "vip" / "dramsim4" / "dpi"
VIP_DIR = REPO_ROOT / "hw" / "vip" / "dramsim4"
CFG = VIP_DIR / "cfg" / "hbm4_8gbps.ini"
PY_WRAP = VIP_DIR / "python" / "dramsim4_dpi.py"
SURFACE_CHECK = REPO_ROOT / "util" / "lint" / "check_dramsim4_dpi_surface.py"

_RESIDUAL = (
    "RESIDUAL TICKET-H05-04: libdramsim4_dpi not loadable "
    "(shared_lib_linked=0; no g++/clang++ on PATH). "
    "Build: make -C hw/vip/dramsim4/dpi. "
    "make sim TOP=hbm4_ctrl remains host-tool residual (same pattern as H02-04). "
    "Follow-up: install a C++ toolchain, build the shared lib, re-run this "
    "node; H05-05 wires the epic Mode B surface."
)


def _assert_dpi_surface_present() -> None:
    """Non-vacuous: H05-03 sources + surface checker must be in tree."""
    for path in (
        DPI_DIR / "dramsim4_dpi.cc",
        DPI_DIR / "dramsim4_dpi.h",
        DPI_DIR / "Makefile",
        PY_WRAP,
        CFG,
        SURFACE_CHECK,
    ):
        assert path.is_file(), f"missing DPI surface file: {path}"

    proc = subprocess.run(
        [sys.executable, str(SURFACE_CHECK)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    out = (proc.stdout or "") + (proc.stderr or "")
    assert proc.returncode == 0, (
        f"check_dramsim4_dpi_surface.py failed rc={proc.returncode}: {out}"
    )
    # H06 shipped ``hbm4_phy_shim``; presence is required for bridge smoke
    # (test_sc10_*), not banned here. Do not reintroduce anti-presence.


def _load_bfm():
    sys.path.insert(0, str(VIP_DIR / "python"))
    from dramsim4_dpi import DramSim4, _find_shared_lib

    return DramSim4(CFG), _find_shared_lib()


def test_sc40_dramsim4_dpi_tick() -> None:
    """sc40: tick + ACT (+ RD observe) on real DPI backend; skip if lib absent."""
    _assert_dpi_surface_present()

    bfm, lib_path = _load_bfm()
    try:
        if bfm.backend != "dpi":
            if lib_path is not None:
                pytest.fail(
                    f"shared lib present at {lib_path} but backend="
                    f"{bfm.backend!r}; stub must not be the claimed DPI pass path"
                )
            pytest.skip(_RESIDUAL)

        # Clock peer of ctrl dfi_clk / mem domain: one BFM tCK.
        cycle0 = int(bfm.cycle)
        bfm.tick()
        cycle1 = int(bfm.cycle)
        assert cycle1 > cycle0, (
            f"DPI tick did not advance cycle ({cycle0} -> {cycle1})"
        )

        # ACT: ctrl encodes onto dfi_ras_n_o + address/bank; BFM cmd_act is peer.
        row = 0x1234
        bfm.cmd_act(ch=0, pch=0, bg=0, ba=0, row=row)
        bfm.tick()

        # RD: ctrl would drive dfi_cas_n_o + col; observe CL-scheduled return.
        bfm.cmd_rd(ch=0, pch=0, bg=0, ba=0, col=0)
        got = None
        for _ in range(bfm.cl + 4):
            bfm.tick()
            got = bfm.poll_read(ch=0, pch=0)
            if got is not None:
                break
        assert got is not None, "DPI poll_read returned nothing after ACT+RD+CL"
        assert got[0] == 0 and got[1] == 0
        assert got[5] == row, f"open-row observe mismatch: {got!r}"
    finally:
        bfm.shutdown()
