# `hbm4_ctrl` — HBM4 memory controller (OpenHBM v0.2)

Apache-2.0 SystemVerilog controller with an AXI4 full slave front-end, per-channel
bank FSM grid, DFI 5.0 PHY interface, power/training/QoS/RAS/PMU subsystems, and
cocotb + SymbiYosys verification (50 tests, agent-eval 100/100).

Spec references (clean-room summaries only): `docs/spec/hbm4_timing.adoc`,
`docs/agent-prompts/hbm4_ctrl.md`.

## Port summary

| Group | Signals | Clock domain |
|-------|---------|--------------|
| AXI4 full | `aw*`, `w*`, `b*`, `ar*`, `r*` per channel | `clk_i` |
| Internal cmd | `cmd_valid_o`, `cmd_o`, `cmd_bank_o`, `cmd_row_o`, `cmd_col_o` | `clk_i` |
| DFI 5.0 | `dfi_*` per channel (see `hbm4_ctrl_dfi_pkg`) | `clk_i` |
| Power | `pwrdn_req_i`, `sref_req_i`, `exit_req_i`, `pw_state_o` | `clk_i` |
| Refresh | `temp_celsius_i`, `trefi_cycles_o`, `drfm_req_o` / `drfm_ack_i` | `clk_i` |
| Training | `wrlvl_req_i`, `rdlvl_req_i`, `dfi_*lvl_*`, `training_*` | `clk_i` |
| RAS | `ecc_*`, `inject_*`, `ce_intr_o`, `ras_log_*` | `clk_i` |
| PMU | `pmu_state_o`, `throttle_o`, `pmu_activity_cnt_o` | `clk_i` |

Reset: active-low asynchronous assert / synchronous deassert on `rst_ni`.

## Hierarchy (v0.2)

```text
hbm4_ctrl #(
  .NUM_CHANNELS(N)   // 1..16, DV default 4 via Makefile
)
  generate g_channel[ch]:
    hbm4_ctrl_chan_top
      u_axi   : hbm4_ctrl_axi4_slave
      u_sched : hbm4_ctrl_scheduler      // RR + QoS DWRR
      u_bank[*]: hbm4_ctrl_bank_fsm      // 16 banks
      u_dfi   : hbm4_ctrl_dfi_bridge
      u_pwrdn : hbm4_ctrl_pwrdn
      u_trefi : hbm4_ctrl_trefi_ctrl
      u_train : hbm4_ctrl_training
      u_ras   : hbm4_ctrl_ras
      u_pmu   : hbm4_ctrl_pmu
```

Packages: `hbm4_ctrl_pkg`, `hbm4_ctrl_axi4_pkg`, `hbm4_ctrl_dfi_pkg`.

## RTL file list (14)

| File | Role |
|------|------|
| `hbm4_ctrl.sv` | Top wrapper, channel generate |
| `hbm4_ctrl_chan_top.sv` | Per-channel integration |
| `hbm4_ctrl_axi4_slave.sv` | AXI4 full slave |
| `hbm4_ctrl_bank_fsm.sv` | Per-bank DRAM command FSM |
| `hbm4_ctrl_scheduler.sv` | Command arbitration |
| `hbm4_ctrl_dfi_bridge.sv` | CMD → DFI encoding |
| `hbm4_ctrl_pwrdn.sv` | Power-down / self-refresh |
| `hbm4_ctrl_trefi_ctrl.sv` | Temperature-aware tREFI |
| `hbm4_ctrl_training.sv` | WL / RL training sequencer |
| `hbm4_ctrl_ras.sv` | RAS logging and interrupts |
| `hbm4_ctrl_pmu.sv` | Activity PMU / throttle |
| `hbm4_ctrl_pkg.sv` | Shared types and timing |
| `hbm4_ctrl_axi4_pkg.sv` | AXI constants |
| `hbm4_ctrl_dfi_pkg.sv` | DFI widths and enums |

## Verification

```bash
# Cocotb (50 tests, NUM_CHANNELS=4)
make -C hw/ip/hbm4_ctrl/dv

# Agent-eval gate
python3 -m tools.agent_eval.harness.run --ip hbm4_ctrl --no-mutation

# Formal BMC (requires oss-cad sby + sv2v)
sby -f hw/ip/hbm4_ctrl/fpv/hbm4_ctrl_liveness.sby
```

Golden model: `dv/env/hbm4_ctrl_ref.py`.  
Formal wrapper: `fpv/hbm4_ctrl_wrapper.sv` (30 `assert property` checks).

## Parameters

| Parameter | Default (RTL) | DV Makefile |
|-----------|---------------|-------------|
| `NUM_CHANNELS` | 1 | 4 |
| `BANK_GROUPS` × `BANKS_PER_BG` | 4 × 4 = 16 banks | same |
| `T_RCD`, `T_RAS`, `T_RP`, `T_RC` | 4, 10, 4, 14 | same |

## Roadmap (post-v0.2)

- Reggen CSR top from `data/hbm4_ctrl.hjson`
- `hw/ip/ecc` on the read/write datapath
- `hw/vip/dramsim4` DPI co-simulation
- Scale formal wrapper to `NUM_CHANNELS=4` for cross-channel proofs
- FPGA map on Alveo HBM (U50/U55C)
