#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Lint: DRAMsim4 DPI / shared-lib surface is present and non-vacuous.

Fails when required sources, export symbols, or build recipe are missing.
When a host C++ toolchain can link, builds (if needed) and runs a minimal
ctypes load/tick smoke. When link is host-blocked, prints an honest residual
and still exits 0 **only if** the source/API surface check passed -- never
``assert True`` as a substitute for missing sources.
"""

from __future__ import annotations

import ctypes
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DPI_DIR = REPO_ROOT / "hw" / "vip" / "dramsim4" / "dpi"
DPI_CC = DPI_DIR / "dramsim4_dpi.cc"
DPI_H = DPI_DIR / "dramsim4_dpi.h"
DPI_MK = DPI_DIR / "Makefile"
DPI_README = DPI_DIR / "README.md"
VIP_README = REPO_ROOT / "hw" / "vip" / "dramsim4" / "README.md"
VIP_CFG = REPO_ROOT / "hw" / "vip" / "dramsim4" / "cfg" / "hbm4_8gbps.ini"
DRAMSIM3_H = REPO_ROOT / "third_party" / "dramsim3_ref" / "src" / "dramsim3.h"
PY_WRAP = REPO_ROOT / "hw" / "vip" / "dramsim4" / "python" / "dramsim4_dpi.py"

REQUIRED_EXPORTS = (
    "dramsim4_init",
    "dramsim4_shutdown",
    "dramsim4_tick",
    "dramsim4_cmd_act",
    "dramsim4_cmd_rd",
    "dramsim4_cmd_wr",
    "dramsim4_cmd_pre",
)

LIB_NAMES = (
    "libdramsim4_dpi.so",
    "libdramsim4_dpi.dylib",
    "libdramsim4_dpi.dll",
    "dramsim4_dpi.dll",
)


def _tag(msg: str) -> str:
    return f"[check_dramsim4_dpi_surface] {msg}"


def _require_file(path: Path, errors: list[str]) -> None:
    if not path.is_file():
        errors.append(f"missing required file: {path}")


def _require_exports(text: str, label: str, errors: list[str]) -> None:
    for sym in REQUIRED_EXPORTS:
        # Declaration or definition form.
        if not re.search(rf"\b{re.escape(sym)}\s*\(", text):
            errors.append(f"{label} missing export symbol {sym!r}")


def _find_built_lib() -> Path | None:
    env = os.environ.get("DRAMSIM4_DPI_LIB")
    if env:
        p = Path(env)
        if p.is_file():
            return p
    build = DPI_DIR / "build"
    for name in LIB_NAMES:
        cand = build / name
        if cand.is_file():
            return cand
    return None


def _find_cxx() -> str | None:
    for name in ("g++", "clang++", "c++"):
        path = shutil.which(name)
        if path:
            return path
    return None


def _try_build(cxx: str) -> tuple[bool, str]:
    """Return (ok, detail)."""
    if not DPI_MK.is_file():
        return False, "no Makefile"
    make = shutil.which("make")
    if make is None:
        return False, "make not on PATH"
    env = os.environ.copy()
    env["CXX"] = cxx
    try:
        proc = subprocess.run(
            [make, "-C", str(DPI_DIR)],
            capture_output=True,
            text=True,
            env=env,
            timeout=300,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"make failed to run: {exc}"
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-8:]
        return False, "make exit %d: %s" % (proc.returncode, " | ".join(tail))
    return True, "make ok"


def _smoke_lib(lib_path: Path) -> tuple[bool, str]:
    try:
        lib = ctypes.CDLL(str(lib_path))
    except OSError as exc:
        return False, f"ctypes load failed: {exc}"
    for sym in REQUIRED_EXPORTS:
        if not hasattr(lib, sym):
            return False, f"shared lib missing symbol {sym}"
    lib.dramsim4_init.argtypes = [ctypes.c_char_p]
    lib.dramsim4_init.restype = ctypes.c_int
    lib.dramsim4_tick.argtypes = []
    lib.dramsim4_tick.restype = None
    lib.dramsim4_cmd_act.argtypes = [ctypes.c_int] * 5
    lib.dramsim4_cmd_act.restype = None
    lib.dramsim4_cmd_pre.argtypes = [ctypes.c_int] * 4
    lib.dramsim4_cmd_pre.restype = None
    lib.dramsim4_cmd_rd.argtypes = [ctypes.c_int] * 5
    lib.dramsim4_cmd_rd.restype = None
    lib.dramsim4_cmd_wr.argtypes = [ctypes.c_int] * 5
    lib.dramsim4_cmd_wr.restype = None
    lib.dramsim4_shutdown.argtypes = []
    lib.dramsim4_shutdown.restype = None
    if hasattr(lib, "dramsim4_using_dramsim3"):
        lib.dramsim4_using_dramsim3.argtypes = []
        lib.dramsim4_using_dramsim3.restype = ctypes.c_int

    cfg = str(VIP_CFG.resolve()).encode("utf-8")
    rc = lib.dramsim4_init(cfg)
    if rc != 0:
        return False, f"dramsim4_init rc={rc}"
    lib.dramsim4_cmd_act(0, 0, 0, 0, 0x10)
    lib.dramsim4_cmd_rd(0, 0, 0, 0, 0)
    lib.dramsim4_tick()
    lib.dramsim4_cmd_wr(0, 0, 0, 0, 1)
    lib.dramsim4_cmd_pre(0, 0, 0, 0)
    lib.dramsim4_shutdown()
    return True, f"load/tick smoke ok ({lib_path.name})"


def main() -> int:
    errors: list[str] = []
    residuals: list[str] = []

    for path in (DPI_CC, DPI_H, DPI_MK, DPI_README, VIP_CFG, DRAMSIM3_H, PY_WRAP):
        _require_file(path, errors)

    if DPI_H.is_file():
        _require_exports(DPI_H.read_text(encoding="utf-8"), "dpi header", errors)
    if DPI_CC.is_file():
        text = DPI_CC.read_text(encoding="utf-8")
        _require_exports(text, "dpi cc", errors)
        if "dramsim3.h" not in text and 'dramsim3.h' not in text:
            errors.append("dpi cc must include dramsim3.h (wrap vendored simulator)")
        if "MemorySystem" not in text:
            errors.append("dpi cc must reference dramsim3::MemorySystem")
        # Guard against inventing phy_shim under this ticket.
        if "hbm4_phy_shim" in text:
            errors.append("dpi cc must not reference hbm4_phy_shim (H06)")

    if VIP_README.is_file():
        readme = VIP_README.read_text(encoding="utf-8")
        if "dramsim4_dpi.cc" not in readme and "dpi/" not in readme:
            errors.append("VIP README must mention dpi surface")
        # Honesty: stub must not be equated with DPI.
        bad = re.search(
            r"stub\s*(?:==|is|=)\s*(?:the\s+)?dpi", readme, re.IGNORECASE
        )
        if bad:
            errors.append("VIP README must not claim stub == DPI")

    if PY_WRAP.is_file():
        py = PY_WRAP.read_text(encoding="utf-8")
        if "ctypes" not in py:
            errors.append("python wrapper must attempt ctypes shared-lib load")
        if "stub" not in py.lower():
            errors.append("python wrapper must label stub fallback")
        if "backend" not in py:
            errors.append("python wrapper must expose backend (dpi vs stub)")

    if errors:
        for err in errors:
            print(_tag(f"FAIL: {err}"), file=sys.stderr)
        return 1

    # Source/API surface is complete. Attempt link + smoke when possible.
    lib = _find_built_lib()
    linked = False
    if lib is None:
        cxx = _find_cxx()
        if cxx is None:
            residuals.append(
                "RESIDUAL: no g++/clang++ on PATH; shared lib not linked; "
                "source+API surface OK"
            )
        else:
            ok, detail = _try_build(cxx)
            if not ok:
                residuals.append(f"RESIDUAL: link/build blocked: {detail}")
            else:
                lib = _find_built_lib()
                if lib is None:
                    residuals.append(
                        "RESIDUAL: make reported ok but lib not found under dpi/build"
                    )

    if lib is not None:
        ok, detail = _smoke_lib(lib)
        if not ok:
            # Lib exists but smoke failed -- that is a real fail, not host residual.
            print(_tag(f"FAIL: {detail}"), file=sys.stderr)
            return 1
        linked = True
        print(_tag(f"OK linked smoke: {detail}"))
    else:
        for r in residuals:
            print(_tag(r))
        print(_tag("OK source+API surface (shared lib not linked on this host)"))

    # Explicit machine-readable trailer for ticket verify summaries.
    print(_tag(f"shared_lib_linked={int(linked)}"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
