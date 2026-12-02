---
id: TICKET-H03-02
epic: EPIC-H03
ip: docs-only
status: closed
gates: G5
---

## Problem

Agent-eval `stage_func_cov` returns score 0.0 for an empty `coverplan.txt`
but does **not** set `hard_fail=True`, so other stages can still push the
weighted total above 80. There is **no** scan for vacuous `assert True` /
`assert 1` in leaf `dv/tests/`. The false-green finding required hard-fail
keywords and a gate that cannot green on soft benches.

Evidence:

- `tools/agent_eval/harness/stages/sim.py:128-136` — empty coverplan ->
  `StageResult("func_cov", 0.0, ...)` without `hard_fail=True`
- `tools/agent_eval/harness/scoring.py:52-54` — hard_fail only zeroes total
  when `hard_fail and score_unit < 1.0`
- No `assert True` grep stage under `tools/agent_eval/harness/`
- Cite: Cortex `2026-08-03_openhbm-jesd-falsegreen.md`

## Acceptance (EARS)

WHEN the harness evaluates an intentional false-green fixture that contains
`assert True` in a cocotb test and/or an empty `dv/coverplan.txt`, THE
SYSTEM SHALL set a hard_fail stage and produce total score 0 (or exit
non-zero from the fixture runner), AND a unit test under
`tools/agent_eval/` SHALL prove that fixture fails the gate without
requiring a full leaf `make agent-eval` on a sim-less host.

## Acceptance one-liner (for verify run)

```bash
python -m pytest tools/agent_eval/tests/test_false_green_hard_fail.py -q
```

## Why it is not a one-liner

Must change scoring semantics (hard_fail vs soft zero), add a scan stage or
func_cov flag, ship a fixture that is **supposed** to fail, and unit-test
the fail path so CI/host without Verilator still proves the gate.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H03-02 for EPIC-H03. Read `tools/agent_eval/harness/stages/sim.py`,
> `scoring.py`, `run.py`, and the false-green finding.
>
> 1. Hard-fail empty coverplan: when `dv/coverplan.txt` exists but has zero
>    non-comment required bins, `stage_func_cov` MUST return
>    `hard_fail=True` (score 0). Prefer also hard-fail when coverplan is
>    **missing** for leaf IPs under `hw/ip/` that already have `dv/Makefile`
>    — if that is too broad for one ticket, hard-fail empty-only and document
>    missing-coverplan as soft penalty (existing behaviour) in a one-line
>    comment. YAGNI: empty + assert-True is the epic acceptance.
> 2. Add an `assert True` / `assert 1` / bare `assert True  #` scan over
>    `ctx.ip_dir/dv/tests/**/*.py` (regex, skip comments carefully enough to
>    catch the common false-green). On hit: emit a stage result with
>    `hard_fail=True` and score 0 (new stage id is OK if you extend
>    `StageId` + Weights with weight 0 or fold into `sim_pass` / `func_cov`
>    — prefer a small `dv_hygiene` stage with weight 0 that only hard_fails,
>    or fold into sim_pass hard_fail). Document the choice in a 3-line
>    comment in `sim.py` or `run.py`.
> 3. Ship fixture tree e.g.
>    `tools/agent_eval/fixtures/false_green_empty_coverplan/` and/or
>    `.../false_green_assert_true/` with minimal `dv/tests/*.py` and
>    empty/bad coverplan. Fixture is **not** a real IP under `hw/ip/`.
> 4. Unit tests in `tools/agent_eval/tests/test_false_green_hard_fail.py`:
>    - construct `StageContext` pointing at the fixture (or call scan /
>      `stage_func_cov` directly)
>    - assert `hard_fail` is True and `IpScoring.total() == 0` when other
>      stages are perfect stubs
>    - assert a clean tiny coverplan + no `assert True` does **not**
>      hard_fail from these checks alone
>    Prefer pure unit tests; do **not** require Verilator/`make`.
> 5. Do not weaken weights to pass real leaves. Do not close. Update
>    `Step: N / 5`.
>
> Min verify: acceptance one-liner only (pytest). Full `make agent-eval` is
> out of scope for this ticket (see H03-04).
