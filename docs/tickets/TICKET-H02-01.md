---
id: TICKET-H02-01
epic: EPIC-H02
ip: hbm4_ctrl
status: closed
gates: G0
---

## Problem

`hw/ip/hbm4_ctrl/doc/hbm4_ctrl.md` is a Phase-1 skeleton with hierarchy notes
but **no frozen AXI4 port/parameter table**. `hbm4_ctrl_axi4_pkg.sv` only
defines `axi_resp_e` / `axi_burst_e`. Widths live in `hbm4_ctrl_pkg.sv`
(`AXI_ID_W=4`, `AXI_ADDR_W=32`, `AXI_DATA_W=64`). The slave
(`hbm4_ctrl_axi4_slave.sv`) implements a **reduced-full** subset: AW/AR FIFO
depth 4, INCR only, WRAP/FIXED -> DECERR on B/R — but that subset is not
published as the contractual front-end freeze. Agents and EPIC-H04/H06 will
invent or overclaim "full AXI4".

Evidence:

- `hw/ip/hbm4_ctrl/doc/hbm4_ctrl.md` — no port table section
- `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_axi4_pkg.sv:10-24` — enums only
- `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_pkg.sv:21-24` — AXI widths
- `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_axi4_slave.sv:4-5` — depth-4 / INCR / DECERR
  header; ports `awid_i`..`rready_i` at lines 22-56
- Team finding: `docs/subagents_findings/2026-08-04_team-briefing-modules-axi.md`

## Acceptance (EARS)

WHEN a stranger opens the AXI front-end contract doc for `hbm4_ctrl`, THE
SYSTEM SHALL present a frozen parameter table (at least `AXI_ID_W`,
`AXI_ADDR_W`, `AXI_DATA_W`, FIFO depth) and a frozen port table (direction,
width, clock domain) covering the AXI channels implemented by
`hbm4_ctrl_axi4_slave`, AND SHALL state the reduced-full subset: INCR only;
WRAP/FIXED return DECERR; AW/AR FIFO depth 4.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_axi_contract.py
```

## Why it is not a one-liner

Must invent the freeze surface (doc path + table shape), align names to real
RTL ports without inventing unused AMBA sidebands, and add a non-vacuous
doc-check script agents cannot delete quietly. Not a one-line README note.

## Step: 4 / 4

## Agent prompt

> Implement TICKET-H02-01 for EPIC-H02. Read `CLAUDE.md` s6 and s13 (port
> table), `hbm4_ctrl_axi4_pkg.sv`, `hbm4_ctrl_pkg.sv` AXI params,
> `hbm4_ctrl_axi4_slave.sv` ports/header, and `docs/process/TICKET_CONTRACT.md`.
>
> 1. Publish a frozen AXI contract doc. Preferred path:
>    `hw/ip/hbm4_ctrl/doc/axi4_frontend_contract.md` (and add a one-line
>    pointer from `hw/ip/hbm4_ctrl/doc/hbm4_ctrl.md`). Alternative: a clearly
>    titled section at the top of `hbm4_ctrl.md` — one surface only.
> 2. Include:
>    - **Freeze banner:** this file is the published AXI4 front-end wire for
>      Phase-1; changing widths/subset is a contract bump (separate RFC).
>    - **Parameter table:** `AXI_ID_W`, `AXI_ADDR_W`, `AXI_DATA_W`,
>      `P_FIFO_D` / depth 4, source domains `clk_i` / `rst_ni`.
>    - **Port table:** every AXI slave port on `hbm4_ctrl_axi4_slave`
>      (AW/W/B/AR/R) with direction and width expression.
>    - **Reduced-full subset** section: INCR supported; WRAP/FIXED -> DECERR;
>      depth-4 AW/AR FIFOs; QoS bits used as documented in RTL (`awqos`/`arqos`
>      upper bits -> `qos_class_o`). Do **not** claim full AXI4 or AXI4-Lite.
> 3. Create `util/lint/check_axi_contract.py` that exits 0 iff the contract
>    doc exists and contains (case-insensitive where noted):
>    - freeze phrase matching `published AXI` or `frozen AXI` or
>      `AXI4 front-end wire`
>    - parameter names `AXI_ID_W`, `AXI_ADDR_W`, `AXI_DATA_W`
>    - port signal names: `awvalid_i`, `awready_o`, `wvalid_i`, `wready_o`,
>      `bvalid_o`, `arvalid_i`, `rvalid_o`, `rdata_o`
>    - subset markers: `INCR`, `DECERR`, and `depth` / `FIFO` with `4`
>    Fail with file path + missing token. No `assert True` vacuous pass.
> 4. Wire the script into `make lint-docs` (after the H01 checks).
>
> Min verify: acceptance one-liner and `make lint-docs`. Do **not** change
> AXI RTL behaviour. Do **not** create `hbm4_phy_shim`. Do **not** close this
> ticket; leave `status: open` for a different verify run. Update
> `Step: N / 4` as you go. Do not start TICKET-H02-02 until this is ready for
> verify (same wave is fine if batched by runner after verify).
