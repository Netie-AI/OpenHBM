#!/usr/bin/env python3
"""Generate or validate semiconductor verified-facts metrics from package logs.

Never invents numbers: only parses files under <package>/eval_results/ and
counts .sv lines under <package>/rtl/.

Usage:

    python -m tools.cortex_flow.gen_verified_facts --package arxiv_package --dry-run
    python -m tools.cortex_flow.gen_verified_facts --package arxiv_package --write-metrics-section
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


@dataclass
class ParsedMetrics:
    eval_score: str | None
    eval_pass: bool | None
    tests: int | None
    tests_pass: int | None
    tests_fail: int | None
    formal_pass: bool | None
    assertion_count: int | None
    rtl_files: int
    rtl_loc: int
    captured: str


def _read(path: Path) -> str:
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def parse_package(package: Path) -> ParsedMetrics:
    eval_txt = _read(package / "eval_results" / "eval_output.txt")
    sim_txt = _read(package / "eval_results" / "sim_results.txt")
    formal_txt = _read(package / "eval_results" / "formal_results.txt")
    assert_txt = _read(package / "eval_results" / "assertion_count.txt").strip()

    score_m = re.search(r"PASS\s+\S+:\s*([\d.]+)/100", eval_txt)
    if not score_m:
        score_m = re.search(r"│\s*\S+\s*│\s*([\d.]+)\s*│", eval_txt)
    eval_score = score_m.group(1) if score_m else None
    eval_pass = ("PASS" in eval_txt.splitlines()[0]) if eval_txt else None

    tests_m = re.search(
        r"TESTS=(\d+)\s+PASS=(\d+)\s+FAIL=(\d+)",
        sim_txt,
    )
    tests = int(tests_m.group(1)) if tests_m else None
    tests_pass = int(tests_m.group(2)) if tests_m else None
    tests_fail = int(tests_m.group(3)) if tests_m else None

    formal_pass = None
    if formal_txt:
        formal_pass = bool(re.search(r"DONE \(PASS", formal_txt))

    assertion_count = int(assert_txt) if assert_txt.isdigit() else None

    rtl_dir = package / "rtl"
    sv_files = sorted(rtl_dir.glob("*.sv")) if rtl_dir.is_dir() else []
    rtl_files = len(sv_files)
    rtl_loc = 0
    for f in sv_files:
        rtl_loc += sum(1 for _ in f.open(encoding="utf-8", errors="replace"))

    captured = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return ParsedMetrics(
        eval_score=eval_score,
        eval_pass=eval_pass,
        tests=tests,
        tests_pass=tests_pass,
        tests_fail=tests_fail,
        formal_pass=formal_pass,
        assertion_count=assertion_count,
        rtl_files=rtl_files,
        rtl_loc=rtl_loc,
        captured=captured,
    )


def metrics_markdown(m: ParsedMetrics, package: Path) -> str:
    rel = package.as_posix()
    lines = [
        f"Captured: {m.captured}",
        f"Domain: semiconductor",
        f"Package: {rel}",
        "",
        "## Auto-parsed metrics (do not invent beyond this block)",
        "",
        f"- **RTL `.sv` files:** {m.rtl_files} (Source: `{package.name}/rtl/`)",
        f"- **RTL source lines:** {m.rtl_loc} (Source: `wc`-equivalent over `{package.name}/rtl/*.sv`)",
    ]
    if m.tests is not None:
        lines.append(
            f"- **cocotb tests:** TESTS={m.tests} PASS={m.tests_pass} FAIL={m.tests_fail} "
            f"(Source: `{package.name}/eval_results/sim_results.txt`)"
        )
    else:
        lines.append("- **cocotb tests:** Pending (no parseable TESTS= line)")

    if m.assertion_count is not None:
        lines.append(
            f"- **Formal assertion count:** {m.assertion_count} "
            f"(Source: `{package.name}/eval_results/assertion_count.txt`)"
        )
    else:
        lines.append("- **Formal assertion count:** Pending")

    if m.formal_pass is not None:
        lines.append(
            f"- **Formal result:** {'PASS' if m.formal_pass else 'FAIL'} "
            f"(Source: `{package.name}/eval_results/formal_results.txt`)"
        )
    else:
        lines.append("- **Formal result:** Pending")

    if m.eval_score is not None:
        lines.append(
            f"- **nieda-eval:** {m.eval_score}/100 "
            f"(Source: `{package.name}/eval_results/eval_output.txt`)"
        )
    else:
        lines.append("- **nieda-eval:** Pending")

    lines.append("")
    return "\n".join(lines)


def check_parity(m: ParsedMetrics, facts_path: Path) -> list[str]:
    """Compare parsed metrics against existing 00_verified_facts.md."""
    if not facts_path.is_file():
        return [f"MISSING facts file: {facts_path}"]
    text = facts_path.read_text(encoding="utf-8", errors="replace")
    issues: list[str] = []

    def expect(label: str, value: str | int | None, patterns: list[str]) -> None:
        if value is None:
            return
        needle = str(value)
        if not any(p in text for p in patterns):
            issues.append(f"PARITY miss for {label}: expected to find one of {patterns} (value={needle})")

    if m.rtl_loc:
        expect("rtl_loc", m.rtl_loc, [str(m.rtl_loc), f"{m.rtl_loc:,}"])
    if m.rtl_files:
        expect("rtl_files", m.rtl_files, [f"{m.rtl_files} ", f"**{m.rtl_files}**"])
    if m.tests is not None:
        expect("tests", m.tests, [f"TESTS={m.tests}", f"{m.tests} directed", f"**{m.tests}**"])
    if m.assertion_count is not None:
        expect("assertions", m.assertion_count, [str(m.assertion_count)])
    if m.eval_score is not None:
        expect("eval_score", m.eval_score, [f"{m.eval_score}/100", "100.0/100", "100/100"])

    return issues


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--package",
        type=Path,
        default=REPO_ROOT / "arxiv_package",
        help="arxiv-style package directory",
    )
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="Print parsed metrics and parity check; do not write",
    )
    ap.add_argument(
        "--write-metrics-section",
        action="store_true",
        help="Write knowledge/AUTO_METRICS.md (does not overwrite narrative facts)",
    )
    args = ap.parse_args(argv)
    package = args.package if args.package.is_absolute() else REPO_ROOT / args.package

    m = parse_package(package)
    block = metrics_markdown(m, package)
    print(block)

    facts = package / "knowledge" / "00_verified_facts.md"
    issues = check_parity(m, facts)
    if issues:
        print("## Parity issues")
        for i in issues:
            print(f"- {i}")
        rc = 1
    else:
        print("## Parity: OK (parsed metrics found in 00_verified_facts.md)")
        rc = 0

    if args.write_metrics_section and not args.dry_run:
        out = package / "knowledge" / "AUTO_METRICS.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            "# Auto-generated metrics block\n\n"
            "Generated by tools.cortex_flow.gen_verified_facts. "
            "Merge into 00_verified_facts.md only after human review.\n\n"
            + block,
            encoding="utf-8",
        )
        print(f"Wrote {out}")

    # dry-run is the default smoke path; exit non-zero only on parity miss
    if args.dry_run or not args.write_metrics_section:
        return rc
    return rc


if __name__ == "__main__":
    sys.exit(main())
