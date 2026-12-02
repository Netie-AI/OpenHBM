# OpenHBM Changelog

## v0.2.0 — 2026-05-26

### hbm4_ctrl — complete 10-phase implementation

| Phase | Feature | Cocotb tests (cumulative) | Agent-eval |
|-------|---------|---------------------------|------------|
| v0.1 | Bank FSM + round-robin scheduler | 5 | 100/100 |
| P1 | AXI4 full compliance (INCR/WRAP/DECERR) | 10 | 100/100 |
| P2 | Multi-channel scale-out (parameterized) | 12 | 100/100 |
| P3 | DFI 5.0 ctrlupd/phyupd handshake | 15 | 100/100 |
| P4 | Power-down / self-refresh FSM (T_XSR=200) | 20 | 100/100 |
| P5 | Temperature-aware refresh (COLD/NORMAL/HOT) | 25 | 100/100 |
| P6 | Write leveling / read training (1024-cycle timeout) | 30 | 100/100 |
| P7 | QoS DWRR scheduler (8/4/2/1 weights, P3 starvation guard) | 35 | 100/100 |
| P8 | RAS error injection (CE/UE, 8-entry FIFO, sat counters) | 40 | 100/100 |
| P9 | HBM4 PHY/DRAM behavioural models (DFI decode, loopback) | 45 | 100/100 |
| P10 | PMU (activity throttle, GATED state, page policy) | 50 | 100/100 |

### Deliverables

- **14** SystemVerilog sources under `hw/ip/hbm4_ctrl/rtl/` (11 modules + 3 packages)
- **50** cocotb tests in `hw/ip/hbm4_ctrl/dv/tests/test_hbm4_ctrl.py`
- **30** SVA `assert property` checks in `hw/ip/hbm4_ctrl/fpv/hbm4_ctrl_wrapper.sv` (SymbiYosys BMC, depth 24)
- PHY/DRAM behavioural models in `hw/ip/hbm4_ctrl/dv/model/`

### Verification

```bash
source ~/oss-cad-suite/environment
source .venv/bin/activate
python3 -m tools.agent_eval.harness.run --ip hbm4_ctrl --no-mutation
make -C hw/ip/hbm4_ctrl/dv   # 50/50 PASS, NUM_CHANNELS=4 default
sby -f hw/ip/hbm4_ctrl/fpv/hbm4_ctrl_liveness.sby
```

### Key technical decisions

- sv2v compilation order: package files → RTL → FPV wrapper (never hand-edit `*_flat.v`)
- pkg-qualified enum ports for sv2v typename resolution
- 11-bit counters for all timing values ≥ 1024 (prevents wrap-to-zero in formal BMC)
- `INJECT_EN` parameter replaces `` `ifndef SYNTHESIS`` for sv2v compatibility
- DV Makefile: `.DEFAULT_GOAL := all`, `check-env` guards oss-cad Verilator on PATH

## v0.1.0 — initial release

- Bank FSM, scheduler, refresh_mgr / ECC integration stubs
