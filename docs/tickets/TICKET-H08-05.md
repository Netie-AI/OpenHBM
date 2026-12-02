---
id: TICKET-H08-05
epic: EPIC-H08
ip: hbm4_ctrl_path
status: closed
gates: G0,G5,G7,G8
---

## Problem

Even if H08-01..04 land artifacts, EPIC-H08 Mode B needs one epic-level
python surface that proves named E2E coverplan + `_scNN_` scenarios +
traceback + compliance gate still enforced — wired into
`make lint-docs`. Today lint-docs stops at H07
`check_leaf_wire_ready.py`; there is no Phase-1 E2E ready orchestrator.

Evidence:

- `Makefile` `lint-docs` — last gate is `check_leaf_wire_ready.py`; no
  `check_e2e_phase1_ready.py` (or equivalent)
- No `util/lint/check_e2e_phase1_ready.py`
- PRD-001 s4 stranger-runnable assertion has no single Mode B command
- OK residuals (H05-04/H06-04 DPI, make host-blocked, ctrl 48/50) need
  documented print — not silent pass, not new fix tickets

## Acceptance (EARS)

WHEN `python util/lint/check_e2e_phase1_ready.py` runs, THE SYSTEM SHALL
exit 0 only if (1) named Phase-1 E2E coverplan exists and is non-empty,
(2) at least one E2E `_scNN_` / `test_scNN_` scenario file exists naming
phy_shim + DRAMsim4, (3) E2E traceback surface exists (H08-03), (4)
`check_compliance_claims.py` still passes as a subprocess (gate not
weakened), AND this orchestrator SHALL be wired into `make lint-docs`
— without requiring GNU make / linked DPI on blocked hosts (honest
residual print OK). Document H05-04/H06-04 / make / ctrl 48/50 as OK
residuals. No `assert True`. No H09 start.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_e2e_phase1_ready.py
```

## Why it is not a one-liner

Must compose H08 surfaces without false-green, keep Makefile/CI honesty
on Windows, and give Mode B a single command that re-derives Phase-1
E2E readiness from disk — while leaving LPU (H09) and commercial EDA
(H12) out of scope.

## Step: 5 / 5

## Notes (implement run; leave open for verify)

- Added `util/lint/check_e2e_phase1_ready.py` (coverplan_e2e + E2E scNN
  + traceback `--e2e-only` + compliance subprocess; residual prints).
- Wired into `Makefile` `lint-docs` after H07 leaf-wire ready.
- Handoff G7 + WAVE note H08 Mode B surface; no H09 claim.
- CI: pointer comment only in `.github/workflows/lint.yml` docs-lint.
- Min verify: `python util/lint/check_e2e_phase1_ready.py` exit 0.
  Do **not** close until a different verify run.

## Agent prompt

> Implement TICKET-H08-05 for EPIC-H08. Requires H08-01..04 artifacts in
> tree (or complete any missing ones first).
>
> 1. Create `util/lint/check_e2e_phase1_ready.py` that exits 0 iff **all**
>    of:
>    - Named Phase-1 E2E coverplan present and non-empty
>    - E2E `_scNN_` / `test_scNN_` test surface naming phy_shim +
>      DRAMsim4 (file presence; do not require Verilator linked on
>      bare Windows)
>    - Traceback table / check for E2E bins present (reuse H08-03
>      surface)
>    - Subprocess `check_compliance_claims.py` exits 0 (do **not**
>      weaken it)
>    Print short OK summary + honest residuals (make sim host-blocked;
>    H05-04/H06-04 DPI; ctrl training/PMU 48/50 — do not require those
>    green for this gate).
> 2. Wire into `Makefile` `lint-docs` after H07 leaf-wire ready.
> 3. Light-update `docs/process/IP_HANDOFF_CHECKLIST.md` and/or WAVE
>    note: H08 owns Phase-1 E2E ready; do not claim LPU / H09.
> 4. Optional CI pointer comment only — no new commercial EDA jobs.
> 5. Run min verify: acceptance one-liner.
>
> Do **not** start H09. Do **not** close. Update `Step: N / 5`. After
> verify-close, epic-agent Mode B re-runs this one-liner for EPIC-H08
> completeness against PRD s4.
