"""H06-05: hbm4_phy_shim agent-eval weights discoverable without full eval.

Full ``make agent-eval PROMPT=docs/agent-prompts/hbm4_phy_shim.md`` may be
host-blocked (no GNU make / oss-cad-suite). Dry scoring path proves the IP
is in PER_IP_WEIGHTS and can reach >=80 with stub stages.
"""

from __future__ import annotations

from pathlib import Path

from tools.agent_eval.harness.scoring import (
    IpScoring,
    StageResult,
    Weights,
    weights_for,
)

PROMPT = (
    Path(__file__).resolve().parents[3]
    / "docs"
    / "agent-prompts"
    / "hbm4_phy_shim.md"
)


def test_hbm4_phy_shim_weights_registered() -> None:
    w = weights_for("hbm4_phy_shim")
    assert isinstance(w, Weights)
    assert w.lint == 10.0
    assert w.elab == 10.0
    assert w.sim_pass == 20.0
    assert w.func_cov == 20.0
    assert w.formal == 25.0
    assert w.mutation == 15.0
    # Distinct from default Weights() (sim_pass=25, formal=20).
    default = Weights()
    assert w.sim_pass != default.sim_pass or w.formal != default.formal


def test_hbm4_phy_shim_dry_score_ge_80() -> None:
    assert PROMPT.is_file(), f"missing agent prompt: {PROMPT}"
    sc = IpScoring(ip_name="hbm4_phy_shim", weights=weights_for("hbm4_phy_shim"))
    for stage in ("lint", "elab", "sim_pass", "func_cov", "formal", "mutation"):
        sc.stages.append(StageResult(stage, 1.0, "stub"))  # type: ignore[arg-type]
    assert sc.total() >= 80.0
    assert sc.passed()
