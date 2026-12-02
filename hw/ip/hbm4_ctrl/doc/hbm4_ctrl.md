# `hw/ip/hbm4_ctrl` -- Phase-1 skeleton

AXI4 front-end freeze: [`axi4_frontend_contract.md`](axi4_frontend_contract.md)
(includes Wave-5 dual-AXI / Port 1 LPU additive section).
LPU mesh MVP (H10): [`lpu_mesh.md`](../../lpu_mesh/doc/lpu_mesh.md).
DFI boundary freeze: [`dfi_boundary_contract.md`](dfi_boundary_contract.md).

Top-level HBM4 controller leaf. Forks the structural pattern from
LiteDRAM (BSD-2-Clause) and reworks the PHY boundary toward HBM4's
multi-channel DFI. This doc is the founder-readable port/cycle summary;
full AXI/DFI wire tables stay in the H02 contract siblings above.

Leaf RTL: `rtl/hbm4_ctrl.sv`. Package defaults: `hbm4_ctrl_pkg.sv`,
`hbm4_ctrl_dfi_pkg.sv`. Timing numbers are clean-room stubs --
`[SEE-SPEC]` `docs/spec/hbm4_timing.adoc`; do not paste JEDEC.

This is the **skeleton**: ports, parameters, and FSM stubs that elaborate
cleanly. Full implementation is gated on DRAMsim4 DPI (H05) and proved
leafs (`addr_map`, `ecc`, `refresh_mgr`). No `hbm4_phy_shim` in this epic
(H06).

## Port and parameter table

Single clock domain `clk_i` / `rst_ni`. Arrays are `[0:NUM_CHANNELS-1]`
(default `NUM_CHANNELS=1`). Widths below are package defaults; change via
module parameters. For exhaustive AXI / DFI signal lists see the contract
docs (H02 freeze) -- this table is the top-level summary only.

### Parameters

| name | dir | width | clock domain | reset value |
| --- | --- | --- | --- | --- |
| `NUM_CHANNELS` | param | int | - | `1` |
| `AXI_ID_W` | param | int | - | `4` (`hbm4_ctrl_pkg`) |
| `AXI_ADDR_W` | param | int | - | `32` |
| `AXI_DATA_W` | param | int | - | `64` |
| `BANK_GROUPS` | param | int | - | `4` |
| `BANKS_PER_BG` | param | int | - | `4` |
| `ROW_W` | param | int | - | `15` |
| `COL_W` | param | int | - | `6` |
| `T_RCD` / `T_RAS` / `T_RP` / `T_RC` | param | int | - | pkg stubs `[SEE-SPEC]` |

### Clocks, AXI, command, DFI, sideband (summary)

| name | dir | width | clock domain | reset value |
| --- | --- | --- | --- | --- |
| `clk_i` | in | 1 | clk_i | - |
| `rst_ni` | in | 1 | clk_i | - |
| `aw*` / `w*` / `b*` AXI write (Port-0 host) | in/out | see AXI contract | clk_i | ready/valid/`'0` per slave |
| `ar*` / `r*` AXI read (Port-0 host) | in/out | see AXI contract | clk_i | ready/valid/`'0` per slave |
| `lpu_aw*` / `lpu_w*` / `lpu_b*` (Port-1 LPU) | in/out | same widths as Port-0 | clk_i | idle unless LPU driven |
| `lpu_ar*` / `lpu_r*` (Port-1 LPU) | in/out | same widths as Port-0 | clk_i | idle unless LPU driven |
| `cmd_valid_o` | out | 1 / ch | clk_i | `1'b0` |
| `cmd_o` | out | 3 (`cmd_e`) / ch | clk_i | idle/`'0` |
| `cmd_bank_o` | out | `$clog2(NUM_BANKS)` / ch | clk_i | `'0` |
| `cmd_row_o` | out | `ROW_W` / ch | clk_i | `'0` |
| `cmd_col_o` | out | `COL_W` / ch | clk_i | `'0` |
| `drfm_req_o` | out | 1 / ch | clk_i | `1'b0` |
| `drfm_ack_i` | in | 1 / ch | clk_i | - |
| `dfi_address_o` | out | `DFI_ADDR_W` (10) / ch | clk_i | `'0` |
| `dfi_ras_n_o` / `dfi_cas_n_o` / `dfi_we_n_o` | out | 1 / ch | clk_i | deassert idle |
| `dfi_bank_group_o` | out | `DFI_BG_W` (2) / ch | clk_i | `'0` |
| `dfi_bank_o` | out | `DFI_BANK_W` (2) / ch | clk_i | `'0` |
| `dfi_cs_n_o` / `dfi_cke_o` / `dfi_reset_n_o` | out | 1 / ch | clk_i | safe idle |
| `dfi_wrdata_o` | out | `DFI_DATA_W` (128) / ch | clk_i | `'0` `[STUB]` |
| `dfi_wrdata_mask_o` | out | `DFI_DATA_W/8` / ch | clk_i | `'0` `[STUB]` |
| `dfi_wrdata_en_o` / `dfi_rddata_en_o` | out | 1 / ch | clk_i | `1'b0` `[STUB]` |
| `dfi_rddata_i` / `dfi_rddata_valid_i` | in | data/1 / ch | clk_i | - `[STUB]` unused |
| `dfi_*upd*` / `dfi_lp_*` | in/out | see DFI contract | clk_i | idle |
| `pwrdn_req_i` / `sref_req_i` / `exit_req_i` | in | 1 / ch | clk_i | - |
| `pw_state_o` | out | enum / ch | clk_i | idle |
| `temp_celsius_i` | in | 8 / ch | clk_i | - |
| `trefi_cycles_o` | out | 16 / ch | clk_i | pkg default |
| training / QoS / PMU / RAS ECC sidebands | in/out | see RTL | clk_i | `'0` / idle |
| `fpv_bank0_state_o` / `fpv_bank0_ras_cnt_o` | out | enum / 16 | clk_i | idle / `'0` |

## Cycle narrative

Canonical Phase-1 happy path (AXI read address -> ACT on DFI). Bank-machine
timers and data path are stubs -- mark `[STUB]`; cite H02 / RFC 0003 for
fabricated datapath honesty:

1. After reset deassert, assert AXI `arvalid_i[0]` with address/ID/len; the
   AXI slave accepts when `arready_o[0]` (FIFO depth 4 per contract).
2. Scheduler / bank machine selects the mapped bank and issues an ACT on
   `cmd_valid_o` / `cmd_o` (`[STUB]` 1-cycle timer stand-ins for
   `T_RCD`/`T_RP`/`T_RAS` -- real counters `[SEE-SPEC]`).
3. `hbm4_ctrl_dfi_bridge` drives `dfi_ras_n_o` / `dfi_cas_n_o` / `dfi_we_n_o`
   / address/bank for ACT; write/read data enables stay idle (`[STUB]`
   datapath per H02 / `docs/rfcs/0003-axi-dfi-stub-datapath.md`). Smoke
   cocotb expects one ACT after one AR.

## Diagram

AXI read happy path (phy_shim deferred H06): [`docs/diagrams/hbm4_ctrl.mmd`](../../../docs/diagrams/hbm4_ctrl.mmd)

## Hierarchy

Leaf `hbm4_ctrl` today (what RTL actually instantiates):

```
hbm4_ctrl
  +-- bank / channel machines (chan_top grid; see rtl/)
  +-- ecc_*_i ports          (external; no ecc instance inside this leaf)
  +-- trefi_cycles_o         (tREFI source; also feeds subsystem refresh_mgr)
  +-- LEGACY gated 240-cycle DRFM smoke timer (leaf cocotb only; not
      integration-top path -- see H07-02)
```

**Not present in this leaf:** `addr_map_inst`, `refresh_mgr_inst`, `ecc_inst`
(leaf keeps external `ecc_*_i`). Sibling leafs live on subsystem
[`hw/subsystems/hbm4_ctrl_path/`](../../../subsystems/hbm4_ctrl_path/)
(H07-02 refresh; H07-03 addr_map + ecc). Diagrams that draw all three
*inside* this leaf remain wrong -- they are parented at the path top.

Parent (H07-03: refresh + addr_map + ecc wired):

```
hbm4_ctrl_path                 (subsystem)
  +-- u_trefi_ctrl             (H07-02 -- same tREFI ctrl as this leaf)
  +-- u_refresh_mgr            (H07-02 -- integration DRFM request path)
  +-- u_addr_map               (H07-03 -- SA/PA request decode)
  +-- u_ecc                    (H07-03 -- codec; ce/ue -> ctrl ecc_*_i)
  +-- hbm4_ctrl                (this leaf -- not yet parented here)
  +-- hbm4_phy_shim            (optional bind; leaf exists under hw/ip/)
```
## Phase-1 acceptance test

`hbm4_ctrl` elaborates with no Verilator warnings, passes
`yosys -p 'hierarchy -check'`, and a smoke cocotb test successfully drives
one ACT command after seeing one AXI AR request (DFI command path via
`dfi_*` / `cmd_*`; data path remains stubbed).

## Scenario traceback

Maps every `dv/coverplan.txt` bin to a repo-local scenario ID and cocotb test.
Scenario IDs are for coverplan/docs traceback (not JEDEC). Coverplan bins are
Phase-1 directed smoke; bank timers and datapath remain `[STUB]` (H02 / RFC 0003).

| bin | scenario | test | notes |
| --- | --- | --- | --- |
| `axi.bready_backpressure` | sc01 | `test_sc01_axi4_backpressure` | BREADY stall |
| `multichan.independent_rw` | sc02 | `test_sc02_multichan_independent` | per-channel RW |
| `multichan.refresh_all` | sc03 | `test_sc03_multichan_refresh_all` | refresh all chans |

H09 dual-AXI / QoS bins live in `dv/coverplan_qos.txt` with traceback in
`dv/README.md` (sc42..sc45). Do not merge into Phase-1 E2E
`coverplan_e2e.txt`.

## Reading order for new contributors

1. [`Plan.md` s4 prompt for `hbm4_ctrl`](../../../Plan.md)
2. [`docs/agent-prompts/hbm4_ctrl.md`](../../../docs/agent-prompts/hbm4_ctrl.md)
3. [`docs/spec/hbm4_timing.adoc`](../../../docs/spec/hbm4_timing.adoc)
4. LiteDRAM `litedram/core/bankmachine.py` (vendored under `third_party/litedram_ref/`).

## TODO before silicon

- Replace the 1-cycle bank-machine timer stub with the real tRCD/tRP/tRAS counters.
- Keep DFI command path honest; retire wrdata/rddata stubs when DPI lands (H05).
- `refresh_mgr` / `addr_map` / `ecc` wired at `hbm4_ctrl_path` (H07-02/03);
  retire leaf LEGACY DRFM timer when this leaf is parented under the
  subsystem. Parent ctrl under path + anti-stub cocotb remain H07-04+.
- Hook `addr_map` into all NumCh requesters in parallel (today: single
  instance on path decode ports; round-robin time-mux later).
