"""Cocotb simulation stage.

Invokes `make -C hw/ip/<ip>/dv` which is expected to honour:
  - SIM=verilator|icarus
  - COCOTB_RESULTS_FILE
  - WAVES=1 to dump VCD
"""

from __future__ import annotations

import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from ..scoring import StageResult
from .common import StageContext, have, run


def _parse_results(results_xml: Path) -> tuple[int, int]:
    """Return (passed, total)."""
    if not results_xml.exists():
        return 0, 0
    tree = ET.parse(results_xml)
    root = tree.getroot()
    total = 0
    failed = 0
    for ts in root.iter("testsuite"):
        total += int(ts.get("tests", "0"))
        failed += int(ts.get("failures", "0"))
        failed += int(ts.get("errors", "0"))
    if total > 0:
        return total - failed, total

    # Cocotb/pytest JUnit often emits <testcase> rows without testsuite counters.
    cases = list(root.iter("testcase"))
    if not cases:
        return 0, 0
    total = len(cases)
    failed = 0
    for tc in cases:
        bad = bool(list(tc.iter("failure")) or list(tc.iter("error")))
        st = (tc.get("status") or "").lower()
        if st in ("fail", "failed", "error"):
            bad = True
        if bad:
            failed += 1
    return total - failed, total


def stage_sim(ctx: StageContext, simulator: str = "verilator") -> StageResult:
    dv_dir = ctx.ip_dir / "dv"
    if not (dv_dir / "Makefile").exists():
        return StageResult("sim_pass", 0.0, "no dv/Makefile")

    if simulator == "verilator" and not have("verilator"):
        return StageResult("sim_pass", 0.0, "verilator missing")
    if simulator == "icarus" and not have("iverilog"):
        return StageResult("sim_pass", 0.0, "iverilog missing")

    env = os.environ.copy()
    env["SIM"] = simulator
    # Some IP DV Makefiles ignore COCOTB_RESULTS_FILE and always emit into dv/.
    # Prefer the canonical dv/results.xml so sim_pass can reliably locate results.
    results = dv_dir / "results.xml"
    env["COCOTB_RESULTS_FILE"] = str(results)

    rc, out, err = run(
        ["make", "-C", str(dv_dir)],
        cwd=ctx.work,
        env=env,
        # Verilator compile + full cocotb regression can exceed 30 min on WSL/C: or CI.
        timeout=3600,
    )
    passed, total = _parse_results(results)
    n_case = len(list(ET.parse(results).getroot().iter("testcase"))) if results.exists() else 0
    if total == 0:
        # Fallback: cocotb regression table uses "** <module>.<test> ... PASS|FAIL".
        blob = out + err
        passed = len(re.findall(r"\*\*\s+[\w.]+\s+PASS\b", blob))
        failed = len(re.findall(r"\*\*\s+[\w.]+\s+FAIL\b", blob))
        total = passed + failed
    if total == 0:
        return StageResult(
            "sim_pass",
            0.0,
            f"no tests reported (results={results}, testcase_nodes={n_case})",
        )
    score = passed / total
    return StageResult(
        "sim_pass",
        score,
        f"{passed}/{total} passed under {simulator} (rc={rc}); "
        f"results={results.name}; testcase_nodes={n_case}",
    )


def _coverplan_required_bins(coverplan: Path) -> set[str]:
    return {
        ln.strip()
        for ln in coverplan.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    }


# H03-02 false-green gate choice:
# - Empty coverplan -> func_cov hard_fail (score 0).
# - Vacuous assert True/1 in dv/tests -> separate dv_hygiene stage (weight 0,
#   hard_fail only) so the check runs without Verilator/sim_pass coupling.
_VACUOUS_ASSERT_RE = re.compile(r"^\s*assert\s+(?:True|1)\b")


def stage_dv_hygiene(ctx: StageContext) -> StageResult:
    """Scan dv/tests for vacuous ``assert True`` / ``assert 1`` false-greens."""
    tests_dir = ctx.ip_dir / "dv" / "tests"
    if not tests_dir.is_dir():
        return StageResult("dv_hygiene", 1.0, "no dv/tests")

    hits: list[str] = []
    for py in sorted(tests_dir.rglob("*.py")):
        text = py.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), start=1):
            code = line.split("#", 1)[0]
            if _VACUOUS_ASSERT_RE.search(code):
                rel = py.relative_to(ctx.ip_dir)
                hits.append(f"{rel}:{lineno}")
    if hits:
        shown = ", ".join(hits[:5])
        extra = f" (+{len(hits) - 5} more)" if len(hits) > 5 else ""
        return StageResult(
            "dv_hygiene",
            0.0,
            f"vacuous assert True/1 in {shown}{extra}",
            hard_fail=True,
        )
    return StageResult("dv_hygiene", 1.0, "no vacuous asserts in dv/tests")


def stage_func_cov(ctx: StageContext) -> StageResult:
    """Read the cocotb-coverage XML if present and convert to a fraction.

    Self-emitted coverage that only lists already-hit bins scores ~1.0 by
    construction. Gate on a minimum bin count and an optional coverplan of
    required bin names (dv/coverplan.txt, one `coverpoint.bin` per line).
    """
    # Missing coverplan.txt stays a soft penalty (sparse/self-score caps below).
    coverplan = ctx.ip_dir / "dv" / "coverplan.txt"
    if coverplan.exists():
        required_early = _coverplan_required_bins(coverplan)
        if not required_early:
            return StageResult(
                "func_cov", 0.0, "empty coverplan.txt", hard_fail=True
            )

    cov_file = ctx.ip_dir / "dv" / "coverage.xml"
    if not cov_file.exists():
        cov_file = ctx.work / "coverage.xml"
    if not cov_file.exists():
        return StageResult("func_cov", 0.0, "no coverage.xml")

    tree = ET.parse(cov_file)
    root = tree.getroot()
    total_pts = 0
    hit_pts = 0
    hit_names: set[str] = set()
    for cp in root.iter("coverpoint"):
        cp_name = cp.get("name", "")
        for bin_ in cp.iter("bin"):
            total_pts += 1
            bname = bin_.get("name", "")
            hits = int(bin_.get("hits", "0"))
            if hits > 0:
                hit_pts += 1
                hit_names.add(f"{cp_name}.{bname}")
    if total_pts == 0:
        return StageResult("func_cov", 0.0, "no coverpoints declared")

    if coverplan.exists():
        required = _coverplan_required_bins(coverplan)
        matched = len(required & hit_names)
        fraction = matched / len(required)
        return StageResult(
            "func_cov",
            fraction,
            f"coverplan {matched}/{len(required)} required bins "
            f"(xml {hit_pts}/{total_pts} self-reported)",
        )

    # No coverplan: penalize sparse self-touch XML (typical false-green).
    min_bins = 8
    if total_pts < min_bins:
        fraction = hit_pts / min_bins
        return StageResult(
            "func_cov",
            fraction,
            f"sparse coverage.xml {total_pts}<{min_bins} bins "
            f"({hit_pts} hit); add dv/coverplan.txt",
        )
    if hit_pts == total_pts:
        # All listed bins hit with no declared plan -> suspicious self-score.
        fraction = min(1.0, hit_pts / (total_pts + min_bins))
        return StageResult(
            "func_cov",
            fraction,
            f"{hit_pts}/{total_pts} bins hit but no coverplan "
            f"(capped to {fraction * 100:.1f}%)",
        )
    fraction = hit_pts / total_pts
    return StageResult(
        "func_cov", fraction, f"{hit_pts}/{total_pts} bins hit ({fraction * 100:.1f}%)"
    )
