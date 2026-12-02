#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Assert dual-AXI / LPU Port-1 contract + F8 overwrite-queue ban stay published."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = REPO_ROOT / "hw" / "ip" / "hbm4_ctrl" / "doc"
SIBLING = DOC_DIR / "axi4_dual_port_contract.md"
FRONTEND = DOC_DIR / "axi4_frontend_contract.md"

# Second / LPU / port-1 vocabulary (case-insensitive; at least one must hit).
PORT_VOCAB = (
    re.compile(r"\bLPU\b", re.IGNORECASE),
    re.compile(r"port[\s_-]*1", re.IGNORECASE),
    re.compile(r"second[\s_-]*(?:AXI|port)", re.IGNORECASE),
    re.compile(r"dual[\s_-]*AXI", re.IGNORECASE),
)

SUBSET_MARKERS = ("INCR", "DECERR")

QOS_MARKERS = (
    re.compile(r"\bQoS\b", re.IGNORECASE),
    re.compile(r"qos_class", re.IGNORECASE),
)

# overwrite + ban/never/reject (F8 anti-stomp law).
OVERWRITE_BAN = re.compile(
    r"overwrite.{0,80}\b(?:ban|never|reject)\b"
    r"|\b(?:ban|never|reject)\b.{0,80}overwrite",
    re.IGNORECASE | re.DOTALL,
)


def _resolve_contract() -> Path | None:
    if SIBLING.is_file():
        return SIBLING
    if FRONTEND.is_file():
        return FRONTEND
    return None


def main() -> int:
    contract = _resolve_contract()
    if contract is None:
        print(
            f"[check_dual_axi_contract] missing contract surface: "
            f"tried {SIBLING.relative_to(REPO_ROOT).as_posix()} and "
            f"{FRONTEND.relative_to(REPO_ROOT).as_posix()}",
            file=sys.stderr,
        )
        return 1

    text = contract.read_text(encoding="utf-8")
    rel = contract.relative_to(REPO_ROOT).as_posix()
    errors: list[str] = []

    if not any(p.search(text) for p in PORT_VOCAB):
        errors.append(
            f"{rel}: missing second/LPU/port-1 vocabulary "
            "(need LPU, port-1, second AXI/port, or dual-AXI)"
        )

    for marker in SUBSET_MARKERS:
        if marker not in text:
            errors.append(f"{rel}: missing subset marker {marker}")

    if not any(p.search(text) for p in QOS_MARKERS):
        errors.append(f"{rel}: missing QoS / qos_class vocabulary")

    if not OVERWRITE_BAN.search(text):
        errors.append(
            f"{rel}: missing overwrite-queue ban phrase "
            "(need 'overwrite' near 'ban' / 'never' / 'reject')"
        )

    if errors:
        for err in errors:
            print(f"[check_dual_axi_contract] FAIL: {err}", file=sys.stderr)
        return 1

    print(f"[check_dual_axi_contract] OK ({rel})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
