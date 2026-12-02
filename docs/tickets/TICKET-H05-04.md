---
id: TICKET-H05-04
epic: EPIC-H05
ip: hbm4_ctrl
status: verify
gates: G0,G5,G8
---

## Implement note (2026-08-05)

- Added `hw/ip/hbm4_ctrl/dv/tests/test_dramsim4_dpi_smoke.py` with
  `test_sc40_dramsim4_dpi_tick`: asserts H05-03 surface + runs
  `check_dramsim4_dpi_surface.py`, then drives DPI tick/ACT/RD when
  `backend=="dpi"`. Hard-fails if shared lib file exists but stub is loaded.
- Min verify: `python -m pytest .../test_dramsim4_dpi_smoke.py -q -k sc` ->
  exit **0**, **1 skipped** (honest residual; surface asserts ran before skip).
- `python util/lint/check_scenario_ids.py` -> exit **0**.
- Host residual: `shared_lib_linked=0` (no g++/clang++ on PATH); no
  `hw/vip/dramsim4/dpi/build/` lib. Stub is not the pass path.
- `make sim TOP=hbm4_ctrl` **blocked** on this host (same H02-04 pattern:
  GNU make / WSL bash absent). Do not fake green; re-run after C++ toolchain
  builds `libdramsim4_dpi`, then a different verify run can close.

## Problem

EPIC-H05 acceptance requires at least one directed test that drives the DPI
path against the controller. Existing `hbm4_ctrl` cocotb tests do not import
or exercise `hw/vip/dramsim4` DPI; the Python stub alone must not count as
the PRD smoke once DPI exists.

Evidence:

- `hw/ip/hbm4_ctrl/dv/tests/` — leaf tests; no dramsim4 / DPI scenario
- `hw/vip/dramsim4/python/dramsim4_dpi.py` — unused by ctrl dv today
- H03 scenario-ID law: new cocotb names need `_scNN_` /
  `test_scNN_*` (`util/lint/check_scenario_ids.py`)
- Host note: Windows may lack GNU make / WSL bash — prefer a pytest node
  that proves DPI path; full `make sim TOP=hbm4_ctrl` may be verify residual

## Acceptance (EARS)

WHEN the directed DPI smoke test runs, THE SYSTEM SHALL execute at least one
cocotb (or cocotb-importable pytest) scenario whose name includes a repo-local
`_scNN_` token, that constructs/drives the DRAMsim4 DPI surface (shared lib
or DPI bridge from H05-03 — not stub-only as the pass path), and that binds
to `hbm4_ctrl` testbench context (clock/reset + at least one command or
observe path toward the frozen DFI vocabulary) without requiring
`hbm4_phy_shim`.

## Acceptance one-liner (for verify run)

```bash
python -m pytest hw/ip/hbm4_ctrl/dv/tests/test_dramsim4_dpi_smoke.py -q -k sc
```

Prefer this python-invokable node. Optional residual (verify note if
host-blocked):

```bash
make sim TOP=hbm4_ctrl
```

## Why it is not a one-liner

Must add a real scenario (H03 ID law), prove DPI not stub-only, and keep
honesty if Verilator/make is host-blocked — same residual pattern as H02-04.
False-green ban: no `assert True`, no skip without follow-up.

## Step: 4 / 4

## Agent prompt

> Implement TICKET-H05-04 for EPIC-H05. Requires H05-01..03 in tree. Read
> `docs/process/TICKET_CONTRACT.md` (scenario IDs), existing
> `hw/ip/hbm4_ctrl/dv/tests/`, and H02 DFI contract. No phy_shim. No H06+.
> No compliance claim. Laptop-ASCII only.
>
> 1. Add `hw/ip/hbm4_ctrl/dv/tests/test_dramsim4_dpi_smoke.py` with at least
>    one directed test named e.g. `test_sc40_dramsim4_dpi_tick` (pick free
>    scNN not colliding). Test MUST fail if only the Phase-0 stub is loaded
>    when DPI lib is expected, or must explicitly skip with a linked
>    residual note — prefer hard-fail when H05-03 surface is present but
>    unused.
> 2. Drive tick + one ACT (or RD) through the DPI/Python bridge; observe a
>    non-vacuous return (latency schedule, open-row state, or DPI status).
>    Bind narrative to frozen DFI names in comments; do not invent phy_shim.
> 3. Ensure `check_scenario_ids.py` still passes (name includes `_scNN_`).
> 4. If `make sim TOP=hbm4_ctrl` cannot run on host, document residual in
>    ticket Step notes like H02-04; do not fake green.
>
> Min verify: acceptance pytest one-liner. Do **not** close. Update
> `Step: N / 4`.
