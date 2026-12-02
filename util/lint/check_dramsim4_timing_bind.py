#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Lint: VIP HBM4 ini timing stays bound to clean-room adoc citations.

Fails when:
  - required timing keys are missing from hw/vip/dramsim4/cfg/hbm4_8gbps.ini
  - ini timing values drift from scripts/patch_dramsim3_for_hbm4.py TIMING_BIND
  - README / adoc / ini lack clean-room provenance citation tokens

Does not invent JEDEC exacts. Does not paste JEDEC PDF text.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PATCH_SCRIPT = REPO_ROOT / "scripts" / "patch_dramsim3_for_hbm4.py"
VIP_CFG = REPO_ROOT / "hw" / "vip" / "dramsim4" / "cfg" / "hbm4_8gbps.ini"
VIP_README = REPO_ROOT / "hw" / "vip" / "dramsim4" / "README.md"
TIMING_ADOC = REPO_ROOT / "docs" / "spec" / "hbm4_timing.adoc"

# Tokens that must appear for clean-room provenance (ticket acceptance).
# Adoc is the source itself: require freeze / honesty markers, not self-path.
ADOC_CITATION_TOKENS = (
    "only numeric timing source",
    "[SEE-SPEC]",
)
README_CITATION_TOKENS = (
    "hbm4_timing.adoc",
    "patch_dramsim3_for_hbm4.py",
)
INI_CITATION_TOKENS = (
    "hbm4_timing.adoc",
    "[SEE-SPEC]",
)


def _load_patch_module():
    if not PATCH_SCRIPT.is_file():
        raise FileNotFoundError(f"missing patch script: {PATCH_SCRIPT}")
    spec = importlib.util.spec_from_file_location(
        "patch_dramsim3_for_hbm4", PATCH_SCRIPT
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {PATCH_SCRIPT}")
    mod = importlib.util.module_from_spec(spec)
    # Register before exec so @dataclass can resolve cls.__module__.
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _require_tokens(path: Path, tokens: tuple[str, ...], label: str) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"missing {label}: {path}"]
    # Collapse whitespace so adoc line-wraps still match multi-word tokens.
    text = " ".join(path.read_text(encoding="utf-8").split())
    for tok in tokens:
        if tok not in text:
            errors.append(f"{label} missing citation token {tok!r}: {path}")
    return errors


def main() -> int:
    errors: list[str] = []
    tag = "[check_dramsim4_timing_bind]"

    errors.extend(_require_tokens(TIMING_ADOC, ADOC_CITATION_TOKENS, "timing adoc"))
    errors.extend(_require_tokens(VIP_README, README_CITATION_TOKENS, "VIP README"))
    errors.extend(_require_tokens(VIP_CFG, INI_CITATION_TOKENS, "VIP ini"))

    try:
        patch = _load_patch_module()
    except (FileNotFoundError, ImportError) as exc:
        print(f"{tag} FAIL: {exc}", file=sys.stderr)
        return 1

    # Reuse the patch script's bind check (single source of truth).
    bind_errors = patch.check_ini(VIP_CFG)
    for err in bind_errors:
        errors.append(f"bind: {err}")

    # Required keys must be listed in the declared table (not empty).
    required = getattr(patch, "REQUIRED_TIMING_KEYS", ())
    if not required:
        errors.append("TIMING_BIND / REQUIRED_TIMING_KEYS is empty")
    else:
        # Spot-check core protocol keys agents must not drop.
        for key in ("tCK", "CL", "CWL", "tRCD", "tRP", "tRAS", "tCCDS"):
            if key not in required:
                errors.append(f"REQUIRED_TIMING_KEYS missing core key {key!r}")

    # see_spec rows must stay marked; adoc_bound tCCD_S must stay 8.
    bind = getattr(patch, "TIMING_BIND", ())
    see_spec = [b for b in bind if b.provenance == patch.PROV_SEE_SPEC]
    if not see_spec:
        errors.append("TIMING_BIND has no see_spec_bound rows (honesty lost)")
    for b in see_spec:
        if "[SEE-SPEC]" not in b.comment:
            errors.append(
                f"see_spec bind {b.ini_key} comment must contain [SEE-SPEC]"
            )
    tccds = next((b for b in bind if b.ini_key == "tCCDS"), None)
    if tccds is None or tccds.value != "8":
        errors.append("tCCDS must remain adoc_bound value 8 (SPEED_8000 floor)")

    if errors:
        for err in errors:
            print(f"{tag} FAIL: {err}", file=sys.stderr)
        return 1

    print(f"{tag} OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
