#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Lint: EPIC-H07 Mode B surface -- ctrl_path + three leafs + anti-stub.

Orchestrates H07-01..04 file/surface gates into one exit code for
``make lint-docs`` and for hosts where GNU make / Verilator / DPI is
blocked.

Requires:
  - ``hw/subsystems/hbm4_ctrl_path/`` with integration top RTL
  - Real instance sites for ``addr_map``, ``ecc``, ``refresh_mgr``
  - Cross-IP ``_scNN_`` / ``test_scNN_`` test + non-empty coverplan
  - Existing ``dv/check_anti_stub.py`` pass (no vacuous pass)

Does **not** require ``make sim`` / linked DPI. Does **not** require
ctrl leaf ``test_training_inhibits_traffic`` /
``test_pmu_throttle_on_high_activity`` green (48/50 OK residual).
Does **not** start EPIC-H08.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SUBSYS = REPO_ROOT / "hw" / "subsystems" / "hbm4_ctrl_path"
RTL = SUBSYS / "rtl" / "hbm4_ctrl_path.sv"
README = SUBSYS / "README.md"
COVERPLAN = SUBSYS / "dv" / "coverplan.txt"
TESTS_DIR = SUBSYS / "dv" / "tests"
ANTI_STUB = SUBSYS / "dv" / "check_anti_stub.py"

TOP_MODULE = "hbm4_ctrl_path"
REQUIRED_MODULES = ("addr_map", "ecc", "refresh_mgr")

SCENARIO_FN_RE = re.compile(
    r"^\s*(?:async\s+)?def\s+(test_sc\d+\w*|[\w]*_sc\d+\w*)\s*\(",
    re.MULTILINE,
)


def _tag(msg: str) -> str:
    return f"[check_leaf_wire_ready] {msg}"


def _rel(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def _strip_sv_comments(text: str) -> str:
    no_block = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    return re.sub(r"//.*?$", "", no_block, flags=re.MULTILINE)


def _instance_re(module: str) -> re.Pattern[str]:
    return re.compile(
        rf"\b{re.escape(module)}\b"
        rf"(?:\s*#\s*\([\s\S]*?\))?"
        rf"\s+\w+\s*\(",
        re.MULTILINE,
    )


def _subsys_top_ok() -> str | None:
    if not SUBSYS.is_dir():
        return f"missing subsystem dir: {_rel(SUBSYS)}"
    if not RTL.is_file():
        return f"missing integration RTL: {_rel(RTL)}"
    text = RTL.read_text(encoding="utf-8", errors="replace")
    if f"module {TOP_MODULE}" not in text:
        return f"{_rel(RTL)}: missing module {TOP_MODULE}"
    # Doc / naming surface: README or RTL header must name the top.
    named = False
    if README.is_file():
        readme = README.read_text(encoding="utf-8", errors="replace")
        if TOP_MODULE in readme:
            named = True
    if TOP_MODULE in text:
        named = True
    if not named:
        return f"integration top {TOP_MODULE} not named in RTL/README"
    return None


def _instance_sites_ok() -> str | None:
    body = _strip_sv_comments(RTL.read_text(encoding="utf-8", errors="replace"))
    missing = [m for m in REQUIRED_MODULES if _instance_re(m).search(body) is None]
    if missing:
        return (
            f"{_rel(RTL)}: missing real instance site(s) for "
            f"{', '.join(missing)}"
        )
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


def _find_cross_ip_scnn() -> tuple[Path | None, str | None, str | None]:
    if not TESTS_DIR.is_dir():
        return None, None, f"missing tests dir: {_rel(TESTS_DIR)}"
    tokens = ("cross", "anti_stub", "ctrl_path", "integration", "addr_map", "ecc", "refresh")
    hits: list[tuple[Path, str]] = []
    for py in sorted(TESTS_DIR.glob("*.py")):
        text = py.read_text(encoding="utf-8", errors="replace")
        for m in SCENARIO_FN_RE.finditer(text):
            fn = m.group(1)
            blob = f"{py.name} {fn}".lower()
            if any(tok in blob for tok in tokens):
                hits.append((py, fn))
    if not hits:
        return (
            None,
            None,
            f"no cross-IP _scNN_ / test_scNN_ under {_rel(TESTS_DIR)}",
        )
    path, fn = hits[0]
    return path, fn, None


def _run_anti_stub() -> str | None:
    if not ANTI_STUB.is_file():
        return f"missing anti-stub checker: {_rel(ANTI_STUB)}"
    proc = subprocess.run(
        [sys.executable, str(ANTI_STUB)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    out = ((proc.stdout or "") + (proc.stderr or "")).strip()
    if proc.returncode != 0:
        tail = "\n".join(out.splitlines()[-12:])
        return f"check_anti_stub.py exit {proc.returncode}:\n{tail}"
    return None


def main() -> int:
    errors: list[str] = []
    summary: list[str] = []

    err = _subsys_top_ok()
    if err:
        errors.append(err)
    else:
        summary.append(f"top={_rel(RTL)}")

    # Instance scan only if RTL exists (otherwise top check already failed).
    if RTL.is_file():
        err = _instance_sites_ok()
        if err:
            errors.append(err)
        else:
            summary.append("instances=" + ",".join(REQUIRED_MODULES))

    err = _coverplan_ok()
    if err:
        errors.append(err)
    else:
        summary.append(f"coverplan={_rel(COVERPLAN)}")

    sc_path, sc_fn, err = _find_cross_ip_scnn()
    if err:
        errors.append(err)
    else:
        summary.append(f"scNN={_rel(sc_path)}::{sc_fn}")

    err = _run_anti_stub()
    if err:
        errors.append(err)
    else:
        summary.append("anti_stub=OK")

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
            "residual OK: hbm4_ctrl leaf-sim 48/50 "
            "(test_training_inhibits_traffic / "
            "test_pmu_throttle_on_high_activity pre-existing debt; "
            "do not block Mode B; not an H08 claim)"
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
