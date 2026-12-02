#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Assert OpenROAD-vs-iEDA cross-flow delta honesty path is published."""

from __future__ import annotations

import importlib.util
import re
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = REPO_ROOT / "docs" / "pd" / "pd_signoff_honesty.md"
DELTA = REPO_ROOT / "pd" / "sc_flows" / "cross_flow_delta.py"
IEDA = REPO_ROOT / "pd" / "sc_flows" / "ieda_sky130.py"

# OpenROAD shadow / primary vocabulary (at least one).
OPENROAD_SHADOW = (
    re.compile(r"OpenROAD\s+shadow", re.IGNORECASE),
    re.compile(r"OpenROAD[-\s]*shadow", re.IGNORECASE),
    re.compile(r"OpenROAD\s+primary", re.IGNORECASE),
    re.compile(r"Primary\s*\(OpenROAD\s+shadow\)", re.IGNORECASE),
)

# iEDA not sole signoff / second-source (at least one).
NOT_SOLE_IEDA = (
    re.compile(r"never\s+sole\s+sign[\s_-]*off", re.IGNORECASE),
    re.compile(r"not\s+sole\s+sign[\s_-]*off", re.IGNORECASE),
    re.compile(r"iEDA\s+second[\s_-]*source", re.IGNORECASE),
    re.compile(r"second[\s_-]*source.{0,40}\biEDA\b", re.IGNORECASE | re.DOTALL),
    re.compile(r"sole[\s_-]*iEDA", re.IGNORECASE),
)

# Delta tool vocabulary (at least one).
DELTA_VOCAB = (
    re.compile(r"cross_flow_delta", re.IGNORECASE),
    re.compile(r"\bcross[\s_-]*flow\s+delta\b", re.IGNORECASE),
    re.compile(r"\bdelta\b.{0,40}\b(?:report|path|PPA)\b", re.IGNORECASE | re.DOTALL),
)


def _fail(msg: str) -> int:
    print(f"[check_pd_cross_flow_honesty] FAIL: {msg}", file=sys.stderr)
    return 1


def _load_delta_module():
    spec = importlib.util.spec_from_file_location(
        "openhbm_cross_flow_delta", DELTA
    )
    if spec is None or spec.loader is None:
        return None, "importlib could not load module spec"
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as exc:  # noqa: BLE001 -- surface import errors to lint
        return None, f"import failed: {exc}"
    return mod, None


def _dry_run_empty(mod) -> str | None:
    """Call discover/render on empty artefacts; must not crash."""
    try:
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp)
            table = mod.discover(empty)
            md, bad = mod.render(table, 10.0)
            if not isinstance(md, str):
                return "render() did not return markdown str"
            if not isinstance(bad, int):
                return "render() did not return int bad-count"
    except Exception as exc:  # noqa: BLE001
        return f"empty-artefact dry-run crashed: {exc}"
    return None


def main() -> int:
    errors: list[str] = []

    delta_rel = DELTA.relative_to(REPO_ROOT).as_posix()
    ieda_rel = IEDA.relative_to(REPO_ROOT).as_posix()
    contract_rel = CONTRACT.relative_to(REPO_ROOT).as_posix()

    if not DELTA.is_file():
        errors.append(f"missing delta module: {delta_rel}")
    if not IEDA.is_file():
        errors.append(f"missing iEDA second-source flow: {ieda_rel}")
    if not CONTRACT.is_file():
        errors.append(f"missing honesty contract: {contract_rel}")

    if errors:
        for err in errors:
            print(f"[check_pd_cross_flow_honesty] FAIL: {err}", file=sys.stderr)
        return 1

    mod, import_err = _load_delta_module()
    if mod is None:
        return _fail(f"{delta_rel}: {import_err}")
    if not callable(getattr(mod, "main", None)):
        return _fail(f"{delta_rel}: missing main() / CLI entry")
    if not callable(getattr(mod, "discover", None)):
        return _fail(f"{delta_rel}: missing discover()")
    if not callable(getattr(mod, "render", None)):
        return _fail(f"{delta_rel}: missing render()")

    dry_err = _dry_run_empty(mod)
    if dry_err is not None:
        return _fail(f"{delta_rel}: {dry_err}")

    text = CONTRACT.read_text(encoding="utf-8")

    if not any(p.search(text) for p in OPENROAD_SHADOW):
        errors.append(
            f"{contract_rel}: missing OpenROAD shadow / primary vocabulary"
        )
    if not any(p.search(text) for p in NOT_SOLE_IEDA):
        errors.append(
            f"{contract_rel}: missing not-sole-iEDA / second-source vocabulary"
        )
    if not any(p.search(text) for p in DELTA_VOCAB):
        errors.append(
            f"{contract_rel}: missing cross_flow_delta / delta vocabulary"
        )

    if errors:
        for err in errors:
            print(f"[check_pd_cross_flow_honesty] FAIL: {err}", file=sys.stderr)
        return 1

    print(
        f"[check_pd_cross_flow_honesty] OK ({contract_rel}; "
        f"delta={delta_rel}; ieda={ieda_rel}; empty dry-run ok)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
