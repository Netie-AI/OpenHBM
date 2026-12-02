# DFI boundary contract -- `hbm4_ctrl`

**Freeze:** this file is the published DFI 5.x **subset** wire for Phase-1.
Changing widths or the exported sideband set is a contract bump (separate RFC).

Home of types: `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_dfi_pkg.sv` **until phy_shim**
exists (`CLAUDE.md` s6). EPIC-H02 does **not** implement phy_shim and does
**not** create `hw/ip/hbm4_phy_shim/`.

Canonical bridge ports: `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_dfi_bridge.sv`.
Channel top / multi-channel top re-export the same per-channel names
(`hbm4_ctrl_chan_top.sv`, `hbm4_ctrl.sv`).

## Parameters

| Name | Value | Source | Notes |
|------|-------|--------|-------|
| `DFI_ADDR_W` | 10 | `hbm4_ctrl_dfi_pkg` | CA / row-col address bus |
| `DFI_DATA_W` | 128 | `hbm4_ctrl_dfi_pkg` | Per-channel data width |
| `DFI_BG_W` | 2 | `hbm4_ctrl_dfi_pkg` | Bank-group select |
| `DFI_BANK_W` | 2 | `hbm4_ctrl_dfi_pkg` | Bank select within BG |
| `T_DFI_RDDATA_EN` | 3 | `hbm4_ctrl_dfi_pkg` | Cycles (timing param) |
| `T_DFI_WRDATA_EN` | 1 | `hbm4_ctrl_dfi_pkg` | Cycles (timing param) |
| Clock | `clk_i` | bridge port | Single domain |
| Reset | `rst_ni` | bridge port | Async assert, sync deassert |

## Port table (DFI subset)

All ports below are on `clk_i` / `rst_ni`. Widths use the parameters above.
Only signals present on `hbm4_ctrl_dfi_bridge` (and re-exported by the tops)
are listed -- this is **not** a full DFI 5.x catalog.

### Command / CA

| Port | Dir | Width |
|------|-----|-------|
| `dfi_address_o` | out | `DFI_ADDR_W` |
| `dfi_ras_n_o` | out | 1 |
| `dfi_cas_n_o` | out | 1 |
| `dfi_we_n_o` | out | 1 |
| `dfi_cs_n_o` | out | 1 |
| `dfi_bank_group_o` | out | `DFI_BG_W` |
| `dfi_bank_o` | out | `DFI_BANK_W` |
| `dfi_cke_o` | out | 1 |
| `dfi_reset_n_o` | out | 1 |

### Write data

| Port | Dir | Width |
|------|-----|-------|
| `dfi_wrdata_o` | out | `DFI_DATA_W` |
| `dfi_wrdata_mask_o` | out | `DFI_DATA_W/8` |
| `dfi_wrdata_en_o` | out | 1 |
| `dfi_wrdata_ack_i` | in | 1 |

### Read data

| Port | Dir | Width |
|------|-----|-------|
| `dfi_rddata_i` | in | `DFI_DATA_W` |
| `dfi_rddata_valid_i` | in | 1 |
| `dfi_rddata_en_o` | out | 1 |

### Update

| Port | Dir | Width |
|------|-----|-------|
| `dfi_ctrlupd_req_o` | out | 1 |
| `dfi_ctrlupd_ack_i` | in | 1 |
| `dfi_phyupd_req_i` | in | 1 |
| `dfi_phyupd_ack_o` | out | 1 |

### Low-power (bridge)

| Port | Dir | Width |
|------|-----|-------|
| `dfi_lp_ctrl_req_o` | out | 1 |
| `dfi_lp_ctrl_wakeup_o` | out | 4 |
| `dfi_lp_ctrl_ack_i` | in | 1 |
| `dfi_lp_data_req_o` | out | 1 |
| `dfi_lp_data_ack_i` | in | 1 |

### Training sidebands (channel / chip top only)

Present on `hbm4_ctrl` / `hbm4_ctrl_chan_top` (driven by training FSM, not
the DFI bridge):

| Port | Dir | Width |
|------|-----|-------|
| `dfi_wrlvl_req_o` | out | 1 |
| `dfi_rdlvl_req_o` | out | 1 |
| `dfi_wrlvl_ack_i` | in | 1 |
| `dfi_rdlvl_ack_i` | in | 1 |

## Subset honesty

- **Command path is real:** `hbm4_ctrl_dfi_bridge` encodes ACT/RD/WR/PRE/REF
  onto `dfi_ras_n_o` / `dfi_cas_n_o` / `dfi_we_n_o` / address / bank selects.
- **Data-path stub behaviour** (wrdata held `'0`, rddata inputs unused in
  bridge, etc.) is contractual honesty per
  [RFC 0003](../../../../docs/rfcs/0003-axi-dfi-stub-datapath.md); do not
  treat this freeze as an end-to-end datapath guarantee.
- EPIC-H06 owns `hbm4_phy_shim`; until then types stay in `hbm4_ctrl_dfi_pkg`.
