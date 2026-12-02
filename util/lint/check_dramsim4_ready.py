#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Lint: EPIC-H05 Mode B surface -- vendor + timing + DPI + smoke together.

Orchestrates H05-01..04 file/surface gates into one exit code for
``make lint-docs`` and for hosts where GNU make / C++ link is blocked.

Does **not** require ``libdramsim4_dpi`` to be linked: that residual is
owned by ``check_dramsim4_dpi_surface.py`` (``shared_lib_linked=0`` OK).
Does **not** invent ``hbm4_phy_shim`` / EPIC-H06.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
LOCK_HJSON = REPO_ROOT / "hw" / "vendor" / "dramsim3_ref.lock.hjson"
VENDOR_DIR = REPO_ROOT / "third_party" / "dramsim3_ref"
VENDOR_LOCK_JSON = VENDOR_DIR / "VENDOR.lock.json"
TIMING_CHECK = REPO_ROOT / "util" / "lint" / "check_dramsim4_timing_bind.py"
DPI_CHECK = REPO_ROOT / "util" / "lint" / "check_dramsim4_dpi_surface.py"
SMOKE_DIR = REPO_ROOT / "hw" / "ip" / "hbm4_ctrl" / "dv" / "tests"
VIP_README = REPO_ROOT / "hw" / "vip" / "dramsim4" / "README.md"

# Sole-scaffold claims that must not remain as shipped status (H05-01+).
BANNED_README_PHRASES = (
    "Phase-0 scaffolding only",
    "phase-0 scaffolding only",
    "Phase 0 scaffolding only",
)

SCENARIO_FN_RE = re.compile(
    r"^\s*(?:async\s+)?def\s+(test_sc\d+\w*|[\w]*_sc\d+\w*)\s*\(",
    re.MULTILINE,
)
REV_RE = re.compile(r"\brev\s*:\s*\"([0-9a-fA-F]+)\"")
ZERO_REV_RE = re.compile(r"^0+$")


def _tag(msg: str) -> str:
    return f"[check_dramsim4_ready] {msg}"


def _lock_rev() -> tuple[str | None, str | None]:
    """Return (rev, error)."""
    if not LOCK_HJSON.is_file():
        return None, f"missing lock: {LOCK_HJSON}"
    text = LOCK_HJSON.read_text(encoding="utf-8")
    m = REV_RE.search(text)
    if m is None:
        return None, f"no rev field in {LOCK_HJSON}"
    rev = m.group(1)
    if ZERO_REV_RE.match(rev) or not rev.strip("0"):
        return None, f"dramsim3_ref lock rev is all-zeros: {rev!r}"
    if len(rev) < 7:
        return None, f"dramsim3_ref lock rev too short: {rev!r}"
    return rev, None


def _vendor_tree_ok() -> str | None:
    if not VENDOR_DIR.is_dir():
        return f"missing vendor tree: {VENDOR_DIR}"
    files = [p for p in VENDOR_DIR.rglob("*") if p.is_file()]
    if not files:
        return f"vendor tree empty: {VENDOR_DIR}"
    return None


def _offline_vendor_lock_match(expected_rev: str) -> str | None:
    """Cheap offline check equivalent to vendor.py --verify for dramsim3_ref.

    Full ``python util/vendor.py --verify`` walks every lock and fails when
    sibling vendors are not refreshed; lint only pins dramsim3_ref.
    """
    if not VENDOR_LOCK_JSON.is_file():
        return f"missing {VENDOR_LOCK_JSON.relative_to(REPO_ROOT)}"
    try:
        data = json.loads(VENDOR_LOCK_JSON.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return f"VENDOR.lock.json unreadable: {exc}"
    got = data.get("rev")
    if got != expected_rev:
        return (
            f"VENDOR.lock.json rev drift: lock.hjson={expected_rev[:12]} "
            f"VENDOR.lock.json={str(got)[:12]}"
        )
    if data.get("name") != "dramsim3_ref":
        return f"VENDOR.lock.json name={data.get('name')!r} expected dramsim3_ref"
    return None


def _run_checker(path: Path) -> str | None:
    if not path.is_file():
        return f"missing checker: {path}"
    proc = subprocess.run(
        [sys.executable, str(path)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    out = ((proc.stdout or "") + (proc.stderr or "")).strip()
    if proc.returncode != 0:
        tail = "\n".join(out.splitlines()[-12:])
        return f"{path.name} exit {proc.returncode}:\n{tail}"
    return None


def _find_smoke() -> tuple[Path | None, str | None, str | None]:
    """Return (path, fn_name, error)."""
    if not SMOKE_DIR.is_dir():
        return None, None, f"missing smoke dir: {SMOKE_DIR}"
    hits: list[tuple[Path, str]] = []
    for py in sorted(SMOKE_DIR.glob("*.py")):
        text = py.read_text(encoding="utf-8")
        for m in SCENARIO_FN_RE.finditer(text):
            fn = m.group(1)
            blob = f"{py.name} {fn}".lower()
            if "dramsim4" in blob or "dpi" in blob:
                hits.append((py, fn))
    if not hits:
        return (
            None,
            None,
            f"no _scNN_ / test_scNN_ dramsim4/dpi smoke under {SMOKE_DIR}",
        )
    path, fn = hits[0]
    return path, fn, None


def _readme_ok() -> str | None:
    if not VIP_README.is_file():
        return f"missing VIP README: {VIP_README}"
    text = VIP_README.read_text(encoding="utf-8")
    for phrase in BANNED_README_PHRASES:
        if phrase in text:
            return f"VIP README still claims {phrase!r}"
    # Soft equivalent: sole status line that only says scaffolding.
    if re.search(
        r"(?im)^\s*status\s*:?\s*scaffold(ing)?\s+only\s*$",
        text,
    ):
        return "VIP README still claims scaffolding-only status"
    return None


def main() -> int:
    errors: list[str] = []
    summary: list[str] = []

    rev, err = _lock_rev()
    if err:
        errors.append(err)
    else:
        assert rev is not None
        summary.append(f"lock rev={rev[:12]}")
        err = _offline_vendor_lock_match(rev)
        if err:
            errors.append(err)
        else:
            summary.append("VENDOR.lock.json matches")

    err = _vendor_tree_ok()
    if err:
        errors.append(err)
    else:
        summary.append(f"vendor tree non-empty ({VENDOR_DIR.name})")

    for checker, label in (
        (TIMING_CHECK, "timing_bind"),
        (DPI_CHECK, "dpi_surface"),
    ):
        err = _run_checker(checker)
        if err:
            errors.append(err)
        else:
            summary.append(f"{label}=OK")

    smoke_path, smoke_fn, err = _find_smoke()
    if err:
        errors.append(err)
    else:
        assert smoke_path is not None and smoke_fn is not None
        rel = smoke_path.relative_to(REPO_ROOT).as_posix()
        summary.append(f"smoke={rel}::{smoke_fn}")

    err = _readme_ok()
    if err:
        errors.append(err)
    else:
        summary.append("README not Phase-0-only")

    if errors:
        for e in errors:
            print(_tag(f"FAIL: {e}"), file=sys.stderr)
        return 1

    print(_tag("OK " + "; ".join(summary)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
