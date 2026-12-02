"""H03-04: coverplan hit -> func_cov 1.0 and total >=80 with stub stages.

No Verilator / make required. Uses ecc bin names from hw/ip/ecc/dv/coverplan.txt.
"""

from __future__ import annotations

from pathlib import Path

from tools.agent_eval.harness.scoring import IpScoring, StageResult, Weights
from tools.agent_eval.harness.stages.common import StageContext
from tools.agent_eval.harness.stages.sim import stage_func_cov

REPO_ROOT = Path(__file__).resolve().parents[3]
ECC_COVERPLAN = REPO_ROOT / "hw" / "ip" / "ecc" / "dv" / "coverplan.txt"

# Same required bins as hw/ip/ecc/dv/coverplan.txt (non-comment lines).
ECC_BINS = (
    "ecc_mode.clean_roundtrip",
    "ecc_mode.single_bit",
    "ecc_mode.single_symbol",
    "ecc_mode.double_symbol",
    "ecc_mode.ecc_parity_bit",
)


def _write_coverplan(ip_dir: Path) -> None:
    src = ECC_COVERPLAN.read_text(encoding="utf-8")
    (ip_dir / "dv").mkdir(parents=True, exist_ok=True)
    (ip_dir / "dv" / "coverplan.txt").write_text(src, encoding="utf-8")


def _write_coverage_xml(ip_dir: Path, bin_names: tuple[str, ...], *, hits: int = 1) -> None:
    """Emit minimal coverage.xml with coverpoint.bin names and hit counts."""
    by_cp: dict[str, list[str]] = {}
    for full in bin_names:
        cp_name, _, bname = full.partition(".")
        by_cp.setdefault(cp_name, []).append(bname)

    lines = ["<?xml version='1.0' encoding='utf-8'?>", "<coverage>"]
    for cp_name, bins in by_cp.items():
        lines.append(f'  <coverpoint name="{cp_name}">')
        for bname in bins:
            lines.append(f'    <bin name="{bname}" hits="{hits}" />')
        lines.append("  </coverpoint>")
    lines.append("</coverage>")
    (ip_dir / "dv" / "coverage.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _ctx(ip_dir: Path) -> StageContext:
    return StageContext(
        ip_name="ecc",
        ip_dir=ip_dir,
        work=ip_dir / "dv",
        repo_root=REPO_ROOT,
    )


def test_coverplan_all_bins_hit_yields_func_cov_1(tmp_path: Path) -> None:
    assert ECC_COVERPLAN.is_file()
    _write_coverplan(tmp_path)
    _write_coverage_xml(tmp_path, ECC_BINS, hits=1)

    result = stage_func_cov(_ctx(tmp_path))
    assert result.hard_fail is False
    assert result.score_unit == 1.0
    assert "coverplan" in result.detail
    assert f"{len(ECC_BINS)}/{len(ECC_BINS)}" in result.detail


def test_coverplan_full_hit_plus_stubs_total_ge_80(tmp_path: Path) -> None:
    _write_coverplan(tmp_path)
    _write_coverage_xml(tmp_path, ECC_BINS, hits=1)
    func = stage_func_cov(_ctx(tmp_path))
    assert func.score_unit == 1.0

    # mutation omitted (optional per ticket); stubs at 1.0, no hard_fail.
    sc = IpScoring(ip_name="ecc", weights=Weights())
    for stage in ("lint", "elab", "sim_pass", "formal"):
        sc.stages.append(StageResult(stage, 1.0, "stub"))  # type: ignore[arg-type]
    sc.stages.append(func)

    assert sc.total() >= 80.0
    assert sc.passed()


def test_coverplan_missing_bin_func_cov_below_1(tmp_path: Path) -> None:
    _write_coverplan(tmp_path)
    incomplete = ECC_BINS[:-1]  # omit ecc_mode.ecc_parity_bit
    _write_coverage_xml(tmp_path, incomplete, hits=1)

    result = stage_func_cov(_ctx(tmp_path))
    assert result.hard_fail is False
    assert result.score_unit < 1.0
    assert result.score_unit == (len(incomplete) / len(ECC_BINS))
    assert "coverplan" in result.detail
    assert f"{len(incomplete)}/{len(ECC_BINS)}" in result.detail
