"""Unit tests for H03-02 false-green hard-fail gates (no Verilator required)."""

from __future__ import annotations

from pathlib import Path

from tools.agent_eval.harness.scoring import IpScoring, StageResult, Weights
from tools.agent_eval.harness.stages.common import StageContext
from tools.agent_eval.harness.stages.sim import stage_dv_hygiene, stage_func_cov

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
REPO_ROOT = Path(__file__).resolve().parents[3]


def _ctx(fixture_name: str) -> StageContext:
    ip_dir = FIXTURES / fixture_name
    return StageContext(
        ip_name=fixture_name,
        ip_dir=ip_dir,
        work=ip_dir / "dv",
        repo_root=REPO_ROOT,
    )


def _scoring_with_perfect_stubs(*extra: StageResult) -> IpScoring:
    """Other stages perfect; hygiene/func_cov under test decide the total."""
    sc = IpScoring(ip_name="fixture", weights=Weights())
    for stage in ("lint", "elab", "sim_pass", "formal", "mutation"):
        sc.stages.append(StageResult(stage, 1.0, "stub"))  # type: ignore[arg-type]
    sc.stages.extend(extra)
    return sc


def test_empty_coverplan_hard_fail_zeroes_total() -> None:
    result = stage_func_cov(_ctx("false_green_empty_coverplan"))
    assert result.hard_fail is True
    assert result.score_unit == 0.0
    assert "empty coverplan" in result.detail
    sc = _scoring_with_perfect_stubs(result, StageResult("dv_hygiene", 1.0))
    assert sc.total() == 0.0


def test_assert_true_hard_fail_zeroes_total() -> None:
    result = stage_dv_hygiene(_ctx("false_green_assert_true"))
    assert result.hard_fail is True
    assert result.score_unit == 0.0
    assert "vacuous assert" in result.detail
    # Coverplan itself is fine; only hygiene hard-fails.
    cov = stage_func_cov(_ctx("false_green_assert_true"))
    assert cov.hard_fail is False
    sc = _scoring_with_perfect_stubs(cov, result)
    assert sc.total() == 0.0


def test_clean_coverplan_and_asserts_do_not_hard_fail() -> None:
    ctx = _ctx("clean_dv_hygiene")
    cov = stage_func_cov(ctx)
    hyg = stage_dv_hygiene(ctx)
    assert cov.hard_fail is False
    assert hyg.hard_fail is False
    assert hyg.score_unit == 1.0
    sc = _scoring_with_perfect_stubs(cov, hyg)
    assert sc.total() > 0.0
    assert sc.total() >= 80.0
