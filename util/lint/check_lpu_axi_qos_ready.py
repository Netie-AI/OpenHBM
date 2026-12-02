#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Lint: EPIC-H09 Mode B surface -- LPU dual-AXI + QoS ready orchestrator.

Composes H09-01..04 file/surface gates into one exit code for
``make lint-docs`` and for hosts where GNU make / Verilator / linked DPI
is blocked.

Requires:
  - Dual-AXI / F8 contract gate green (``check_dual_axi_contract.py``)
  - Dual ``hbm4_ctrl_axi4_slave`` (or documented dual surface) in RTL
  - Anti-overwrite / stomp QoS evidence (test or contract+rtl tokens)
  - Named H09 QoS coverplan + ``_scNN_`` / ``test_scNN_`` surface
  - ``check_compliance_claims.py`` still exits 0 (gate not weakened)

Does **not** require ``make sim`` / linked DPI. Does **not** require
ctrl leaf training/PMU 48/50 green. Does **not** start EPIC-H10 (mesh).
Does **not** unlock compliance claims.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CTRL = REPO_ROOT / "hw" / "ip" / "hbm4_ctrl"
RTL_DIR = CTRL / "rtl"
CHAN_TOP = RTL_DIR / "hbm4_ctrl_chan_top.sv"
CTRL_TOP = RTL_DIR / "hbm4_ctrl.sv"
COVERPLAN = CTRL / "dv" / "coverplan_qos.txt"
TESTS_DIR = CTRL / "dv" / "tests"
DOC_DIR = CTRL / "doc"
DUAL_AXI_CHECK = REPO_ROOT / "util" / "lint" / "check_dual_axi_contract.py"
COMPLIANCE_CHECK = REPO_ROOT / "util" / "lint" / "check_compliance_claims.py"

SLAVE_RE = re.compile(r"\bhbm4_ctrl_axi4_slave\b")
SCENARIO_FN_RE = re.compile(
    r"^\s*(?:async\s+)?def\s+(test_sc\d+\w*|[\w]*_sc\d+\w*)\s*\(",
    re.MULTILINE,
)
QOS_SC_RE = re.compile(
    r"(?:qos|lpu|anti[_]?overwrite|anti[_]?stomp|dual[_]?axi|second[_]?port)",
    re.IGNORECASE,
)
ANTI_TOKEN_RE = re.compile(r"overwrite|stomp", re.IGNORECASE)
QOS_AXI_TOKEN_RE = re.compile(r"qos|axi", re.IGNORECASE)


def _tag(msg: str) -> str:
    return f"[check_lpu_axi_qos_ready] {msg}"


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


def _dual_slave_ok() -> tuple[str | None, str | None]:
    """Require >=2 hbm4_ctrl_axi4_slave instance sites (module decls excluded)."""
    texts: list[tuple[Path, str]] = []
    for path in (CHAN_TOP, CTRL_TOP):
        if path.is_file():
            texts.append((path, path.read_text(encoding="utf-8", errors="replace")))

    if not texts:
        return None, (
            "missing dual-AXI RTL surface: tried "
            f"{_rel(CHAN_TOP)} and {_rel(CTRL_TOP)}"
        )

    best_path: Path | None = None
    best_count = 0
    for path, text in texts:
        body = _strip_sv_comments(text)
        # Count instantiations: module-name followed by optional #() then instance.
        inst_re = re.compile(
            r"\bhbm4_ctrl_axi4_slave\b"
            r"(?:\s*#\s*\([\s\S]*?\))?"
            r"\s+\w+\s*\(",
            re.MULTILINE,
        )
        count = len(inst_re.findall(body))
        # Fallback: raw token count minus module declaration line.
        if count == 0:
            raw = len(SLAVE_RE.findall(body))
            decl = len(
                re.findall(r"^\s*module\s+hbm4_ctrl_axi4_slave\b", body, re.MULTILINE)
            )
            count = max(0, raw - decl)
        if count > best_count:
            best_count = count
            best_path = path

    assert best_path is not None
    if best_count < 2:
        return None, (
            f"{_rel(best_path)}: need >=2 hbm4_ctrl_axi4_slave instances, "
            f"found {best_count}"
        )
    return f"dual_slave={_rel(best_path)}({best_count})", None


def _anti_stomp_ok() -> tuple[str | None, str | None]:
    """Anti-overwrite / stomp QoS evidence in test or contract+rtl tokens."""
    hits: list[str] = []
    search_roots = [
        CTRL / "dv" / "tests",
        DOC_DIR,
        RTL_DIR,
    ]
    suffixes = {".sv", ".py", ".md", ".txt"}

    for root in search_roots:
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix not in suffixes:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            if ANTI_TOKEN_RE.search(text) and QOS_AXI_TOKEN_RE.search(text):
                hits.append(_rel(path))

    if not hits:
        return None, (
            "missing anti-overwrite/stomp QoS evidence "
            "(need overwrite|stomp with qos|axi in test or contract+rtl)"
        )
    # Prefer a named anti-overwrite test in the summary.
    preferred = next(
        (h for h in hits if "anti_overwrite" in h or "qos" in Path(h).name.lower()),
        hits[0],
    )
    return f"anti_stomp={preferred}(+{len(hits) - 1})", None


def _coverplan_ok() -> str | None:
    if not COVERPLAN.is_file():
        return f"missing named H09 QoS coverplan: {_rel(COVERPLAN)}"
    text = COVERPLAN.read_text(encoding="utf-8", errors="replace")
    bins = [
        ln.strip()
        for ln in text.splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    if not bins:
        return f"coverplan empty: {_rel(COVERPLAN)}"
    lower = text.lower()
    if "qos" not in lower and "lpu" not in lower and "overwrite" not in lower:
        return f"{_rel(COVERPLAN)}: must name QoS / LPU / overwrite bins"
    return None


def _find_qos_scnn() -> tuple[Path | None, str | None, str | None]:
    """File presence: H09 QoS / LPU / anti-overwrite _scNN_ surface."""
    if not TESTS_DIR.is_dir():
        return None, None, f"missing tests dir: {_rel(TESTS_DIR)}"

    hits: list[tuple[Path, str]] = []
    for py in sorted(TESTS_DIR.glob("*.py")):
        text = py.read_text(encoding="utf-8", errors="replace")
        fns = [m.group(1) for m in SCENARIO_FN_RE.finditer(text)]
        if not fns:
            continue
        qos_fns = [
            fn
            for fn in fns
            if QOS_SC_RE.search(fn)
            or QOS_SC_RE.search(py.name)
            or QOS_SC_RE.search(text[:800])
        ]
        if qos_fns:
            hits.append((py, qos_fns[0]))
        elif QOS_SC_RE.search(py.name) or QOS_SC_RE.search(text[:800]):
            hits.append((py, fns[0]))

    if not hits:
        return (
            None,
            None,
            (
                f"no H09 QoS/LPU/anti-overwrite _scNN_ / test_scNN_ "
                f"under {_rel(TESTS_DIR)}"
            ),
        )
    path, fn = hits[0]
    return path, fn, None


def main() -> int:
    errors: list[str] = []
    summary: list[str] = []

    err = _run_checker(DUAL_AXI_CHECK)
    if err:
        errors.append(err)
    else:
        summary.append("dual_axi_contract=OK")

    detail, err = _dual_slave_ok()
    if err:
        errors.append(err)
    else:
        assert detail is not None
        summary.append(detail)

    detail, err = _anti_stomp_ok()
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

    sc_path, sc_fn, err = _find_qos_scnn()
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
            "do not block Mode B; not an H10 mesh claim)"
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
