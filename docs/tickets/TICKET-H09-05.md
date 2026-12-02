---
id: TICKET-H09-05
epic: EPIC-H09
ip: hbm4_ctrl
status: closed
gates: G0,G5,G7,G8
---

## Problem

Even if H09-01..04 land artifacts, EPIC-H09 Mode B needs one epic-level
python surface that proves dual-AXI contract + dual slave RTL +
anti-stomp evidence + QoS coverplan/`_scNN_` — wired into
`make lint-docs` — without weakening the compliance-claim gate and
without claiming H10 mesh. Today lint-docs ends at Phase-1 E2E ready
(`check_e2e_phase1_ready.py`); there is no LPU/QoS ready orchestrator.

Evidence:

- `Makefile` `lint-docs` — last Wave-4 gate is
  `check_e2e_phase1_ready.py`; no `check_lpu_axi_qos_ready.py`
- No `util/lint/check_lpu_axi_qos_ready.py`
- `docs/process/WAVE.md` / PRD pointer still need Wave-5 in-flight
  honesty after tickets land (this ticket updates Mode B surface)
- OK residuals (DPI / make / ctrl 48/50) must print, not silent-pass

## Acceptance (EARS)

WHEN `python util/lint/check_lpu_axi_qos_ready.py` runs, THE SYSTEM
SHALL exit 0 only if (1) dual-AXI / F8 contract check passes
(`check_dual_axi_contract.py` or equivalent), (2) RTL evidence of two
AXI slave surfaces exists, (3) anti-overwrite / stomp QoS evidence
exists (test or contract+rtl tokens), (4) named H09 QoS coverplan +
`_scNN_` surface exist, (5) `check_compliance_claims.py` still passes
as a subprocess — AND this orchestrator SHALL be wired into
`make lint-docs`. Honest residual print OK for make/DPI host blocks.
No `assert True`. No H10 start. No compliance unlock.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_lpu_axi_qos_ready.py
```

## Why it is not a one-liner

Must compose H09 surfaces without false-green, keep Windows python
honesty, and give Mode B a single command — while leaving mesh (H10)
and commercial EDA (H12) out of scope.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H09-05 for EPIC-H09. Requires H09-01..04 artifacts in
> tree (or complete any missing ones first).
>
> 1. Create `util/lint/check_lpu_axi_qos_ready.py` that exits 0 iff
>    **all** of:
>    - Dual-AXI contract gate green (call
>      `check_dual_axi_contract.py` or inline equivalent checks)
>    - Dual `hbm4_ctrl_axi4_slave` (or documented dual surface) present
>    - Anti-overwrite/stomp QoS evidence present
>    - Named H09 QoS coverplan + `_scNN_` / `test_scNN_` surface
>    - Subprocess `check_compliance_claims.py` exits 0 (do **not**
>      weaken it)
>    Print short OK summary + honest residuals (make sim host-blocked;
>    H05-04/H06-04 DPI; ctrl 48/50 — do not require those green).
> 2. Wire into `Makefile` `lint-docs` after Phase-1 E2E ready.
> 3. Light-update `docs/process/IP_HANDOFF_CHECKLIST.md` and/or WAVE:
>    H09 owns dual-AXI QoS ready; do **not** claim H10 mesh.
> 4. Honesty: README / arch overview may say "second AXI + QoS
>    attach" when ready — never "full JESD270-4A compliant", never
>    "LPU mesh done".
> 5. Optional CI pointer comment only — no commercial EDA jobs.
> 6. Run min verify: acceptance one-liner.
>
> Do **not** start H10. Do **not** close. Update `Step: N / 5`. After
> verify-close, epic-agent Mode B re-runs this one-liner for EPIC-H09
> completeness against PRD Wave 5 / F8.
