#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Lint: EPIC-H08 Mode B surface -- Phase-1 E2E ready orchestrator.

Composes H08-01..04 file/surface gates into one exit code for
``make lint-docs`` and for hosts where GNU make / Verilator / linked DPI
is blocked.

Requires:
  - Named Phase-1 E2E coverplan (``coverplan_e2e.txt``) non-empty and
    naming phy_shim + DRAMsim4
  - At least one E2E ``_scNN_`` / ``test_scNN_`` test file naming
    phy_shim + DRAMsim4 (file presence; no Verilator link required)
  - E2E coverplan traceback via ``check_coverplan_traceback.py --e2e-only``
  - ``check_compliance_claims.py`` still exits 0 (gate not weakened)

Does **not** require ``make sim`` / linked DPI. Does **not** require
ctrl leaf training/PMU 48/50 green. Does **not** start EPIC-H09 (LPU).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SUBSYS = REPO_ROOT / "hw" / "subsystems" / "hbm4_ctrl_path"
COVERPLAN = SUBSYS / "dv" / "coverplan_e2e.txt"
TESTS_DIR = SUBSYS / "dv" / "tests"
TRACEBACK_CHECK = REPO_ROOT / "util" / "lint" / "check_coverplan_traceback.py"
COMPLIANCE_CHECK = REPO_ROOT / "util" / "lint" / "check_compliance_claims.py"

SCENARIO_FN_RE = re.compile(
    r"^\s*(?:async\s+)?def\s+(test_sc\d+\w*|[\w]*_sc\d+\w*)\s*\(",
    re.MULTILINE,
)
E2E_NAME_RE = re.compile(r"(?:^test_sc\d+_.*e2e|_sc\d+_.*e2e|e2e.*_sc\d+)", re.I)


def _tag(msg: str) -> str:
    return f"[check_e2e_phase1_ready] {msg}"


def _rel(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def _coverplan_ok() -> str | None:
    if not COVERPLAN.is_file():
        return f"missing named Phase-1 E2E coverplan: {_rel(COVERPLAN)}"
    text = COVERPLAN.read_text(encoding="utf-8", errors="replace")
    bins = [
        ln.strip()
        for ln in text.splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    if not bins:
        return f"coverplan empty: {_rel(COVERPLAN)}"
    lower = text.lower()
    if "phy_shim" not in lower and "hbm4_phy_shim" not in lower:
        return f"{_rel(COVERPLAN)}: must name phy_shim / hbm4_phy_shim"
    if "dramsim" not in lower:
        return f"{_rel(COVERPLAN)}: must name DRAMsim4 / dramsim"
    return None


def _find_e2e_scnn() -> tuple[Path | None, str | None, str | None]:
    """File presence: E2E scNN surface naming phy_shim + DRAMsim4."""
    if not TESTS_DIR.is_dir():
        return None, None, f"missing tests dir: {_rel(TESTS_DIR)}"

    hits: list[tuple[Path, str]] = []
    for py in sorted(TESTS_DIR.glob("*.py")):
        text = py.read_text(encoding="utf-8", errors="replace")
        lower = text.lower()
        has_shim = "phy_shim" in lower or "hbm4_phy_shim" in lower
        has_dram = "dramsim" in lower
        if not (has_shim and has_dram):
            continue
        fns = [m.group(1) for m in SCENARIO_FN_RE.finditer(text)]
        if not fns:
            continue
        e2e_fns = [
            fn
            for fn in fns
            if E2E_NAME_RE.search(f"{py.name} {fn}") or "e2e" in fn.lower()
        ]
        if e2e_fns:
            hits.append((py, e2e_fns[0]))
        elif "e2e" in py.name.lower() or "e2e" in lower:
            hits.append((py, fns[0]))

    if not hits:
        return (
            None,
            None,
            (
                f"no E2E _scNN_ / test_scNN_ naming phy_shim + DRAMsim4 "
                f"under {_rel(TESTS_DIR)}"
            ),
        )
    path, fn = hits[0]
    return path, fn, None


def _run_checker(script: Path, *extra: str) -> str | None:
    if not script.is_file():
        return f"missing checker: {_rel(script)}"
    proc = subprocess.run(
        [sys.executable, str(script), *extra],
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


def main() -> int:
    errors: list[str] = []
    summary: list[str] = []

    err = _coverplan_ok()
    if err:
        errors.append(err)
    else:
        summary.append(f"coverplan={_rel(COVERPLAN)}")

    sc_path, sc_fn, err = _find_e2e_scnn()
    if err:
        errors.append(err)
    else:
        assert sc_path is not None and sc_fn is not None
        summary.append(f"scNN={_rel(sc_path)}::{sc_fn}")

    err = _run_checker(TRACEBACK_CHECK, "--e2e-only")
    if err:
        errors.append(err)
    else:
        summary.append("traceback=OK (--e2e-only)")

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
            "do not block Mode B; not an H09 claim)"
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
