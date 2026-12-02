---
id: TICKET-H05-03
epic: EPIC-H05
ip: dramsim4
status: closed
gates: G0,G8
---

## Problem

Without a real DPI bridge, cocotb can only talk to the Phase-0 Python stub
(`hw/vip/dramsim4/python/dramsim4_dpi.py`), which is not the DRAMsim3-backed
BFM PRD-001 / EPIC-H05 require. README plan-of-record step 3 names
`hw/vip/dramsim4/dpi/dramsim4_dpi.cc` — absent.

Evidence:

- `hw/vip/dramsim4/dpi/` — **missing**
- `hw/vip/dramsim4/python/dramsim4_dpi.py` — pure-Python bank FSM stub;
  docstring says Phase 2 replaces internals with shared-library call
- No SystemVerilog DPI import wrapper under `hw/vip/dramsim4/`
- Frozen DFI names live in `hbm4_ctrl_dfi_pkg` (H02); bridge must not invent
  a parallel phy_shim tree (H06)

## Acceptance (EARS)

WHEN the DRAMsim4 DPI sources are built or symbol-checked via the ticket's
python-invokable helper, THE SYSTEM SHALL expose a documented DPI / shared-
library surface under `hw/vip/dramsim4/dpi/` that can accept clock ticks and
ACT/RD/WR/PRE (or equivalent) commands into the patched DRAMsim3/HBM4 model,
AND the Python wrapper SHALL be able to call that surface (ctypes/cffi or
true SV DPI export list documented) — without creating `hw/ip/hbm4_phy_shim/`.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_dramsim4_dpi_surface.py
```

(Script verifies required `.cc` / header / export symbols or build recipe
exist and a minimal load/tick smoke against the shared lib succeeds when the
host toolchain can link; if link is host-blocked, script must still fail on
missing sources and print an honest residual — never `assert True`.)

## Why it is not a one-liner

DPI + Verilator/shared-lib linking is irreversible glue; must bind to H05-02
timing config and H02 DFI vocabulary without inventing phy_shim. Host may
lack full C++/Verilator path — surface check must stay honest.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H05-03 for EPIC-H05. Requires H05-01 + H05-02 in tree.
> Read README plan-of-record, `python/dramsim4_dpi.py`, H02 DFI contract
> (`hw/ip/hbm4_ctrl/doc/dfi_boundary_contract.md`). No phy_shim IP tree.
> No H06+. No commercial EDA. Laptop-ASCII only.
>
> 1. Create `hw/vip/dramsim4/dpi/dramsim4_dpi.cc` (+ minimal header) wrapping
>    the vendored/patched simulator: init from `cfg/hbm4_8gbps.ini`, tick,
>    cmd_act / cmd_rd / cmd_wr / cmd_pre (names may match Python API).
> 2. Document the export list (DPI-C and/or shared-lib) in README or a short
>    `hw/vip/dramsim4/dpi/README.md`. Optional thin SV wrapper file under
>    `hw/vip/dramsim4/` if needed for Verilator — keep YAGNI.
> 3. Evolve `python/dramsim4_dpi.py` toward calling the shared library when
>    present; keep a clearly labeled stub fallback only if load fails, and
>    do **not** claim stub == DPI in README.
> 4. Add `util/lint/check_dramsim4_dpi_surface.py` enforcing source presence
>    + non-vacuous symbol/API check. Wire later in H05-05; this ticket only
>    needs the script to exist and pass the acceptance one-liner.
> 5. Do **not** add cocotb ctrl smoke yet (H05-04). Do **not** create
>    `hw/ip/hbm4_phy_shim/`.
>
> Min verify: acceptance one-liner. Do **not** close. Update `Step: N / 5`.
