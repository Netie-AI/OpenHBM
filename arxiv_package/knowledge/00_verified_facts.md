# OpenHBM v0.2 — Verified Facts for arXiv Paper

> Single source of truth for Gemini. Every metric below was captured from live
> tool runs on 2026-05-26 and cross-referenced to files in this package.

## Identity

- **Project:** OpenHBM
- **Version:** v0.2.0
- **Repo:** https://github.com/Netie-AI/OpenHBM
- **License:** Apache-2.0
- **Organization:** Netie AI, Malaysia
- **IP core name:** `hbm4_ctrl`
- **Commit:** `bc95d62` (branch `feat/hbm4-ctrl-v0.2-pmu`)

## RTL Metrics (verified by eval harness)

- **RTL `.sv` files:** 14 (11 modules + 3 packages)
- **RTL source lines:** 2,654 (`wc -l rtl/*.sv` in this package)
- **sv2v flattened lines (RTL-only):** 2644 lines (`eval_results/hbm4_ctrl_flat.v`)
- **NUM_CHANNELS (DV default):** 4 (`verification/Makefile`)
- **NUM_BANKS per channel:** 16 (4 bank groups × 4 banks)

## Module List (exact filenames)

### Packages

- `hbm4_ctrl_pkg.sv`
- `hbm4_ctrl_axi4_pkg.sv`
- `hbm4_ctrl_dfi_pkg.sv`

### Modules

- `hbm4_ctrl_axi4_slave.sv`
- `hbm4_ctrl_bank_fsm.sv`
- `hbm4_ctrl_scheduler.sv`
- `hbm4_ctrl_dfi_bridge.sv`
- `hbm4_ctrl_pwrdn.sv`
- `hbm4_ctrl_trefi_ctrl.sv`
- `hbm4_ctrl_training.sv`
- `hbm4_ctrl_ras.sv`
- `hbm4_ctrl_pmu.sv`
- `hbm4_ctrl_chan_top.sv`
- `hbm4_ctrl.sv`

## Verification Results

- **Total cocotb tests:** 50
- **Pass/Fail:** `TESTS=50 PASS=50 FAIL=0 SKIP=0` (see `eval_results/sim_results.txt`)
- **Formal assertion/property lines (grep):** 30 (`eval_results/assertion_count.txt`)
- **Formal result:** `DONE (PASS, rc=0)` — SymbiYosys BMC depth 24, bitwuzla
- **nieda-eval:** 100.0/100 PASS (threshold 80)

```
PASS hbm4_ctrl: 100.0/100
│ hbm4_ctrl │ 100.0 │        80 │  PASS  │
EXIT:0
```

## Toolchain

| Tool | Version | Role |
|------|---------|------|
| Verilator | 5.047 (oss-cad-suite) | Simulation backend |
| cocotb | 2.0.1 | Python test framework |
| SymbiYosys | oss-cad-suite | Formal front-end |
| bitwuzla | oss-cad-suite | SMT solver (BMC) |
| sv2v | 0.0.12 | SV→Verilog for formal |
| Verible | oss-cad-suite | Lint |
| Python | 3.12.4 | Harness + tests |

## Phase Test Distribution

| Phase | Feature | New | Total |
|-------|-------------------------------|-----|-------|
| v0.1 | Bank FSM + scheduler | 8 | 8 |
| P1 | AXI4 full compliance | 2 | 10 |
| P2 | 16-channel scale-out (N=4 DV) | 2 | 12 |
| P3 | DFI 5.0 ctrlupd/phyupd | 5 | 15 |
| P4 | Power-down/self-refresh FSM | 5 | 20 |
| P5 | Temperature-aware refresh | 5 | 25 |
| P6 | Write-leveling/read-training | 5 | 30 |
| P7 | QoS DWRR scheduler | 5 | 35 |
| P8 | RAS / error injection | 5 | 40 |
| P9 | HBM4 PHY/DRAM models | 5 | 45 |
| P10 | Power management unit | 5 | 50 |

## Key Timing Parameters (in `hbm4_ctrl_pkg.sv`)

- T_CKE=3, T_CKESR=4, T_XSR=200, T_XPDLL=10
- TREFI_BASE=7800, TREFI_COLD=15600, TREFI_HOT=3900
- TRAIN_TIMEOUT=1024 (11-bit counter)
- QoS weights: W0=8, W1=4, W2=2, W3=1
- QOS_STARVATION_LIMIT=64
- RAS_LOG_DEPTH=8, RAS_CTR_W=16
- PMU_WINDOW=1024, PMU_THRESHOLD=768, PMU_IDLE_CNT=256

## Known Limitations (paper Section 7)

1. No silicon tapeout — FPGA bring-up not yet done
2. PHY/DRAM loopback is behavioural sim-only
3. ECC IP (`hw/ip/ecc/`) exists but not wired to datapath
4. `trefi_cycles_o` dangling — no `refresh_mgr` instantiated yet
5. Page-policy closed-page PMU output — bank FSM `force_pre` not wired
6. Full 32-channel HBM4 at 2048-bit DFI is v0.3 scope
7. UVM methodology not used (cocotb chosen for accessibility)
8. Mutation coverage not run in release gate (`--no-mutation`)

## Key Engineering Lessons (paper Section 5.4)

1. sv2v compilation order: package files must precede all RTL
2. pkg-qualified enum types required on ports for sv2v
3. Counter width rule: `$clog2(N+1)+1` bits minimum for value N
4. Unpacked arrays `[0:N-1]` required for cocotb Python access
5. `INJECT_EN` parameter replaces `` `ifdef SYNTHESIS`` for sv2v compat
6. `Timer(1, unit="ps")` after every `RisingEdge` for delta-cycle visibility
7. `.DEFAULT_GOAL := all` prevents `check-env` becoming Makefile default

## Formal Property Groups (in `verification/hbm4_ctrl_wrapper.sv`)

- Bank FSM liveness (v0.1 base): `a_no_rdwr_idle`, `a_rcd`, `a_ras`
- DFI encoding (P3): `ap_ctrlupd_hold`, `ap_no_cmd_ctrlupd`, `ap_phyupd_gated`
- Power-down safety: P4F1–P4F4
- Temperature band validity: P5F1–P5F4
- Training safety: P6F1–P6F4
- QoS correctness: P7F1–P7F4
- RAS correctness: P8F1–P8F4
- PMU correctness: P10F1–P10F4

P1 (AXI), P2 (multichan), and P9 (PHY) are cocotb-proven; dedicated SVA sets are v0.3.

## Gemini Master Prompt (paste as first message)

You are writing an arXiv preprint (cs.AR) titled:

**OpenHBM: An Open-Source Formally-Verified HBM4 Memory Controller with DFI 5.0 Compliance and Full-Stack Verification**

Use ONLY facts from this document and attached package files. Do not invent metrics.
Structure: Abstract (150w), Introduction, Background, Architecture, Verification
Methodology, Results (use tables in `tables/`), Limitations, Conclusion.
Replace figure placeholders with `figures/fig1`–`fig5`. Cite JEDEC HBM4 (JESD270-4),
DFI 5.0, SymbiYosys, cocotb, OpenTitan as related-work anchors.
