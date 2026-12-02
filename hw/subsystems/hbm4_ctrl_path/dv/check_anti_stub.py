#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Structural anti-stub for hbm4_ctrl_path (TICKET-H07-04 / G7).

Fails if any of addr_map / ecc / refresh_mgr is absent, commented out, or
replaced by constant tie-offs on the integration ports. Runnable on bare
Windows without Verilator. Deliberate stub mutation must exit non-zero.

Usage:
  python hw/subsystems/hbm4_ctrl_path/dv/check_anti_stub.py
  python -m pytest hw/subsystems/hbm4_ctrl_path/dv/tests/test_hbm4_ctrl_path_cross_ip.py -q
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_RTL = (
    REPO_ROOT / "hw" / "subsystems" / "hbm4_ctrl_path" / "rtl" / "hbm4_ctrl_path.sv"
)

# (module type, instance name) -- must match H07-02/03 wiring.
REQUIRED_INSTANCES: tuple[tuple[str, str], ...] = (
    ("refresh_mgr", "u_refresh_mgr"),
    ("addr_map", "u_addr_map"),
    ("ecc", "u_ecc"),
)

# Port connections that prove the leaf drives the integration surface
# (not a silent assign-to-zero stub).
REQUIRED_PORT_HOOKS: tuple[str, ...] = (
    r"\.drfm_pending_o\s*\(\s*drfm_req_o\s*\)",
    r"\.ce_o\s*\(\s*ecc_ce_o\s*\)",
    r"\.ue_o\s*\(\s*ecc_ue_o\s*\)",
    r"\.rsp_valid_o\s*\(\s*am_rsp_valid_o\s*\)",
    r"\.req_valid_i\s*\(\s*am_req_valid_i\s*\)",
    r"\.act_valid_i\s*\(\s*act_valid_i\s*\)",
)

# Constant tie-offs that would false-green "wired" without a real leaf.
FORBIDDEN_TIEOFFS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(p, re.MULTILINE)
    for p in (
        r"assign\s+drfm_req_o\s*=\s*1'b0\b",
        r"assign\s+ecc_ce_o\s*=\s*1'b0\b",
        r"assign\s+ecc_ue_o\s*=\s*1'b0\b",
        r"assign\s+am_rsp_valid_o\s*=\s*1'b0\b",
        r"assign\s+am_req_ready_o\s*=\s*1'b0\b",
        r"assign\s+prac_overflow_alert_o\s*=\s*1'b0\b",
    )
)


def strip_sv_comments(text: str) -> str:
    """Remove // and /* */ comments so stubbed-out instances do not match."""
    no_block = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    return re.sub(r"//.*?$", "", no_block, flags=re.MULTILINE)


def _instance_re(module: str, inst: str) -> re.Pattern[str]:
    # refresh_mgr #(...) u_refresh_mgr (  OR  addr_map u_addr_map (
    return re.compile(
        rf"\b{re.escape(module)}\b"
        rf"(?:\s*#\s*\([\s\S]*?\))?"
        rf"\s+{re.escape(inst)}\s*\(",
        re.MULTILINE,
    )


def check_text(text: str) -> list[str]:
    """Return human-readable errors; empty list means anti-stub pass."""
    body = strip_sv_comments(text)
    errors: list[str] = []

    for module, inst in REQUIRED_INSTANCES:
        if _instance_re(module, inst).search(body) is None:
            errors.append(f"missing real instance: {module} {inst}")

    for pat in REQUIRED_PORT_HOOKS:
        if re.search(pat, body) is None:
            errors.append(f"missing live port hook: {pat}")

    for pat in FORBIDDEN_TIEOFFS:
        if pat.search(body) is not None:
            errors.append(f"forbidden constant tie-off: {pat.pattern}")

    # Honesty flag after H07-03: leafs are wired.
    if re.search(r"parameter\s+bit\s+NOT_YET_WIRED\s*=\s*1'b1\b", body):
        errors.append("NOT_YET_WIRED still 1'b1 (addr_map/ecc not claimed wired)")

    return errors


def check_file(path: Path) -> list[str]:
    if not path.is_file():
        return [f"RTL missing: {path}"]
    return check_text(path.read_text(encoding="utf-8", errors="replace"))


def mutate_stub_out(text: str, inst: str) -> str:
    """Comment out one instance block for negative-path proofs."""
    # Match from module-ish start through the named end ");" of that instance.
    # Instances end with ");" after a port list; use non-greedy to first ");".
    for module, name in REQUIRED_INSTANCES:
        if name != inst:
            continue
        pat = _instance_re(module, name)
        m = pat.search(text)
        if m is None:
            return text
        start = m.start()
        # Find matching close of the instance port list.
        depth = 0
        i = m.end() - 1  # at '('
        while i < len(text):
            ch = text[i]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    end = i + 1
                    if end < len(text) and text[end] == ";":
                        end += 1
                    stub = text[start:end]
                    commented = "\n".join(
                        f"// ANTI_STUB_MUTATION {line}" for line in stub.splitlines()
                    )
                    return text[:start] + commented + text[end:]
            i += 1
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rtl",
        type=Path,
        default=DEFAULT_RTL,
        help="Path to hbm4_ctrl_path.sv",
    )
    parser.add_argument(
        "--mutate-stub",
        choices=[name for _, name in REQUIRED_INSTANCES],
        default=None,
        help="Comment out one instance then check (expect failure)",
    )
    args = parser.parse_args(argv)

    text = args.rtl.read_text(encoding="utf-8", errors="replace") if args.rtl.is_file() else ""
    if args.mutate_stub:
        if not text:
            print(f"[anti-stub] FAIL: RTL missing: {args.rtl}", file=sys.stderr)
            return 1
        text = mutate_stub_out(text, args.mutate_stub)
        errors = check_text(text)
        if errors:
            print(
                f"[anti-stub] OK negative: stubbing {args.mutate_stub} fails as required"
            )
            for err in errors:
                print(f"  - {err}")
            return 0
        print(
            f"[anti-stub] FAIL: stubbing {args.mutate_stub} still passed (false-green)",
            file=sys.stderr,
        )
        return 1

    errors = check_file(args.rtl) if args.rtl.is_file() else [f"RTL missing: {args.rtl}"]
    if errors:
        print(f"[anti-stub] FAIL: {args.rtl}", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print(f"[anti-stub] OK: {args.rtl}")
    for module, inst in REQUIRED_INSTANCES:
        print(f"  - {module} {inst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
