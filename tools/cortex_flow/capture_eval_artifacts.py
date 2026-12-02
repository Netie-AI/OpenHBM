#!/usr/bin/env python3
"""Copy live semiconductor eval artifacts into an arxiv_package snapshot.

Usage (from repo root, after a green harness run):

    python -m tools.cortex_flow.capture_eval_artifacts --ip hbm4_ctrl

Does not invent metrics; only copies files that exist.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def _copy_file(src: Path, dst: Path) -> bool:
    if not src.is_file():
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return True


def _copy_tree_sv(src_dir: Path, dst_dir: Path) -> int:
    if not src_dir.is_dir():
        return 0
    dst_dir.mkdir(parents=True, exist_ok=True)
    n = 0
    for path in sorted(src_dir.glob("*.sv")):
        shutil.copy2(path, dst_dir / path.name)
        n += 1
    return n


def capture(ip: str, package: Path, dry_run: bool) -> int:
    rtl_src = REPO_ROOT / "hw" / "ip" / ip / "rtl"
    dv_tests = REPO_ROOT / "hw" / "ip" / ip / "dv" / "tests"
    fpv = REPO_ROOT / "hw" / "ip" / ip / "fpv"
    eval_dst = package / "eval_results"
    rtl_dst = package / "rtl"
    ver_dst = package / "verification"

    actions: list[str] = []

    # Prefer freshly written harness feedback / common log locations if present.
    candidates = [
        (REPO_ROOT / "build" / "agent_eval" / ip / "eval_output.txt", eval_dst / "eval_output.txt"),
        (REPO_ROOT / "hw" / "ip" / ip / "dv" / "sim_results.txt", eval_dst / "sim_results.txt"),
        (fpv / f"{ip}_liveness" / "logfile.txt", eval_dst / "formal_results.txt"),
    ]

    # Keep existing package logs if live copies missing (document that).
    for src, dst in candidates:
        if src.is_file():
            actions.append(f"COPY {src.relative_to(REPO_ROOT)} -> {dst.relative_to(REPO_ROOT)}")
            if not dry_run:
                _copy_file(src, dst)
        else:
            actions.append(f"SKIP missing {src.relative_to(REPO_ROOT)}")

    if rtl_src.is_dir():
        actions.append(f"SYNC rtl *.sv from {rtl_src.relative_to(REPO_ROOT)}")
        if not dry_run:
            n = _copy_tree_sv(rtl_src, rtl_dst)
            actions.append(f"  copied {n} files")

    # Verification snapshot: wrapper + abs + sby + tests if present
    for name in (f"{ip}_wrapper.sv", f"{ip}_abs.sv", f"{ip}_liveness.sby"):
        src = fpv / name
        if src.is_file():
            actions.append(f"COPY {src.relative_to(REPO_ROOT)}")
            if not dry_run:
                _copy_file(src, ver_dst / name)

    test_py = dv_tests / f"test_{ip}.py"
    if test_py.is_file():
        actions.append(f"COPY {test_py.relative_to(REPO_ROOT)}")
        if not dry_run:
            _copy_file(test_py, ver_dst / test_py.name)

    print("\n".join(actions))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ip", default="hbm4_ctrl", help="IP block name")
    ap.add_argument(
        "--package",
        type=Path,
        default=REPO_ROOT / "arxiv_package",
        help="Destination package directory",
    )
    ap.add_argument("--dry-run", action="store_true", help="Print actions only")
    args = ap.parse_args(argv)
    package = args.package if args.package.is_absolute() else REPO_ROOT / args.package
    return capture(args.ip, package, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
