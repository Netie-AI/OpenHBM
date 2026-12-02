#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Assert LPU mesh MVP contract is published (MVP vs deferred + Port-1 + F8)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PRIMARY = REPO_ROOT / "hw" / "ip" / "lpu_mesh" / "doc" / "lpu_mesh.md"
SIBLING = (
    REPO_ROOT / "hw" / "ip" / "hbm4_ctrl" / "doc" / "lpu_mesh_mvp_contract.md"
)

# Mesh MVP vocabulary (case-insensitive; at least one must hit).
MESH_MVP = (
    re.compile(r"\bLPU\s+mesh\s+MVP\b", re.IGNORECASE),
    re.compile(r"\bmesh\s+MVP\b", re.IGNORECASE),
)

# Port-1 / lpu / second-port attach (at least one).
PORT_ATTACH = (
    re.compile(r"port[\s_-]*1", re.IGNORECASE),
    re.compile(r"\blpu[_*]", re.IGNORECASE),
    re.compile(r"\blpu\b", re.IGNORECASE),
    re.compile(r"second[\s_-]*port", re.IGNORECASE),
)

# N>=2 or "two or more" tile/master count.
TILE_COUNT = (
    re.compile(r"N\s*>=\s*2", re.IGNORECASE),
    re.compile(r"two\s+or\s+more", re.IGNORECASE),
    re.compile(r"N\s*≥\s*2"),
)

# Deferred / not-RedMulE / not-16-tile honesty (at least one class).
DEFERRED = (
    re.compile(r"\bdeferred\b", re.IGNORECASE),
    re.compile(r"not[\s_-]*RedMulE", re.IGNORECASE),
    re.compile(r"\bRedMulE\b", re.IGNORECASE),
    re.compile(r"not[\s_-]*16[\s_-]*tile", re.IGNORECASE),
    re.compile(r"\b16[\s_-]*tile\b", re.IGNORECASE),
    re.compile(r"TileLink[\s_-]*C", re.IGNORECASE),
)

# F8 or overwrite ban pointer.
F8_OR_OVERWRITE = (
    re.compile(r"\bF8\b"),
    re.compile(
        r"overwrite.{0,80}\b(?:ban|never|reject)\b"
        r"|\b(?:ban|never|reject)\b.{0,80}overwrite",
        re.IGNORECASE | re.DOTALL,
    ),
)


def _resolve_contract() -> Path | None:
    if PRIMARY.is_file():
        return PRIMARY
    if SIBLING.is_file():
        return SIBLING
    return None


def main() -> int:
    contract = _resolve_contract()
    if contract is None:
        print(
            f"[check_lpu_mesh_mvp_contract] missing contract surface: "
            f"tried {PRIMARY.relative_to(REPO_ROOT).as_posix()} and "
            f"{SIBLING.relative_to(REPO_ROOT).as_posix()}",
            file=sys.stderr,
        )
        return 1

    text = contract.read_text(encoding="utf-8")
    rel = contract.relative_to(REPO_ROOT).as_posix()
    errors: list[str] = []

    if not any(p.search(text) for p in MESH_MVP):
        errors.append(
            f"{rel}: missing mesh MVP vocabulary "
            "(need 'LPU mesh MVP' or 'mesh MVP')"
        )

    if not any(p.search(text) for p in PORT_ATTACH):
        errors.append(
            f"{rel}: missing Port-1 / lpu / second-port attach vocabulary"
        )

    if not any(p.search(text) for p in TILE_COUNT):
        errors.append(
            f"{rel}: missing N>=2 / 'two or more' tile/master count"
        )

    if not any(p.search(text) for p in DEFERRED):
        errors.append(
            f"{rel}: missing deferred / not-RedMulE / not-16-tile honesty"
        )

    if not any(p.search(text) for p in F8_OR_OVERWRITE):
        errors.append(
            f"{rel}: missing F8 or overwrite-queue ban pointer"
        )

    if errors:
        for err in errors:
            print(f"[check_lpu_mesh_mvp_contract] FAIL: {err}", file=sys.stderr)
        return 1

    print(f"[check_lpu_mesh_mvp_contract] OK ({rel})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
