---
id: TICKET-H10-02
epic: EPIC-H10
ip: lpu_mesh
status: closed
gates: G0,G2
---

## Problem

H09 shipped Port-1 as an **AXI slave** (`u_axi_lpu` / `lpu_*` on
`hbm4_ctrl`). Nothing in-tree is an LPU-side **master** that can drive
that port. Mesh MVP cannot exercise the second port from a tile if the
only stimulus is testbench-direct Port-1 wiggle (H09 QoS tests). Without
a stub master RTL, H10 collapses to "docs claim mesh" or TB-as-LPU.

Evidence:

- `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_chan_top.sv` — `u_axi_lpu` slave;
  Port-1 inputs are external (`lpu_aw*` / `lpu_ar*` ...)
- `hw/ip/hbm4_ctrl/dv/tests/test_qos_anti_overwrite.py` — drives Port-1
  from Python model / TB, not from tile RTL
- `hw/ip/hbm4_ctrl/fpv/hbm4_ctrl_wrapper.sv` — Port-1 idle tie-offs
- No `lpu_mesh` / `lpu_tile` / stub master under `hw/ip/`
- H10-01 contract (once landed) names stub masters; this ticket is the
  first RTL that must match that freeze

## Acceptance (EARS)

WHEN synthesisable stub LPU master RTL is elaborated against the H10
MVP contract, THE SYSTEM SHALL present a leaf module that can drive
controller Port-1 AXI (`lpu_*` reduced-full subset: INCR; WRAP/FIXED
-> DECERR path left to slave; widths from `hbm4_ctrl_pkg` / contract),
with deterministic reset idle, and a short doc port table — without
implementing N>=2 mesh generate (H10-03), cocotb coverplan (H10-04),
or RedMulE / TileLink-C.

## Acceptance one-liner (for verify run)

```bash
python -c "from pathlib import Path; p=Path('hw/ip/lpu_mesh/rtl'); assert any(p.glob('*.sv')), 'missing lpu_mesh rtl'; print('OK stub master rtl under', p)"
```

(Replace with a dedicated structural check if H10-01 already landed a
preferred path/name; runner must still prove at least one `.sv` stub
master module exists and mentions Port-1 / `lpu` attach in header or
doc.)

## Why it is not a one-liner

Must respect CLAUDE.md SV subset, H02/H09 AXI honesty, and YAGNI (no
RedMulE). A wrong master width or invented bus permanently couples the
mesh leaf to a false Port-1 contract.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H10-02 for EPIC-H10. Requires H10-01 contract in
> tree (or complete H10-01 first). Read `docs/epics/EPIC-H10.md`, this
> ticket, `hw/ip/lpu_mesh/doc/lpu_mesh.md` (or wherever H10-01 froze),
> `hw/ip/hbm4_ctrl/doc/axi4_frontend_contract.md` Port-1 section,
> `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_pkg.sv`, and CLAUDE.md SV rules.
> Laptop-ASCII only. No JEDEC paste. No overwrite-queues. No H11/H12.
> Do **not** weaken compliance lint.
>
> 1. Create YAGNI stub LPU master under `hw/ip/lpu_mesh/rtl/` (module
>    name = file name). Prefer something like `lpu_tile_axi_master.sv`
>    or `lpu_stub_master.sv` — one module that can issue simple AXI4
>    read and/or write requests toward Port-1 widths.
> 2. Follow CLAUDE.md: `default_nettype none`, `logic`, `always_ff` /
>    `always_comb`, named `endmodule`, Apache-2.0 header. Reset to
>    idle. No `interface` ports on the leaf. No `$urandom` in RTL.
> 3. Port table + cycle narrative in `hw/ip/lpu_mesh/doc/lpu_mesh.md`
>    (or sibling) for the stub master. State clearly: stub / MVP; not
>    RedMulE.
> 4. Optional: tiny idle/tie helper only if needed for elaboration —
>    do **not** build full mesh interconnect (H10-03).
> 5. Prefer Docker `openhbm-sim:local` if you run Verilator; on bare
>    Windows, structural existence + lint-clean file is enough for this
>    ticket's min verify.
>
> Do **not** add N>=2 generate mesh top (H10-03). Do **not** add
> cocotb (H10-04). Do **not** add ready.py (H10-05). Do **not** modify
> H09 port_arb semantics unless a compile-break forces a documented
> additive bump.
>
> Min verify: acceptance one-liner (or H10-01-aligned path check).
> Do **not** close. Update `Step: N / 5`.
