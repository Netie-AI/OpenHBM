#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Lint: EPIC-H10 Mode B surface -- LPU mesh MVP ready orchestrator.

Composes H10-01..04 file/surface gates into one exit code for
``make lint-docs`` and for hosts where GNU make / Verilator / linked DPI
is blocked.

Requires:
  - Mesh MVP contract gate green (``check_lpu_mesh_mvp_contract.py``)
  - Stub LPU master RTL under ``hw/ip/lpu_mesh/rtl/``
  - Mesh top / N>=2 generate evidence
  - Named H10 mesh coverplan + ``_scNN_`` / ``test_scNN_`` surface
  - ``check_compliance_claims.py`` still exits 0 (gate not weakened)

Does **not** require ``make sim`` / linked DPI. Does **not** require
ctrl leaf training/PMU 48/50 green. Does **not** start EPIC-H11 (PD).
Does **not** claim RedMulE / 16-tile fabric. Does **not** unlock
compliance claims.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
MESH = REPO_ROOT / "hw" / "ip" / "lpu_mesh"
RTL_DIR = MESH / "rtl"
STUB_SV = RTL_DIR / "lpu_stub_master.sv"
MESH_TOP = RTL_DIR / "lpu_mesh_top.sv"
COVERPLAN = MESH / "dv" / "coverplan.txt"
TESTS_DIR = MESH / "dv" / "tests"
MESH_CONTRACT_CHECK = REPO_ROOT / "util" / "lint" / "check_lpu_mesh_mvp_contract.py"
COMPLIANCE_CHECK = REPO_ROOT / "util" / "lint" / "check_compliance_claims.py"

SCENARIO_FN_RE = re.compile(
    r"^\s*(?:async\s+)?def\s+(test_sc\d+\w*|[\w]*_sc\d+\w*)\s*\(",
    re.MULTILINE,
)
MESH_SC_RE = re.compile(
    r"(?:mesh|tile|port1|port_1|lpu_mesh)",
    re.IGNORECASE,
)
N_TILE_RE = re.compile(
    r"parameter\s+int\s+unsigned\s+N_TILE\s*=\s*(\d+)",
)
GENERATE_TILE_RE = re.compile(
    r"for\s*\(.*begin\s*:\s*g_tile",
)


def _tag(msg: str) -> str:
    return f"[check_lpu_mesh_mvp_ready] {msg}"


def _rel(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def _strip_sv_comments(text: str) -> str:
    no_block = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    return re.sub(r"//.*?$", "", no_block, flags=re.MULTILINE)


def _run_checker(script: Path) -> str | None:
    if not script.is_file():
        return f"missing checker: {_rel(script)}"
    proc = subprocess.run(
        [sys.executable, str(script)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    out = ((proc.stdout or "") + (proc.stderr or "")).strip()
    if proc.returncode != 0:
        tail = "\n".join(out.splitlines()[-12:])
        return f"{script.name} exit {proc.returncode}:\n{tail}"
    return None


def _stub_master_ok() -> tuple[str | None, str | None]:
    if not STUB_SV.is_file():
        return None, f"missing stub LPU master RTL: {_rel(STUB_SV)}"
    text = _strip_sv_comments(
        STUB_SV.read_text(encoding="utf-8", errors="replace")
    )
    if not re.search(r"^\s*module\s+lpu_stub_master\b", text, re.MULTILINE):
        return None, f"{_rel(STUB_SV)}: missing module lpu_stub_master"
    return f"stub={_rel(STUB_SV)}", None


def _mesh_top_n2_ok() -> tuple[str | None, str | None]:
    if not MESH_TOP.is_file():
        return None, f"missing mesh top RTL: {_rel(MESH_TOP)}"
    raw = MESH_TOP.read_text(encoding="utf-8", errors="replace")
    text = _strip_sv_comments(raw)
    if not re.search(r"^\s*module\s+lpu_mesh_top\b", text, re.MULTILINE):
        return None, f"{_rel(MESH_TOP)}: missing module lpu_mesh_top"
    n_m = N_TILE_RE.search(text)
    if n_m is None:
        return None, f"{_rel(MESH_TOP)}: missing parameter N_TILE"
    n_tile = int(n_m.group(1))
    if n_tile < 2:
        return None, f"{_rel(MESH_TOP)}: N_TILE={n_tile} need >=2"
    if not GENERATE_TILE_RE.search(text):
        return None, f"{_rel(MESH_TOP)}: missing generate label g_tile"
    if "lpu_stub_master" not in text:
        return None, f"{_rel(MESH_TOP)}: must instantiate lpu_stub_master"
    return f"mesh_top={_rel(MESH_TOP)}(N_TILE={n_tile})", None


def _coverplan_ok() -> str | None:
    if not COVERPLAN.is_file():
        return f"missing named H10 mesh coverplan: {_rel(COVERPLAN)}"
    text = COVERPLAN.read_text(encoding="utf-8", errors="replace")
    bins = [
        ln.strip()
        for ln in text.splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    if not bins:
        return f"coverplan empty: {_rel(COVERPLAN)}"
    lower = text.lower()
    if "mesh" not in lower and "tile" not in lower and "port" not in lower:
        return f"{_rel(COVERPLAN)}: must name mesh / tile / port bins"
    if any(b.startswith("qos.") for b in bins):
        return (
            f"{_rel(COVERPLAN)}: H09 qos.* bins are not mesh proof "
            "(keep mesh.* only)"
        )
    return None


def _find_mesh_scnn() -> tuple[Path | None, str | None, str | None]:
    """File presence: H10 mesh / tile / Port-1 _scNN_ surface."""
    if not TESTS_DIR.is_dir():
        return None, None, f"missing tests dir: {_rel(TESTS_DIR)}"

    hits: list[tuple[Path, str]] = []
    for py in sorted(TESTS_DIR.glob("*.py")):
        text = py.read_text(encoding="utf-8", errors="replace")
        fns = [m.group(1) for m in SCENARIO_FN_RE.finditer(text)]
        if not fns:
            continue
        mesh_fns = [
            fn
            for fn in fns
            if MESH_SC_RE.search(fn)
            or MESH_SC_RE.search(py.name)
            or MESH_SC_RE.search(text[:800])
        ]
        if mesh_fns:
            hits.append((py, mesh_fns[0]))
        elif MESH_SC_RE.search(py.name) or MESH_SC_RE.search(text[:800]):
            hits.append((py, fns[0]))

    if not hits:
        return (
            None,
            None,
            (
                f"no H10 mesh/tile/Port-1 _scNN_ / test_scNN_ "
                f"under {_rel(TESTS_DIR)}"
            ),
        )
    path, fn = hits[0]
    return path, fn, None


def main() -> int:
    errors: list[str] = []
    summary: list[str] = []

    err = _run_checker(MESH_CONTRACT_CHECK)
    if err:
        errors.append(err)
    else:
        summary.append("mesh_mvp_contract=OK")

    detail, err = _stub_master_ok()
    if err:
        errors.append(err)
    else:
        assert detail is not None
        summary.append(detail)

    detail, err = _mesh_top_n2_ok()
    if err:
        errors.append(err)
    else:
        assert detail is not None
        summary.append(detail)

    err = _coverplan_ok()
    if err:
        errors.append(err)
    else:
        summary.append(f"coverplan={_rel(COVERPLAN)}")

    sc_path, sc_fn, err = _find_mesh_scnn()
    if err:
        errors.append(err)
    else:
        assert sc_path is not None and sc_fn is not None
        summary.append(f"scNN={_rel(sc_path)}::{sc_fn}")

    err = _run_checker(COMPLIANCE_CHECK)
    if err:
        errors.append(err)
    else:
        summary.append("compliance=OK")

    if errors:
        for e in errors:
            print(_tag(f"FAIL: {e}"), file=sys.stderr)
        return 1

    print(_tag("OK " + "; ".join(summary)))
    print(
        _tag(
            "residual OK: make sim / Verilator host-blocked "
            "(prefer Docker openhbm-sim:local; not required for Mode B)"
        )
    )
    print(
        _tag(
            "residual OK: H05-04/H06-04 DPI lib / unloadable Linux .so "
            "on bare Windows (prefer Docker; not required for Mode B)"
        )
    )
    print(
        _tag(
            "residual OK: hbm4_ctrl leaf-sim 48/50 "
            "(test_training_inhibits_traffic / "
            "test_pmu_throttle_on_high_activity pre-existing debt; "
            "do not block Mode B; not an H11 PD claim)"
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
