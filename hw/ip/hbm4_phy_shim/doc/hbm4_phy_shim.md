# `hw/ip/hbm4_phy_shim`

DFI boundary leaf between `hbm4_ctrl` and the DRAMsim4 DPI/BFM path.

**Adopts** frozen H02 DFI widths and names from
`hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_dfi_pkg.sv` and
`hw/ip/hbm4_ctrl/doc/dfi_boundary_contract.md`. Prefer import/adopt over
relocating the package (EPIC-H06). No parallel invented DFI bus.

**Honest scope (this leaf):**

- No JESD270-4A compliance claim.
- No sibling leaf wiring (`addr_map` / `ecc` / `refresh_mgr` into ctrl) --
  that is EPIC-H07.
- RTL leaf `rtl/hbm4_phy_shim.sv` (H06-02) bridges H02 DFI in to H05
  BFM/DPI vocabulary out. Cocotb / formal = H06-03; E2E smoke = H06-04.
  Datapath stubs follow RFC 0003.

## Port and parameter table

Single clock domain `clk_i` / `rst_ni` (same domain as H02 DFI bridge).
Widths from `hbm4_ctrl_dfi_pkg`: `DFI_ADDR_W=10`, `DFI_DATA_W=128`,
`DFI_BG_W=2`, `DFI_BANK_W=2`. Timing params `T_DFI_RDDATA_EN` /
`T_DFI_WRDATA_EN` are package constants (not shim CSR knobs in v0).

Directions below are from the **shim** view: ctrl `_o` outputs become
shim `_i` inputs; ctrl `_i` inputs become shim `_o` outputs.

### Clock / reset

| name | dir | width | clock domain | reset value |
| --- | --- | --- | --- | --- |
| `clk_i` | in | 1 | clk_i | - |
| `rst_ni` | in | 1 | clk_i | - |

### Command / CA (from ctrl)

| name | dir | width | clock domain | reset value |
| --- | --- | --- | --- | --- |
| `dfi_address_i` | in | `DFI_ADDR_W` (10) | clk_i | - |
| `dfi_ras_n_i` | in | 1 | clk_i | - |
| `dfi_cas_n_i` | in | 1 | clk_i | - |
| `dfi_we_n_i` | in | 1 | clk_i | - |
| `dfi_cs_n_i` | in | 1 | clk_i | - |
| `dfi_bank_group_i` | in | `DFI_BG_W` (2) | clk_i | - |
| `dfi_bank_i` | in | `DFI_BANK_W` (2) | clk_i | - |
| `dfi_cke_i` | in | 1 | clk_i | - |
| `dfi_reset_n_i` | in | 1 | clk_i | - |

### Write data (from ctrl)

| name | dir | width | clock domain | reset value |
| --- | --- | --- | --- | --- |
| `dfi_wrdata_i` | in | `DFI_DATA_W` (128) | clk_i | - |
| `dfi_wrdata_mask_i` | in | `DFI_DATA_W/8` (16) | clk_i | - |
| `dfi_wrdata_en_i` | in | 1 | clk_i | - |
| `dfi_wrdata_ack_o` | out | 1 | clk_i | `1'b0` (H06-02) |

### Read data (to ctrl)

| name | dir | width | clock domain | reset value |
| --- | --- | --- | --- | --- |
| `dfi_rddata_o` | out | `DFI_DATA_W` (128) | clk_i | `'0` (H06-02) |
| `dfi_rddata_valid_o` | out | 1 | clk_i | `1'b0` (H06-02) |
| `dfi_rddata_en_i` | in | 1 | clk_i | - |

### Update

| name | dir | width | clock domain | reset value |
| --- | --- | --- | --- | --- |
| `dfi_ctrlupd_req_i` | in | 1 | clk_i | - |
| `dfi_ctrlupd_ack_o` | out | 1 | clk_i | `1'b0` (H06-02) |
| `dfi_phyupd_req_o` | out | 1 | clk_i | `1'b0` (H06-02) |
| `dfi_phyupd_ack_i` | in | 1 | clk_i | - |

### Low-power (bridge subset)

| name | dir | width | clock domain | reset value |
| --- | --- | --- | --- | --- |
| `dfi_lp_ctrl_req_i` | in | 1 | clk_i | - |
| `dfi_lp_ctrl_wakeup_i` | in | 4 | clk_i | - |
| `dfi_lp_ctrl_ack_o` | out | 1 | clk_i | `1'b0` (H06-02) |
| `dfi_lp_data_req_i` | in | 1 | clk_i | - |
| `dfi_lp_data_ack_o` | out | 1 | clk_i | `1'b0` (H06-02) |

Training sidebands (`dfi_wrlvl_*` / `dfi_rdlvl_*`) exist on channel/chip
tops per `dfi_boundary_contract.md`; shim adoption of those rows is optional
follow-on and must still use H02 names/widths if wired.

### BFM / DPI outs (toward DRAMsim4)

Not a second DFI bus -- H05 vocabulary for `dramsim4_tick` /
`dramsim4_cmd_{act,rd,wr,pre}`. Registered one cycle after the DFI beat.
TB uses `ch=0`, `pch=0` (YAGNI single channel).

| name | dir | width | clock domain | reset value |
| --- | --- | --- | --- | --- |
| `bfm_tick_o` | out | 1 | clk_i | `1'b0` |
| `bfm_cmd_valid_o` | out | 1 | clk_i | `1'b0` |
| `bfm_cmd_o` | out | `dfi_cmd_e` (3) | clk_i | `DFI_NOP` |
| `bfm_bg_o` | out | `DFI_BG_W` (2) | clk_i | `'0` |
| `bfm_ba_o` | out | `DFI_BANK_W` (2) | clk_i | `'0` |
| `bfm_addr_o` | out | `DFI_ADDR_W` (10) | clk_i | `'0` |
| `bfm_wrdata_valid_o` | out | 1 | clk_i | `1'b0` |
| `bfm_wrdata_o` | out | `DFI_DATA_W` (128) | clk_i | `'0` |
| `bfm_wrdata_mask_o` | out | `DFI_DATA_W/8` (16) | clk_i | `'0` |

`bfm_cmd_o` reuses `hbm4_ctrl_dfi_pkg::dfi_cmd_e` (`DFI_ACT` / `DFI_RD` /
`DFI_WR` / `DFI_PRE` / `DFI_REF` / `DFI_NOP`). `bfm_cmd_valid_o` is high
when chip-select is asserted and the decoded cmd is not NOP.

## Cycle narrative

Canonical happy path (ctrl -> shim -> DRAMsim4 BFM), rising-edge order.

1. `hbm4_ctrl` DFI bridge drives a command beat on `dfi_ras_n_*` /
   `dfi_cas_n_*` / `dfi_we_n_*` with `dfi_address_*` / bank selects
   (`DFI_ADDR_W` / `DFI_BG_W` / `DFI_BANK_W`). Shim samples those inputs
   on `clk_i`.
2. Combinational decode: `cs_n==1` -> NOP; else `{ras,cas,we}` maps to
   `dfi_cmd_e`. Next edge registers `bfm_cmd_*` / `bfm_addr_*` /
   `bfm_bg_o` / `bfm_ba_o`. `bfm_tick_o` tracks `cke & reset_n`.
3. Write: `dfi_wrdata_en_i` captures into `bfm_wrdata_*`; `dfi_wrdata_ack_o`
   mirrors en (same-cycle stub). Read return stays idle (`dfi_rddata_*`
   held `'0` / 0) per RFC 0003 until a later datapath ticket.

## Diagram

Ctrl / DFI / shim / DRAMsim4 BFM block path:
[`docs/diagrams/hbm4_phy_shim.mmd`](../../../docs/diagrams/hbm4_phy_shim.mmd)

## Files

| Path | Purpose |
| --- | --- |
| `doc/hbm4_phy_shim.md` | This port/parameter + cycle narrative |
| `rtl/hbm4_phy_shim.sv` | DFI -> BFM/DPI leaf (H06-02) |
| `dv/` | Cocotb / coverplan (H06-03+) |
| `fpv/` | SymbiYosys BMC (H06-03) |
| `data/` | IP metadata when needed |

## Scenario traceback

Maps every `dv/coverplan.txt` bin to a repo-local scenario ID and test.
Scenario IDs are for coverplan/docs traceback (not JEDEC). No compliance
claim and no H07 leaf wiring.

| bin | scenario | test | notes |
| --- | --- | --- | --- |
| `decode.act` | sc01 | `test_sc01_act_decode` | DFI CA ACT -> BFM ACT |
| `decode.rd` | sc02 | `test_sc02_rd_decode` | DFI CA RD -> BFM RD |
| `decode.pre` | sc03 | `test_sc03_pre_decode` | DFI CA PRE -> BFM PRE |
| `reset.idle_nop` | sc04 | `test_sc04_reset_idle_bfm` | reset -> idle/NOP |

Pytest (always runnable): `dv/tests/test_hbm4_phy_shim_decode.py`.
Cocotb RTL lockstep: `dv/tests/test_hbm4_phy_shim.py` via
`make -C hw/ip/hbm4_phy_shim/dv sim` (Verilator residual -> H06-04).
FPV BMC: `fpv/hbm4_phy_shim_reset_idle.sby` (sv2v-flat).
