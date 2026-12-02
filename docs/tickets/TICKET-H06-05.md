---
id: TICKET-H06-05
epic: EPIC-H06
ip: hbm4_phy_shim
status: closed
gates: G0,G5,G8
---

## Implement note (2026-08-05)

- Added `util/lint/check_phy_shim_ready.py`: RTL + H02 DFI pkg/params,
  doc + diagram + H02 cite, non-empty coverplan, `_scNN_` shim/DFI/DPI
  test, `fpv/*.sby`, sc10 ctrl/shim/DPI smoke **file** presence, optional
  `check_contract_freeze.py`. No linked DPI / GNU make required; prints
  honest residual. No vacuous `assert True`.
- Wired into `Makefile` `lint-docs` after H05 dramsim4 ready.
- Extended LEAF_IPS / DEFAULT_IPS in `check_ip_doc_skeleton.py`,
  `check_ip_diagrams.py`, `check_coverplan_traceback.py`; fixed phy_shim
  traceback header to `bin`.
- Added `hbm4_phy_shim` to `PER_IP_WEIGHTS` (addr_map/refresh_mgr shape) +
  `tools/agent_eval/tests/test_phy_shim_weights.py` dry path (>=80 stubs).
- Min verify: `python util/lint/check_phy_shim_ready.py` -> exit **0**.
- Residual (honest): `shared_lib_linked=0` / make sim host-blocked (H06-04).
- Leave `status: open` for a different verify-close run. Do not start H07.

## Problem

Even if H06-01..04 land artifacts, EPIC-H06 Mode B needs one epic-level
python surface that proves phy_shim tree + H02 DFI adoption + cocotb
scenario + coverplan + formal + smoke file exist together, wired into
`make lint-docs`. Today lint-docs stops at H05 `check_dramsim4_ready.py`
and LEAF_IPS / agent-eval weights do not know `hbm4_phy_shim`.

Evidence:

- `Makefile` `lint-docs` — no phy_shim ready orchestrator
- `util/lint/check_ip_doc_skeleton.py` / `check_ip_diagrams.py` /
  `check_coverplan_traceback.py` — four leafs only
- `tools/agent_eval/harness/scoring.py` `PER_IP_WEIGHTS` — may lack
  `hbm4_phy_shim` (add YAGNI weights mirroring a small leaf)
- No `util/lint/check_phy_shim_ready.py`

## Acceptance (EARS)

WHEN `python util/lint/check_phy_shim_ready.py` runs, THE SYSTEM SHALL
exit 0 only if (1) `hw/ip/hbm4_phy_shim/` RTL + doc + diagram exist,
(2) doc cites H02 DFI adoption, (3) coverplan + at least one `_scNN_`
test file exist, (4) `fpv/*.sby` exists, (5) directed smoke file for
ctrl/shim/DPI path exists, AND this orchestrator SHALL be wired into
`make lint-docs` — without requiring linked DPI / GNU make when the host
is blocked (honest residual print OK, same as H05-05).

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_phy_shim_ready.py
```

## Why it is not a one-liner

Must compose H06 surfaces, extend leaf registries carefully (so H04
checkers do not false-fail mid-wave), keep false-green ban, and give
Mode B a single python command that does not depend on WSL — while still
wiring Makefile for CI.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H06-05 for EPIC-H06. Requires H06-01..04 artifacts in
> tree (or complete any missing ones first).
>
> 1. Create `util/lint/check_phy_shim_ready.py` that exits 0 iff **all** of:
>    - `hw/ip/hbm4_phy_shim/rtl/hbm4_phy_shim.sv` exists and references
>      H02 DFI pkg/params
>    - `doc/hbm4_phy_shim.md` + `docs/diagrams/hbm4_phy_shim.mmd` exist
>    - `dv/coverplan.txt` non-empty; at least one dv test with `_scNN_` /
>      `test_scNN_` related to shim/DFI/DPI
>    - `fpv/*.sby` present
>    - Smoke path for shim<->DPI (file presence; do not require linked
>      shared lib)
>    - Optional subprocess: `check_contract_freeze.py` still exits 0
>    Print short OK summary. No `assert True`.
> 2. Wire into `Makefile` `lint-docs` after H05 dramsim4 ready.
> 3. Extend `LEAF_IPS` (or equivalent) in
>    `check_ip_doc_skeleton.py`, `check_ip_diagrams.py`, and
>    `check_coverplan_traceback.py` to include `hbm4_phy_shim` **only if**
>    those checkers will pass with H06 artifacts; fix any misses.
> 4. Add `hbm4_phy_shim` to agent-eval IP weights / discovery if required
>    for `make agent-eval IP=hbm4_phy_shim` path. Prefer a harness unit
>    test or dry scoring path if full eval is host-blocked (H03 pattern);
>    do not invent commercial EDA. Target: path exists for >=80 when
>    tools available — document residual if Windows-blocked.
> 5. Run min verify: acceptance one-liner. Capture make/sim residuals
>    honestly.
>
> Do **not** start H07. Do **not** close. Update `Step: N / 5`. After
> verify-close, epic-agent Mode B re-runs this one-liner for EPIC-H06
> completeness.
