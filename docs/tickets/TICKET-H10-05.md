---
id: TICKET-H10-05
epic: EPIC-H10
ip: lpu_mesh
status: closed
gates: G0,G5,G7,G8
---

## Problem

Even if H10-01..04 land artifacts, EPIC-H10 Mode B needs one epic-level
python surface that proves mesh MVP contract + stub master + N>=2 mesh
+ coverplan/`_scNN_` — wired into `make lint-docs` — without weakening
compliance and without claiming production RedMulE fabric or H11 PD.
Today lint-docs ends at H09 `check_lpu_axi_qos_ready.py`.

Evidence:

- `Makefile` `lint-docs` — last Wave-5 gate is
  `check_lpu_axi_qos_ready.py`; no `check_lpu_mesh_mvp_ready.py`
- No `util/lint/check_lpu_mesh_mvp_ready.py`
- `docs/process/WAVE.md` / PRD pointer need H10 in-flight / Mode B
  surface honesty after tickets land
- OK residuals (DPI / make / ctrl 48/50) must print, not silent-pass

## Acceptance (EARS)

WHEN `python util/lint/check_lpu_mesh_mvp_ready.py` runs, THE SYSTEM
SHALL exit 0 only if (1) mesh MVP contract check passes
(`check_lpu_mesh_mvp_contract.py` or equivalent), (2) stub LPU master
RTL exists, (3) mesh top / N>=2 generate evidence exists, (4) named
H10 mesh coverplan + `_scNN_` surface exist, (5)
`check_compliance_claims.py` still passes as a subprocess — AND this
orchestrator SHALL be wired into `make lint-docs`. Honest residual
print OK for make/DPI host blocks. No `assert True`. No H11 start. No
compliance unlock. No production-mesh claim.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_lpu_mesh_mvp_ready.py
```

## Why it is not a one-liner

Must compose H10 surfaces without false-green, keep Windows python
honesty, and give Mode B a single command — while leaving PD (H11) and
commercial EDA (H12) out of scope.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H10-05 for EPIC-H10. Requires H10-01..04 artifacts in
> tree (or complete any missing ones first). Pattern after
> `util/lint/check_lpu_axi_qos_ready.py`.
>
> 1. Create `util/lint/check_lpu_mesh_mvp_ready.py` that exits 0 iff
>    **all** of:
>    - Mesh MVP contract gate green
>    - Stub LPU master RTL present under `hw/ip/lpu_mesh/rtl/`
>    - Mesh top / N>=2 generate evidence present
>    - Named H10 coverplan + `_scNN_` / `test_scNN_` surface
>    - Subprocess `check_compliance_claims.py` exits 0 (do **not**
>      weaken it)
>    Print short OK summary + honest residuals (make sim host-blocked;
>    H05-04/H06-04 DPI; ctrl 48/50 — do not require those green).
> 2. Wire into `Makefile` `lint-docs` after H09 LPU AXI QoS ready.
> 3. Light-update `docs/process/IP_HANDOFF_CHECKLIST.md` and WAVE:
>    H10 owns mesh MVP ready; do **not** claim RedMulE / 16-tile fabric
>    or H11 PD.
> 4. Honesty: README / arch overview may say "minimal LPU mesh
>    exercises Port-1" when ready — never "full JESD270-4A compliant",
>    never "production accel_core done".
> 5. Optional CI pointer comment only — no commercial EDA jobs.
> 6. Run min verify: acceptance one-liner.
>
> Do **not** start H11. Do **not** close. Update `Step: N / 5`. After
> verify-close, epic-agent Mode B re-runs this one-liner for EPIC-H10
> completeness against PRD Wave 5 mesh MVP.
