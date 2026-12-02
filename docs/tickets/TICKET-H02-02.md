---
id: TICKET-H02-02
epic: EPIC-H02
ip: hbm4_ctrl
status: closed
gates: G0
---

## Problem

DFI 5.x channel types and widths live in `hbm4_ctrl_dfi_pkg.sv` because
`hw/ip/hbm4_phy_shim/` does **not** exist (`CLAUDE.md` s6). There is no frozen
DFI port/parameter table for the subset actually driven by
`hbm4_ctrl_dfi_bridge` / `hbm4_ctrl` tops. The agent prompt still points at a
missing `hw/ip/hbm4_phy_shim/data/dfi5_subset.adoc`. Without a freeze doc,
EPIC-H06 will invent a parallel DFI surface and H05 DPI will bind to the wrong
names.

Evidence:

- `CLAUDE.md` s6: DFI types in `hbm4_ctrl_dfi_pkg.sv` until phy_shim exists
- `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_dfi_pkg.sv:8-14` — `DFI_ADDR_W`, `DFI_DATA_W`,
  `DFI_BG_W`, `DFI_BANK_W`, `T_DFI_RDDATA_EN`, `T_DFI_WRDATA_EN`
- `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_dfi_bridge.sv:24-52` — live DFI ports
- `docs/agent-prompts/hbm4_ctrl.md` — references missing phy_shim dfi5 subset
- No `hw/ip/hbm4_phy_shim/` in tree

## Acceptance (EARS)

WHEN a stranger opens the DFI boundary contract doc, THE SYSTEM SHALL present
frozen parameter and port tables for the DFI subset exported by `hbm4_ctrl`
/ `hbm4_ctrl_dfi_bridge`, SHALL cite `CLAUDE.md` s6 that types live in
`hbm4_ctrl_dfi_pkg.sv` until `hbm4_phy_shim` exists, AND SHALL state that this
epic does **not** implement phy_shim.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_dfi_contract.py
```

## Why it is not a one-liner

Must freeze the **actual** ctrl-side DFI subset (cmd + update + LP + training
sidebands present on the top) without inventing a full DFI 5.x catalog or
creating phy_shim files; needs a script that pins home-of-types language to
CLAUDE.md until H06.

## Step: 4 / 4

## Agent prompt

> Implement TICKET-H02-02 for EPIC-H02. Read `CLAUDE.md` s6, `hbm4_ctrl_dfi_pkg.sv`,
> `hbm4_ctrl_dfi_bridge.sv` ports, `hbm4_ctrl.sv` / `hbm4_ctrl_chan_top.sv` DFI
> port lists, and TICKET-H02-01's AXI contract path for style consistency.
>
> 1. Publish a frozen DFI contract doc. Preferred path:
>    `hw/ip/hbm4_ctrl/doc/dfi_boundary_contract.md` (pointer from
>    `hbm4_ctrl.md`). Do **not** create `hw/ip/hbm4_phy_shim/` or
>    `dfi5_subset.adoc` under a missing IP.
> 2. Include:
>    - **Freeze banner:** published DFI 5.x **subset** wire for Phase-1;
>      home of types = `hbm4_ctrl_dfi_pkg.sv` until `hbm4_phy_shim` (cite
>      `CLAUDE.md` s6). Explicit: **no phy_shim implementation in EPIC-H02**.
>    - **Parameter table:** at least `DFI_ADDR_W`, `DFI_DATA_W`, `DFI_BG_W`,
>      `DFI_BANK_W`, `T_DFI_RDDATA_EN`, `T_DFI_WRDATA_EN`.
>    - **Port table:** key DFI signals with direction/width, including at
>      least: `dfi_address_o`, `dfi_ras_n_o`, `dfi_cas_n_o`, `dfi_we_n_o`,
>      `dfi_cs_n_o`, `dfi_bank_group_o`, `dfi_bank_o`, `dfi_wrdata_o`,
>      `dfi_wrdata_en_o`, `dfi_rddata_i`, `dfi_rddata_valid_i`,
>      `dfi_rddata_en_o`, `dfi_ctrlupd_req_o`, `dfi_ctrlupd_ack_i`,
>      `dfi_phyupd_req_i`, `dfi_phyupd_ack_o`.
>    - **Subset honesty:** command path is real; data path stub behaviour is
>      owned by TICKET-H02-03 (cross-link; do not duplicate the full RFC).
> 3. Create `util/lint/check_dfi_contract.py` that exits 0 iff the doc exists
>    and contains:
>    - `hbm4_ctrl_dfi_pkg` and `phy_shim` (home-until language)
>    - parameter names listed above
>    - signal names: `dfi_ras_n_o`, `dfi_cas_n_o`, `dfi_we_n_o`,
>      `dfi_wrdata_o`, `dfi_rddata_i`, `dfi_ctrlupd_req_o`
>    - phrase matching `no phy_shim` or `not implement phy_shim` or
>      `until phy_shim` (case-insensitive)
>    Fail with missing token. No vacuous pass.
> 4. Wire into `make lint-docs`. Optionally fix the dangling
>    `docs/agent-prompts/hbm4_ctrl.md` phy_shim path to point at this contract
>    doc until H06 lands (one-line link only).
>
> Min verify: acceptance one-liner and `make lint-docs`. No DFI RTL behaviour
> change. No phy_shim IP. Do **not** close. Update `Step: N / 4`.
