---
id: TICKET-H06-04
epic: EPIC-H06
ip: hbm4_phy_shim
status: verify
gates: G0,G8
---

## Problem

PRD-001 EPIC-H06 acceptance is **ctrl <-> phy_shim <-> DRAMsim4 smoke
green**, not shim-in-isolation alone. H05 shipped
`test_sc40_dramsim4_dpi_tick` against ctrl DPI ctypes **and** asserts
`hbm4_phy_shim` must **not** exist — that anti-presence check becomes a
false gate the moment H06-01 lands and must be replaced by a real bridge
smoke.

Evidence:

- `hw/ip/hbm4_ctrl/dv/tests/test_dramsim4_dpi_smoke.py:66-67` — asserts
  phy_shim path does **not** exist (H05 deferral)
- No test drives ctrl DFI outs into `hbm4_phy_shim` then into DRAMsim4
  DPI cmd vocabulary
- Host may lack g++ / GNU make / WSL (`shared_lib_linked=0`, H05-04
  residual) — smoke must stay honest (skip with residual, never stub-as-pass)

## Acceptance (EARS)

WHEN the directed H06 smoke runs, THE SYSTEM SHALL exercise a path that
names all three of ctrl, `hbm4_phy_shim`, and DRAMsim4 DPI (not the
Python stub alone as the claimed BFM), AND the old H05 "phy_shim must
not exist" assertion SHALL be removed or inverted — AND if the DPI
shared library cannot load on the host, the node SHALL `pytest.skip` with
an explicit H06-04 residual (mirroring H05-04), never `assert True` or
silent stub-as-green.

## Acceptance one-liner (for verify run)

```bash
python -m pytest hw/ip/hbm4_phy_shim/dv/tests/ -q -k "sc and (shim or dramsim or dpi or bridge)" --tb=no
```

(Adjust `-k` to the real `test_scNN_*` name. Expect pass **or** 1 skip
with residual text mentioning shared lib / toolchain; exit 0. Also:
`python -c` grep that `test_dramsim4_dpi_smoke.py` no longer requires
phy_shim absence.)

## Why it is not a one-liner

Must retire the H05 anti-presence assert, wire three components without
doing H07 leaf integration, and keep host residuals honest so Mode B can
COMPLETE without inventing a C++ toolchain on Windows.

## Step: 5 / 5

## Residual (implementation; leave open for verify run)

- Host: `shared_lib_linked=0` -> `test_sc10_ctrl_shim_dramsim4_bridge` honest
  `pytest.skip` with TICKET-H06-04 residual text (exit 0).
- Do **not** close until a different run re-verifies acceptance one-liner +
  anti-presence retired in `test_dramsim4_dpi_smoke.py`.


## Agent prompt

> Implement TICKET-H06-04 for EPIC-H06. Requires H06-01..03 + H05 DPI
> artifacts. Read EPIC-H06, this ticket, `test_dramsim4_dpi_smoke.py`,
> `hw/vip/dramsim4/python/dramsim4_dpi.py`, and shim RTL/doc. Laptop-ASCII
> only. No H07 leaf wiring. No compliance claim. No commercial EDA.
>
> 1. Remove or invert the H05 assert that `hw/ip/hbm4_phy_shim` must not
>    exist in `test_dramsim4_dpi_smoke.py` (and any twin checks in H05
>    lint scripts that still ban the directory — leave H02 freeze to the
>    flipped H06-01 behaviour).
> 2. Add a directed smoke under `hw/ip/hbm4_phy_shim/dv/tests/` (preferred)
>    or extend ctrl dv with a clear `test_scNN_*` name that:
>    - Instantiates or models ctrl DFI -> phy_shim decode -> DPI
>      tick/ACT/RD (ctypes) when `libdramsim4_dpi` loads;
>    - If lib missing: `pytest.skip("TICKET-H06-04 residual: ...")` after
>      asserting source/RTL surfaces exist (non-vacuous).
> 3. Do **not** claim stub fallback == DPI. Do **not** wire addr_map/ecc/
>    refresh_mgr. Do **not** unlock compliance language.
> 4. Update `hw/vip/dramsim4/README.md` gap line: phy_shim integration
>    now in progress / shipped for directed smoke (honest).
>
> Min verify: acceptance one-liner (pass or honest skip, exit 0). Do
> **not** close. Update `Step: N / 5`.
