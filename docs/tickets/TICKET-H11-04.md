---
id: TICKET-H11-04
epic: EPIC-H11
ip: pd
status: closed
gates: G0,G8,G9
---

## Problem

Even if H11-01..03 land artifacts, EPIC-H11 Mode B needs one epic-level
python surface that proves PD honesty contract + open-PDK path +
cross-flow delta honesty — wired into `make lint-docs` — without
weakening compliance and without claiming tapeout / H12 commercial EDA.
Today lint-docs ends at H10 mesh ready; no `check_pd_signoff_ready.py`.

Evidence:

- `Makefile` `lint-docs` — last gate is H10
  `check_lpu_mesh_mvp_ready.py`; no PD signoff ready
- No `util/lint/check_pd_signoff_ready.py`
- `docs/process/WAVE.md` / PRD pointer need Wave 6 H11 in-flight /
  Mode B surface honesty after tickets land
- OK residuals (Docker PD / SC missing / iEDA demo skip / DPI / make)
  must print, not silent-pass

## Acceptance (EARS)

WHEN `python util/lint/check_pd_signoff_ready.py` runs, THE SYSTEM
SHALL exit 0 only if (1) PD signoff / honesty contract check passes,
(2) open-PDK SC path check passes, (3) cross-flow / OpenROAD-vs-iEDA
honesty check passes, (4) `check_compliance_claims.py` still passes as
a subprocess — AND this orchestrator SHALL be wired into
`make lint-docs`. Honest residual print OK for Docker/SC/iEDA host
blocks. No `assert True`. No H12 start. No compliance unlock. No
"tapeout ready" / commercial shuttle claim from open-PDK PPA alone.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_pd_signoff_ready.py
```

## Why it is not a one-liner

Must compose H11 surfaces without false-green, keep Windows python
honesty, and give Mode B a single command — while leaving commercial
EDA (H12) and tapeout claims out of scope.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H11-04 for EPIC-H11. Requires H11-01..03 artifacts in
> tree (or complete any missing ones first). Pattern after
> `util/lint/check_lpu_mesh_mvp_ready.py`.
>
> 1. Create `util/lint/check_pd_signoff_ready.py` that exits 0 iff
>    **all** of:
>    - PD signoff contract gate green
>      (`check_pd_signoff_contract.py` or equivalent)
>    - Open-PDK path gate green (`check_pd_open_pdk_path.py`)
>    - Cross-flow honesty gate green
>      (`check_pd_cross_flow_honesty.py`)
>    - Subprocess `check_compliance_claims.py` exits 0 (do **not**
>      weaken it)
>    Print short OK summary + honest residuals (Docker/SC/iEDA demo
>    skip; H05-04/H06-04 DPI; make sim host-blocked; ctrl 48/50 — do
>    not require those green).
> 2. Wire into `Makefile` `lint-docs` after H10 mesh ready and after
>    H11-01..03 individual checks (or compose them inside ready only —
>    prefer ready as orchestrator; keep contract/path/honesty callable
>    alone).
> 3. Light-update `docs/process/IP_HANDOFF_CHECKLIST.md` and WAVE:
>    H11 owns PD signoff honesty / PPA reports; do **not** claim
>    tapeout ready or H12 commercial EDA.
> 4. Honesty: README / arch overview may say "open-PDK PPA reports /
>    OpenROAD + iEDA second-source honesty" when ready — never "full
>    JESD270-4A compliant", never "tapeout ready", never "shuttle
>    signed off from sky130 alone".
> 5. Optional CI pointer comment only — no Cadence/Synopsys jobs.
> 6. Run min verify: acceptance one-liner.
>
> Do **not** start H12. Do **not** close. Update `Step: N / 5`. After
> verify-close, epic-agent Mode B re-runs this one-liner for EPIC-H11
> completeness against PRD Wave 6 PD honesty / PPA surface.
