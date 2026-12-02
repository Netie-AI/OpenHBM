# hbm4_ctrl_path

Phase-1 **controller path** integration home (EPIC-H07 wire; EPIC-H08 E2E naming).

## Purpose

Own the parent that instantiates sibling leaf IPs beside / above
`hbm4_ctrl`:

| Instance | Leaf IP | Ticket | Status |
| -------- | ------- | ------ | ------ |
| `u_refresh_mgr` | `hw/ip/refresh_mgr/` | H07-02 | **wired** |
| `u_trefi_ctrl` | `hbm4_ctrl_trefi_ctrl` (ctrl leaf) | H07-02 | **wired** (tREFI source) |
| `u_addr_map` | `hw/ip/addr_map/` | H07-03 | **wired** |
| `u_ecc` | `hw/ip/ecc/` | H07-03 | **wired** |
| `hbm4_ctrl` | `hw/ip/hbm4_ctrl/` | present (leaf) | not yet parented here |
| `hbm4_phy_shim` (optional bind) | `hw/ip/hbm4_phy_shim/` | H06 leaf + H08 E2E | H08-02 directed E2E scNN (thin TB bind); DPI may residual-skip |

This directory is the G7 integration target named by
`docs/process/IP_HANDOFF_CHECKLIST.md`. Three siblings are instantiated;
cross-IP anti-stub + H07 coverplan live under `dv/` (H07-04). Mode B
orchestrator: `python util/lint/check_leaf_wire_ready.py` (H07-05;
wired into `make lint-docs`). **H08-01/02:** Phase-1 E2E coverplan +
directed `_scNN_` (`dv/coverplan_e2e.txt`,
`dv/tests/test_sc20_ctrl_path_e2e.py`). Prefer Docker for DPI green;
bare Windows may residual-skip. Not a JEDEC-compliance claim.

## Honesty (H07-03)

- `refresh_mgr` is instantiated as `u_refresh_mgr`. tREFI period comes
  from `hbm4_ctrl_trefi_ctrl`; a local countdown pulses `trefw_tick_i`.
- Integration DRFM request path: `u_refresh_mgr.drfm_pending_o` ->
  `drfm_req_o`. Leaf `hbm4_ctrl_chan_top` still carries a **gated**
  LEGACY 240-cycle smoke timer for leaf cocotb; that stub is not the
  integration-top path.
- `addr_map` is instantiated as `u_addr_map` on the SA/PA request
  decode path (`am_req_*` / `am_rsp_*` / flat `am_cfg_*`).
- `ecc` is instantiated as `u_ecc`. `ecc_ce_o` / `ecc_ue_o` are the
  ctrl-facing CE/UE sidebands; `ecc_err_bank/addr` are parent-supplied
  RAS location tags (passthrough).
- RFC 0003: ctrl AXI W/R datapath remains stubbed. Real codec instance
  here does **not** claim memory-accurate ChipKill or H08 E2E proven.
- Full `hbm4_ctrl` parent under this top remains later. No compliance
  claim from this wiring.
- `NOT_YET_WIRED=0` (addr_map + ecc landed).

## Layout

```text
hbm4_ctrl_path/
  README.md                 # this file
  rtl/hbm4_ctrl_path.sv     # refresh + addr_map + ecc (H07-02/03)
  dv/
    check_anti_stub.py      # structural anti-stub (bare Windows OK)
    coverplan.txt           # H07 sc01..sc04 cross-IP bins
    coverplan_e2e.txt       # Phase-1 E2E bins (H08-01/02)
    README.md               # Docker sim + Phase-1 E2E recipe
    Makefile                # Verilator cocotb + e2e-phase1 recipe
    tests/
      test_hbm4_ctrl_path_cross_ip.py  # pytest H07 sc01..sc03
      test_hbm4_ctrl_path_sim.py       # cocotb H07 sc04 (needs Verilator)
      test_sc20_ctrl_path_e2e.py       # H08-02 E2E sc20..sc23
```

## Cross-IP verify (H07-04)

```bash
python hw/subsystems/hbm4_ctrl_path/dv/check_anti_stub.py
python -m pytest hw/subsystems/hbm4_ctrl_path/dv/tests/test_hbm4_ctrl_path_cross_ip.py -q
# Docker sim (when openhbm-sim:local available):
# docker run --rm -v "$PWD":/work -w /work openhbm-sim:local \
#   make -C hw/subsystems/hbm4_ctrl_path/dv
```

## Phase-1 E2E recipe (H08-01/02)

Named coverplan: `hw/subsystems/hbm4_ctrl_path/dv/coverplan_e2e.txt`

Path: wired `hbm4_ctrl_path` leafs + `hbm4_phy_shim` + DRAMsim4 DPI
(`test_sc20_ctrl_path_e2e.py`).

```bash
# Prefer Docker (stranger-runnable when openhbm-sim:local is built):
docker run --rm -v "$PWD":/work -w /work openhbm-sim:local \
  make e2e-phase1

# Same recipe on a host with GNU make (no Docker):
make e2e-phase1
# or: make -C hw/subsystems/hbm4_ctrl_path/dv e2e-phase1
```

Bare Windows / no Docker residual: run the directed E2E pytest. DPI
nodes skip with explicit H08-02 residual when `libdramsim4_dpi` cannot
load. Do **not** invent JEDEC compliance:

```bash
python -m pytest hw/subsystems/hbm4_ctrl_path/dv/tests/test_sc20_ctrl_path_e2e.py -q
```

## Scenario traceback

Maps every `dv/coverplan_e2e.txt` Phase-1 E2E bin to a repo-local
scenario ID and directed test under `dv/tests/`. Scenario IDs are for
coverplan/docs traceback (not JEDEC). DPI bins may residual-skip on
hosts without loadable `libdramsim4_dpi` (H08-02); traceback still
names the resolving test.

| bin | scenario | test | notes |
| --- | --- | --- | --- |
| `ctrl_path_e2e.sc01_wired_leafs_present` | sc20 | `test_sc20_e2e_wired_leafs_present` | wired addr_map/ecc/refresh_mgr anti-stub |
| `ctrl_path_e2e.sc02_phy_shim_dfi_bind` | sc21 | `test_sc21_e2e_phy_shim_dfi_bind` | phy_shim DFI CA -> BFM vocab (thin TB) |
| `ctrl_path_e2e.sc03_dramsim4_dpi_act_rd` | sc22 | `test_sc22_e2e_dramsim4_dpi_act_rd` | DRAMsim4 DPI ACT/RD; may residual-skip |
| `ctrl_path_e2e.sc04_composed_ctrl_path_shim_dramsim4` | sc23 | `test_sc23_e2e_composed_ctrl_path_shim_dramsim4` | composed path; may residual-skip |

Lint: `python util/lint/check_coverplan_traceback.py` (leafs + E2E).

## Ports (H07-03 surface)

| name | dir | notes |
| ---- | --- | ----- |
| `clk_i` / `rst_ni` | in | single domain |
| `temp_celsius_i` | in | into `hbm4_ctrl_trefi_ctrl` |
| `trefi_cycles_o` | out | published tREFI period |
| `act_valid_i` / `act_bg_i` / `act_ba_i` / `act_row_i` | in | PRAC activations |
| `credit_release_i` | in | refresh_mgr credit return |
| `drfm_req_o` / `drfm_ack_i` | out/in | integration DRFM handshake |
| `drfm_target_*_o` | out | latched DRFM target |
| `prac_overflow_alert_o` | out | PRAC overflow |
| `am_req_*` / `am_rsp_*` | in/out | addr_map SA/PA handshake |
| `am_cfg_*` | in | addr_map flat CSR bundle |
| `ecc_data_i` / `ecc_check_i` | in | codec inputs |
| `ecc_data_o` / `ecc_check_o` / `ecc_syndrome_o` | out | codec outputs |
| `ecc_ce_o` / `ecc_ue_o` | out | bind to ctrl `ecc_ce_i` / `ecc_ue_i` |
| `ecc_err_bank_i` / `ecc_err_addr_i` | in | RAS location tags in |
| `ecc_err_bank_o` / `ecc_err_addr_o` | out | passthrough to ctrl `ecc_err_*_i` |
