---
id: TICKET-H06-02
epic: EPIC-H06
ip: hbm4_phy_shim
status: closed
gates: G0,G2
---

## Problem

EPIC-H06 needs a synthesisable leaf that sits on the frozen DFI wire and
exposes a narrow cmd/data surface toward the H05 DRAMsim4 DPI vocabulary
(tick / ACT / RD / WR / PRE). After H06-01 the tree and docs exist, but
there is no RTL that actually bridges DFI CA/command (+ optional data
stubs) into that BFM-facing vocabulary.

Evidence (post H06-01; pre this ticket):

- `hw/ip/hbm4_phy_shim/rtl/` — empty or placeholder only
- `hw/vip/dramsim4/dpi/` — H05 DPI exports tick + cmd_act/rd/wr/pre
- `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_dfi_bridge.sv` — produces DFI outs; shim
  must consume them without inventing new widths
- CLAUDE.md s1 — `logic`, `always_ff`/`always_comb`, named `endmodule`,
  file header; no `interface` ports on leaf IP

## Acceptance (EARS)

WHEN `hbm4_phy_shim` elaborates, THE SYSTEM SHALL expose DFI subset inputs
matching H02 parameter widths from `hbm4_ctrl_dfi_pkg` and combinational
or registered outputs that decode at least ACT/RD/WR/PRE (and NOP/idle)
into a documented BFM/DPI-facing cmd/data vocabulary — without relocating
`hbm4_ctrl_dfi_pkg` and without wiring `addr_map`/`ecc`/`refresh_mgr`.

## Acceptance one-liner (for verify run)

```bash
python -c "from pathlib import Path; p=Path('hw/ip/hbm4_phy_shim/rtl/hbm4_phy_shim.sv'); t=p.read_text(encoding='utf-8'); assert 'hbm4_ctrl_dfi_pkg' in t or 'DFI_ADDR_W' in t; assert 'module hbm4_phy_shim' in t; print('OK rtl', p)"
```

(Plus, if host can run it: `make synth-check` scoped or yosys read of the
module — prefer python presence check on Windows; note residual if yosys
absent.)

## Why it is not a one-liner

Must keep leaf-IP CLAUDE.md discipline, adopt frozen widths (not invent a
second DFI), and choose a YAGNI output surface that H06-03/04 can drive
into DPI without building a full PHY or H07 integration.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H06-02 for EPIC-H06. Requires H06-01 in tree. Read
> `docs/epics/EPIC-H06.md`, this ticket, `dfi_boundary_contract.md`,
> `hbm4_ctrl_dfi_pkg.sv`, `hbm4_ctrl_dfi_bridge.sv`, and
> `hw/vip/dramsim4/dpi/README.md`. Laptop-ASCII only. No H07+. No JEDEC
> paste. No commercial EDA.
>
> 1. Implement `hw/ip/hbm4_phy_shim/rtl/hbm4_phy_shim.sv` (+ tiny pkg only
>    if needed; prefer `import hbm4_ctrl_dfi_pkg::*` / parameters from H02 —
>    do **not** move the ctrl package). Follow CLAUDE.md file header +
>    named endmodule.
> 2. Ports: clk_i, rst_ni; DFI command/CA inputs matching H02 table
>    (shim view: former `*_o` from ctrl are inputs here); minimal write/
>    read data sidebands as needed for honesty (stub datapath OK per
>    RFC 0003 — document in module header cycle narrative).
> 3. Outputs: a small BFM-facing bundle — e.g. one-hot or enum cmd +
>    address/bank fields + optional wrdata/rddata handshakes — documented
>    at top of RTL and in `doc/hbm4_phy_shim.md` port table update.
>    Decode at least ACT/RD/WR/PRE from ras/cas/we (and cs) per
>    `dfi_cmd_e` comments in the pkg.
> 4. Keep YAGNI: no multi-channel top, no training FSMs, no CDC, no
>    sibling leaf instances.
> 5. Do **not** add cocotb/formal yet (H06-03). Do **not** add E2E smoke
>    (H06-04).
>
> Min verify: acceptance one-liner; update doc port table if ports changed.
> Do **not** close. Update `Step: N / 5`.
