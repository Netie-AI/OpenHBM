#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Lint: EPIC-H11 Mode B surface -- PD signoff ready orchestrator.

Composes H11-01..03 honesty / open-PDK / cross-flow gates into one exit
code for ``make lint-docs`` and for hosts where Docker / SiliconCompiler /
iEDA live runs are blocked.

Requires:
  - PD signoff contract gate green (``check_pd_signoff_contract.py``)
  - Open-PDK SC path gate green (``check_pd_open_pdk_path.py``)
  - Cross-flow honesty gate green (``check_pd_cross_flow_honesty.py``)
  - ``check_compliance_claims.py`` still exits 0 (gate not weakened)

Does **not** require live Docker PD / SC / iEDA demo on bare Windows.
Does **not** require H05-04/H06-04 DPI or make sim host greens.
Does **not** require ctrl leaf-sim 48/50. Does **not** start EPIC-H12.
Does **not** claim tapeout / commercial shuttle from open-PDK PPA.
Does **not** unlock compliance claims.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
LINT = REPO_ROOT / "util" / "lint"
SIGNOFF_CONTRACT = LINT / "check_pd_signoff_contract.py"
OPEN_PDK_PATH = LINT / "check_pd_open_pdk_path.py"
CROSS_FLOW = LINT / "check_pd_cross_flow_honesty.py"
COMPLIANCE_CHECK = LINT / "check_compliance_claims.py"


def _tag(msg: str) -> str:
    return f"[check_pd_signoff_ready] {msg}"


def _rel(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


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


def main() -> int:
    errors: list[str] = []
    summary: list[str] = []

    for label, script in (
        ("pd_signoff_contract", SIGNOFF_CONTRACT),
        ("pd_open_pdk_path", OPEN_PDK_PATH),
        ("pd_cross_flow_honesty", CROSS_FLOW),
        ("compliance", COMPLIANCE_CHECK),
    ):
        err = _run_checker(script)
        if err:
            errors.append(err)
        else:
            summary.append(f"{label}=OK")

    if errors:
        for e in errors:
            print(_tag(f"FAIL: {e}"), file=sys.stderr)
        return 1

    print(_tag("OK " + "; ".join(summary)))
    print(
        _tag(
            "residual OK: Docker PD / SiliconCompiler / OpenROAD live run "
            "absent on bare Windows (prefer Docker / CI asic.yml; "
            "not required for Mode B)"
        )
    )
    print(
        _tag(
            "residual OK: iEDA demo skip / second-source not sole signoff "
            "(not required green on bare host; not an H12 commercial claim)"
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
            "residual OK: make sim / Verilator host-blocked "
            "(prefer Docker openhbm-sim:local; not required for Mode B)"
        )
    )
    print(
        _tag(
            "residual OK: hbm4_ctrl leaf-sim 48/50 "
            "(test_training_inhibits_traffic / "
            "test_pmu_throttle_on_high_activity pre-existing debt; "
            "do not block Mode B; not a tapeout claim)"
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
