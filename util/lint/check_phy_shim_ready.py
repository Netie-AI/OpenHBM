#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Lint: EPIC-H06 Mode B surface -- phy_shim tree + H02 + coverplan + fpv + smoke.

Orchestrates H06-01..04 file/surface gates into one exit code for
``make lint-docs`` and for hosts where GNU make / DPI link is blocked.

Does **not** require ``libdramsim4_dpi`` to be linked: smoke is file
presence only (``shared_lib_linked=0`` residual owned by H06-04 skip).
Does **not** start EPIC-H07 leaf wiring.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
IP_DIR = REPO_ROOT / "hw" / "ip" / "hbm4_phy_shim"
RTL = IP_DIR / "rtl" / "hbm4_phy_shim.sv"
DOC = IP_DIR / "doc" / "hbm4_phy_shim.md"
DIAGRAM = REPO_ROOT / "docs" / "diagrams" / "hbm4_phy_shim.mmd"
COVERPLAN = IP_DIR / "dv" / "coverplan.txt"
TESTS_DIR = IP_DIR / "dv" / "tests"
FPV_DIR = IP_DIR / "fpv"
CONTRACT_FREEZE = REPO_ROOT / "util" / "lint" / "check_contract_freeze.py"

H02_RTL_MARKERS = ("hbm4_ctrl_dfi_pkg", "DFI_ADDR_W", "DFI_DATA_W")
H02_DOC_MARKERS = ("hbm4_ctrl_dfi_pkg", "dfi_boundary_contract")

SCENARIO_FN_RE = re.compile(
    r"^\s*(?:async\s+)?def\s+(test_sc\d+\w*|[\w]*_sc\d+\w*)\s*\(",
    re.MULTILINE,
)


def _tag(msg: str) -> str:
    return f"[check_phy_shim_ready] {msg}"


def _rel(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def _rtl_ok() -> str | None:
    if not RTL.is_file():
        return f"missing RTL: {_rel(RTL)}"
    text = RTL.read_text(encoding="utf-8")
    if "module hbm4_phy_shim" not in text:
        return f"{_rel(RTL)}: missing module hbm4_phy_shim"
    if not any(m in text for m in H02_RTL_MARKERS):
        return (
            f"{_rel(RTL)}: must reference H02 DFI pkg/params "
            f"({', '.join(H02_RTL_MARKERS)})"
        )
    return None


def _doc_diagram_ok() -> str | None:
    if not DOC.is_file():
        return f"missing doc: {_rel(DOC)}"
    text = DOC.read_text(encoding="utf-8")
    if not any(m in text for m in H02_DOC_MARKERS):
        return (
            f"{_rel(DOC)}: must cite H02 DFI adoption "
            f"({', '.join(H02_DOC_MARKERS)})"
        )
    if not DIAGRAM.is_file():
        return f"missing diagram: {_rel(DIAGRAM)}"
    if DIAGRAM.stat().st_size <= 0:
        return f"diagram empty: {_rel(DIAGRAM)}"
    return None


def _coverplan_ok() -> str | None:
    if not COVERPLAN.is_file():
        return f"missing coverplan: {_rel(COVERPLAN)}"
    bins = [
        ln.strip()
        for ln in COVERPLAN.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    if not bins:
        return f"coverplan empty: {_rel(COVERPLAN)}"
    return None


def _find_scnn_test() -> tuple[Path | None, str | None, str | None]:
    """At least one _scNN_ / test_scNN_ related to shim/DFI/DPI."""
    if not TESTS_DIR.is_dir():
        return None, None, f"missing tests dir: {_rel(TESTS_DIR)}"
    hits: list[tuple[Path, str]] = []
    tokens = ("shim", "dfi", "dpi", "dramsim", "bridge", "decode", "bfm")
    for py in sorted(TESTS_DIR.glob("*.py")):
        text = py.read_text(encoding="utf-8")
        for m in SCENARIO_FN_RE.finditer(text):
            fn = m.group(1)
            blob = f"{py.name} {fn}".lower()
            if any(tok in blob for tok in tokens):
                hits.append((py, fn))
    if not hits:
        return (
            None,
            None,
            f"no _scNN_ / test_scNN_ shim/DFI/DPI test under {_rel(TESTS_DIR)}",
        )
    path, fn = hits[0]
    return path, fn, None


def _fpv_ok() -> tuple[Path | None, str | None]:
    if not FPV_DIR.is_dir():
        return None, f"missing fpv dir: {_rel(FPV_DIR)}"
    sby = sorted(FPV_DIR.glob("*.sby"))
    if not sby:
        return None, f"no fpv/*.sby under {_rel(FPV_DIR)}"
    return sby[0], None


def _find_smoke() -> tuple[Path | None, str | None, str | None]:
    """Ctrl/shim/DPI bridge smoke file presence (no linked lib required)."""
    if not TESTS_DIR.is_dir():
        return None, None, f"missing tests dir: {_rel(TESTS_DIR)}"
    hits: list[tuple[Path, str]] = []
    for py in sorted(TESTS_DIR.glob("*.py")):
        text = py.read_text(encoding="utf-8")
        for m in SCENARIO_FN_RE.finditer(text):
            fn = m.group(1)
            blob = f"{py.name} {fn}".lower()
            has_shim = "shim" in blob
            has_dpiish = any(
                t in blob for t in ("dpi", "dramsim", "bridge", "ctrl")
            )
            if has_shim and has_dpiish:
                hits.append((py, fn))
    if not hits:
        return (
            None,
            None,
            f"no ctrl/shim/DPI smoke (_scNN_) under {_rel(TESTS_DIR)}",
        )
    path, fn = hits[0]
    return path, fn, None


def _run_contract_freeze() -> str | None:
    if not CONTRACT_FREEZE.is_file():
        return f"missing checker: {_rel(CONTRACT_FREEZE)}"
    proc = subprocess.run(
        [sys.executable, str(CONTRACT_FREEZE)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    out = ((proc.stdout or "") + (proc.stderr or "")).strip()
    if proc.returncode != 0:
        tail = "\n".join(out.splitlines()[-12:])
        return f"check_contract_freeze.py exit {proc.returncode}:\n{tail}"
    return None


def main() -> int:
    errors: list[str] = []
    summary: list[str] = []

    err = _rtl_ok()
    if err:
        errors.append(err)
    else:
        summary.append(f"rtl={_rel(RTL)}")

    err = _doc_diagram_ok()
    if err:
        errors.append(err)
    else:
        summary.append(f"doc+diagram={_rel(DOC)}")

    err = _coverplan_ok()
    if err:
        errors.append(err)
    else:
        summary.append(f"coverplan={_rel(COVERPLAN)}")

    sc_path, sc_fn, err = _find_scnn_test()
    if err:
        errors.append(err)
    else:
        summary.append(f"scNN={_rel(sc_path)}::{sc_fn}")

    sby_path, err = _fpv_ok()
    if err:
        errors.append(err)
    else:
        summary.append(f"fpv={_rel(sby_path)}")

    smoke_path, smoke_fn, err = _find_smoke()
    if err:
        errors.append(err)
    else:
        summary.append(f"smoke={_rel(smoke_path)}::{smoke_fn}")

    err = _run_contract_freeze()
    if err:
        errors.append(err)
    else:
        summary.append("contract_freeze=OK")

    if errors:
        for e in errors:
            print(_tag(f"FAIL: {e}"), file=sys.stderr)
        return 1

    print(_tag("OK " + "; ".join(summary)))
    print(
        _tag(
            "residual OK: shared_lib_linked not required "
            "(H06-04 DPI skip / make sim host-blocked)"
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
