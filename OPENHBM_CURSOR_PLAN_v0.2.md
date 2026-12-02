# OPENHBM — CURSOR AGENT MASTER PLAN v0.2
# From Prototype → Production-Grade HBM4 Controller IP

Repo: /mnt/c/Users/oojia/OpenHBM  (WSL2, Ubuntu, i7-13700H, 56GB RAM)
Active branch: feat/hbm4-ctrl-v0.1 → new branch: feat/hbm4-ctrl-v0.2
Venv for windows : source .venv/Scripts/activate
Venv for WSL: source ~/OpenHBM/.venv/bin/activate
OSS CAD: source ~/oss-cad-suite/environment
Always activate BOTH before any terminal command.
Never push to main. Never run sby or nieda-eval without timeout prefix.

fir VEBV if 

---

## PHASE MAP (execute in order — each phase unlocks the next)

| Phase | Name                        | Target Score Impact  | Est. Complexity |
|-------|-----------------------------|----------------------|-----------------|
| P1    | AXI4 Full Compliance        | elab +5, sim +5      | Medium          |
| P2    | 16-Channel Scale-Out        | elab +5, cov +5      | Medium-High     |
| P3    | DFI 5.0 Interface           | formal +10, elab +5  | High            |
| P4    | Power-Down FSM              | sim +5, formal +5    | Medium          |
| P5    | Temperature-Aware Refresh   | sim +5, cov +5       | Medium          |
| P6    | Write Leveling / Rd Training| formal +5, sim +5    | Medium-High     |
| P7    | QoS + Priority Scheduler    | sim +5, cov +5       | Medium          |
| P8    | RAS / Error Injection       | formal +5, sim +5    | High            |
| P9    | HBM4 PHY Stub (SerDes)      | elab +10, formal +5  | Very High       |
| P10   | Power Management Unit       | sim +5, cov +5       | High            |

---

## RULES INHERITED FROM v0.1 (never violate)

- sv2v order: pkg.sv → top.sv → fpv/abs.sv → fpv/wrapper.sv
- SBY [files]: repo-root-relative paths; cwd=ctx.repo_root in formal.py
- No #delays in synthesisable code; OPENHBM_FPV guard for formal clock gen
- `default_nettype none at top, `default_nettype wire at bottom
- always_ff not always @(posedge)
- No int unsigned for vars that get bit-sliced — use logic [N-1:0]
- Loop vars: use int unsigned with explicit cast if sliced
- Timer(1, unit="ps") after RisingEdge in ALL cocotb _step/_drive helpers
- COCOTB_RESULTS_FILE=$(CURDIR)/results.xml in dv/Makefile
- export PYTHONPATH := $(CURDIR)/tests:$(PYTHONPATH) in dv/Makefile
- EXTRA_ARGS for Verilator -G params; CUSTOM_COMPILE_DEPS += $(CURDIR)/Makefile
- SBY: solver smtbmc bitwuzla; depth <= 20; timeout 300
- Verilator -I<dir> glued (no space)
- verible-verilog-lint at /usr/local/bin/verible-verilog-lint
- git config user.name / user.email before any commit attempt

---

## PHASE 1 — AXI4 Full Compliance
### Branch: feat/hbm4-ctrl-v0.2-axi4

**Goal:** Replace the AXI4-like interface in hbm4_ctrl.sv with a fully
spec-compliant AXI4 slave interface (AMBA AXI4 Protocol Spec IHI0022H).

### Files to create / modify

```
hw/ip/hbm4_ctrl/rtl/
  hbm4_ctrl_axi4_pkg.sv    — NEW: AXI4 ID/LEN/SIZE/BURST/RESP typedefs
  hbm4_ctrl_axi4_slave.sv  — NEW: AXI4 slave channel decoder + splitter
  hbm4_ctrl.sv             — MODIFY: replace ad-hoc ports with AXI4 slave instance
  hbm4_ctrl_pkg.sv         — ADD: AXI_ID_W, AXI_ADDR_W, AXI_DATA_W params
```

### AXI4 channels required (all 5)

```systemverilog
// Write Address Channel
input  logic [AXI_ID_W-1:0]   awid_i,
input  logic [AXI_ADDR_W-1:0] awaddr_i,
input  logic [7:0]             awlen_i,    // burst length - 1
input  logic [2:0]             awsize_i,   // bytes per beat (log2)
input  logic [1:0]             awburst_i,  // FIXED/INCR/WRAP
input  logic                   awvalid_i,
output logic                   awready_o,

// Write Data Channel
input  logic [AXI_DATA_W-1:0]   wdata_i,
input  logic [AXI_DATA_W/8-1:0] wstrb_i,
input  logic                     wlast_i,
input  logic                     wvalid_i,
output logic                     wready_o,

// Write Response Channel
output logic [AXI_ID_W-1:0] bid_o,
output logic [1:0]           bresp_o,   // OKAY/SLVERR/DECERR/EXOKAY
output logic                 bvalid_o,
input  logic                 bready_i,

// Read Address Channel
input  logic [AXI_ID_W-1:0]   arid_i,
input  logic [AXI_ADDR_W-1:0] araddr_i,
input  logic [7:0]             arlen_i,
input  logic [2:0]             arsize_i,
input  logic [1:0]             arburst_i,
input  logic                   arvalid_i,
output logic                   arready_o,

// Read Data Channel
output logic [AXI_ID_W-1:0]   rid_o,
output logic [AXI_DATA_W-1:0] rdata_o,
output logic [1:0]             rresp_o,
output logic                   rlast_o,
output logic                   rvalid_o,
input  logic                   rready_i,
```

### hbm4_ctrl_axi4_slave.sv implementation spec

```
- Separate AR/AW FIFOs depth=4 (simple shift-register; no external FIFO macro)
- Address → bank_addr_t decoder:
    bank_group = awaddr[COL_W + BANK_PER_BG_W + BANK_GROUP_W - 1 : COL_W + BANK_PER_BG_W]
    bank       = awaddr[COL_W + BANK_PER_BG_W - 1 : COL_W]
    row        = awaddr[COL_W + BANK_PER_BG_W + BANK_GROUP_W + ROW_W - 1 : COL_W + BANK_PER_BG_W + BANK_GROUP_W]
    col        = awaddr[COL_W-1:0]
- Burst expander: INCR only for v0.2 (flag DECERR on WRAP/FIXED)
- ID tracking: outstanding_id_q[$] queue, depth = AXI_ID_W (max 16 outstanding)
- wready gated by AW queue non-empty
- bresp fires after last WR accepted by scheduler
```

### AXI4 formal properties to add to wrapper

```systemverilog
// P1.F1: awready must deassert after awvalid+awready if FIFO full
// P1.F2: bid must match awid of oldest outstanding write
// P1.F3: rlast must assert exactly on beat awlen+1 of a burst
// P1.F4: no read data before arvalid+arready handshake
```

### New DV tests (add to test_hbm4_ctrl.py)

```python
test_axi4_single_write:        AW→W→B handshake, check bresp=OKAY
test_axi4_single_read:         AR→R, check rlast on final beat
test_axi4_burst_write_incr:    awlen=3 (4-beat INCR burst), all beats accepted
test_axi4_burst_read_incr:     arlen=3, 4 rdata beats, rlast on beat 4
test_axi4_id_tracking:         Two outstanding writes diff IDs, bid matches awid
test_axi4_wrap_decerr:         awburst=WRAP → bresp=DECERR (not supported in v0.2)
test_axi4_backpressure:        bready=0 held 10 cycles; bvalid stays asserted
```

### Eval targets after P1
lint 10, elab 10, sim_pass 25 (11 tests), func_cov 20, formal 25 = 90+

---

## PHASE 2 — 16-Channel Scale-Out
### Branch: feat/hbm4-ctrl-v0.2-multichan (branch from P1)

**Goal:** Parameterise hbm4_ctrl.sv to support NUM_CHANNELS=1..16.
Each channel is an independent AXI4 slave + 16-bank cluster.

### Files to create / modify

```
hw/ip/hbm4_ctrl/rtl/
  hbm4_ctrl_pkg.sv       — ADD: NUM_CHANNELS parameter (default 4)
  hbm4_ctrl.sv           — MODIFY: generate NUM_CHANNELS instances of
                           hbm4_ctrl_axi4_slave + bank_fsm[16]
  hbm4_ctrl_chan_top.sv  — NEW: single-channel wrapper (reuse per-channel)
  hbm4_ctrl_pkg.sv       — ADD: chan_id_t typedef
```

### hbm4_ctrl.sv generate block

```systemverilog
genvar ch;
generate
  for (ch = 0; ch < NUM_CHANNELS; ch++) begin : g_channel
    hbm4_ctrl_chan_top #(
      .CHAN_ID     (ch[CHAN_ID_W-1:0]),
      .BANK_GROUPS (BANK_GROUPS),
      .BANKS_PER_BG(BANKS_PER_BG),
      .ROW_W       (ROW_W),
      .COL_W       (COL_W),
      .T_RCD       (T_RCD),
      .T_RAS       (T_RAS),
      .T_RP        (T_RP),
      .T_RC        (T_RC)
    ) u_chan (
      .clk_i       (clk_i),
      .rst_ni      (rst_ni),
      // AXI4 per-channel ports (sliced from packed arrays)
      .awvalid_i   (awvalid_i[ch]),
      // ... all AXI4 per-channel
      .cmd_valid_o (chan_cmd_valid[ch]),
      .cmd_o       (chan_cmd[ch]),
      .drfm_req_o  (drfm_req_o[ch])
    );
  end
endgenerate
```

### Port changes: all scalar ports become [NUM_CHANNELS-1:0] arrays

```
drfm_req_o  → logic [NUM_CHANNELS-1:0] drfm_req_o
drfm_ack_i  → logic [NUM_CHANNELS-1:0] drfm_ack_i
cmd_valid_o → logic [NUM_CHANNELS-1:0] cmd_valid_o
```

### DV additions

```python
test_multichan_independent:    Ch0 and Ch1 simultaneous RW, no cross-channel interference
test_multichan_refresh_all:    REF fires on all channels; drfm_req_o[15:0] all assert
test_multichan_bank_conflict:  Same bank, different channels — independent resolution
```

### Verilator EXTRA_ARGS for multi-channel test

```makefile
EXTRA_ARGS += -GNUM_CHANNELS=4
```

---

## PHASE 3 — DFI 5.0 Interface
### Branch: feat/hbm4-ctrl-v0.2-dfi (branch from P2)

**Goal:** Add a DFI 5.0 compliant controller-PHY interface layer between
the bank FSM command bus and the physical DRAM signals. This is the
industry-standard interface that real PHY vendors (Rambus, Cadence, Synopsys)
implement against.

Reference: JEDEC DFI 5.0 Specification (open standard, freely available).

### New files

```
hw/ip/hbm4_ctrl/rtl/
  hbm4_ctrl_dfi_pkg.sv    — DFI 5.0 signal typedefs and parameter set
  hbm4_ctrl_dfi_intf.sv   — SystemVerilog interface for DFI bus
  hbm4_ctrl_dfi_bridge.sv — Translate internal cmd_e → DFI 5.0 signals
```

### DFI 5.0 signal subset to implement (HBM4 relevant)

```systemverilog
// DFI Control signals (per channel, per rank)
output logic [DFI_ADDR_W-1:0]   dfi_address_o,      // multiplexed CA bus
output logic                     dfi_ras_n_o,
output logic                     dfi_cas_n_o,
output logic                     dfi_we_n_o,
output logic [DFI_BG_W-1:0]     dfi_bank_group_o,
output logic [DFI_BANK_W-1:0]   dfi_bank_o,
output logic                     dfi_cs_n_o,
output logic                     dfi_cke_o,
output logic                     dfi_odt_o,
output logic                     dfi_reset_n_o,

// DFI Write path
output logic [DFI_DATA_W-1:0]   dfi_wrdata_o,
output logic [DFI_DATA_W/8-1:0] dfi_wrdata_mask_o,
output logic                     dfi_wrdata_en_o,
input  logic                     dfi_wrdata_ack_i,   // PHY write FIFO not full

// DFI Read path
input  logic [DFI_DATA_W-1:0]   dfi_rddata_i,
input  logic                     dfi_rddata_valid_i,
output logic                     dfi_rddata_en_o,    // enable read capture window

// DFI Timing interface (DFI 5.0 dynamic update)
output logic                     dfi_ctrlupd_req_o,
input  logic                     dfi_ctrlupd_ack_i,
input  logic                     dfi_phyupd_req_i,
output logic                     dfi_phyupd_ack_o,

// DFI Low Power interface
output logic                     dfi_lp_ctrl_req_o,
output logic [3:0]               dfi_lp_ctrl_wakeup_o,
input  logic                     dfi_lp_ctrl_ack_i,
output logic                     dfi_lp_data_req_o,
input  logic                     dfi_lp_data_ack_i,

// DFI Per-bit deskew (training hooks — Phase 6)
output logic                     dfi_rdlvl_req_o,
input  logic                     dfi_rdlvl_gate_req_i,
output logic                     dfi_wrlvl_req_o,
input  logic [DFI_DATA_W-1:0]   dfi_wrlvl_strobe_i,
```

### DFI command encoding (cmd_e → DFI CA bus)

```
cmd_e::ACT  → dfi_ras_n=0, dfi_cas_n=1, dfi_we_n=1, addr=row
cmd_e::RD   → dfi_ras_n=1, dfi_cas_n=0, dfi_we_n=1, addr=col | (1<<10 for AP)
cmd_e::WR   → dfi_ras_n=1, dfi_cas_n=0, dfi_we_n=0, addr=col
cmd_e::PRE  → dfi_ras_n=0, dfi_cas_n=1, dfi_we_n=0
cmd_e::REF  → dfi_ras_n=0, dfi_cas_n=0, dfi_we_n=1
cmd_e::NOP  → all high (deselect)
```

### DFI PHY Update protocol FSM

```
IDLE → CTRLUPD_REQ (assert dfi_ctrlupd_req_o) → wait dfi_ctrlupd_ack_i
     → CTRLUPD_ACTIVE → IDLE
IDLE → PHYUPD_REQ_IN (dfi_phyupd_req_i rises) → assert dfi_phyupd_ack_o
     → wait phyupd_req_i deasserts → deassert ack → IDLE
```

### DFI formal properties

```systemverilog
// P3.F1: dfi_ctrlupd_req must be held until ack
property p_ctrlupd_hold;
  @(posedge clk_i) dfi_ctrlupd_req_o && !dfi_ctrlupd_ack_i |=>
    dfi_ctrlupd_req_o;
endproperty

// P3.F2: No command issued during CTRLUPD window
property p_no_cmd_during_ctrlupd;
  @(posedge clk_i) (dfi_ctrlupd_req_o && dfi_ctrlupd_ack_i) |->
    (dfi_ras_n_o && dfi_cas_n_o && dfi_we_n_o);
endproperty

// P3.F3: phyupd_ack must not assert without phyupd_req
property p_phyupd_ack_gated;
  @(posedge clk_i) dfi_phyupd_ack_o |-> dfi_phyupd_req_i;
endproperty
```

### DV test additions

```python
test_dfi_act_encoding:      ACT cmd → correct ras_n/cas_n/we_n encoding on DFI bus
test_dfi_rd_col_addr:       RD cmd → col address on dfi_address, rddata_en pulses
test_dfi_wr_data_path:      WR cmd → wrdata_en + wrdata stable tDFI_WRDATA_DELAY cycles
test_dfi_ctrlupd_handshake: ctrlupd_req held until ack; no cmds during window
test_dfi_phyupd_ack:        phyupd_req_i → ack asserted next cycle, held until deasserted
test_dfi_lp_entry:          lp_ctrl_req asserts on power-down request; ack clears it
```

---

## PHASE 4 — Power-Down FSM States
### Branch: feat/hbm4-ctrl-v0.2-pwrdn (branch from P3)

**Goal:** Extend hbm4_ctrl_bank_fsm.sv and add a channel-level power
controller that implements Self-Refresh Entry/Exit and Power-Down Entry/Exit.

### New bank_state_e entries to add

```systemverilog
typedef enum logic [3:0] {
  BANK_IDLE       = 4'd0,
  BANK_ACT        = 4'd1,  // tRCD countdown
  BANK_ACTIVE     = 4'd2,  // row open
  BANK_WAIT_RAS   = 4'd3,  // tRAS enforced post-RD/WR before PRE
  BANK_PRE        = 4'd4,  // tRP countdown
  BANK_REFRESH    = 4'd5,  // tRFC countdown  ← existing
  BANK_PD         = 4'd6,  // Power Down      ← NEW
  BANK_SREF       = 4'd7,  // Self Refresh    ← NEW
  BANK_SREF_EXIT  = 4'd8   // tXSR countdown  ← NEW
} bank_state_e;
```

### New file: hbm4_ctrl_pwrdn.sv

```
Module: hbm4_ctrl_pwrdn
Purpose: Channel-level power state controller
Ports:
  clk_i, rst_ni
  all_banks_idle_i        — AND of bank_state == IDLE across all 16 banks
  pwrdn_req_i             — from PMU or CSR register
  sref_req_i              — from PMU (longer idle threshold)
  pwrdn_ack_o             — DFI lp_ctrl_ack_i received
  sref_ack_o
  exit_req_i              — new AXI4 access arrived
  dfi_lp_ctrl_req_o
  dfi_lp_ctrl_wakeup_o    — 4-bit wakeup time code
  dfi_lp_data_req_o
  cke_o                   — drives dfi_cke to PHY (CKE low = PD/SREF)
  inhibit_cmds_o          — gate all bank FSM command issue

FSM states: ACTIVE → PD_REQ → PD → PD_EXIT → ACTIVE
            ACTIVE → SREF_REQ → SREF → SREF_EXIT → tXSR_COUNT → ACTIVE
```

### Timing parameters to add to pkg

```systemverilog
parameter int unsigned T_CKE     = 3;    // cycles CKE setup
parameter int unsigned T_CKESR   = 4;    // CKE in SR
parameter int unsigned T_XSR     = 200;  // Self-refresh exit latency (cycles)
parameter int unsigned T_XPDLL   = 10;   // PD exit to first CMD
```

### Formal properties for power-down

```systemverilog
// P4.F1: No CMD issued when inhibit_cmds_o asserted
// P4.F2: cke_o only deasserts after all_banks_idle
// P4.F3: CKE reasserts before first command after exit
// P4.F4: tXSR respected — no CMD for T_XSR cycles after SREF exit
```

### DV tests

```python
test_powerdown_entry_exit:    idle 50 cycles → pwrdn_req; verify CKE low, dfi_lp_req
test_powerdown_wakeup:        AXI4 req during PD → exit latency respected before cmd
test_selfref_entry:           sref_req_i → CKE low, REF issued, SREF state
test_selfref_exit_timing:     exit_req → tXSR cycles no cmd → cmd issued at T_XSR+1
test_no_cmd_during_pd:        assert no DFI commands while cke_o == 0
```

---

## PHASE 5 — Temperature-Aware Refresh (tREFI Adjustment)
### Branch: feat/hbm4-ctrl-v0.2-tempref (branch from P4)

**Goal:** Implement JEDEC-standard temperature-aware refresh rate scaling.
Above 85°C, tREFI halves. Below 45°C, tREFI can be extended 2x.
Interface to an external temperature sensor via a simple valid/data bus.

### New file: hbm4_ctrl_trefi_ctrl.sv

```
Module: hbm4_ctrl_trefi_ctrl
Purpose: Dynamic tREFI calculation based on DRAM temperature
Ports:
  clk_i, rst_ni
  temp_valid_i            — new temperature sample available
  temp_celsius_i [7:0]    — unsigned, 0..255 °C (from DRAM MR18/MR19 readout)
  trefi_cycles_o [15:0]   — current tREFI in clock cycles (fed to refresh_mgr)
  temp_range_o [1:0]      — 00=cold(<45), 01=normal(45-85), 10=hot(>85)

Parameters:
  TREFI_NORMAL_CYCLES = 7800    // 7.8 µs @ 1GHz
  TREFI_HOT_CYCLES    = 3900    // halved above 85°C
  TREFI_COLD_CYCLES   = 15600   // doubled below 45°C

Logic:
  always_ff: on temp_valid_i sample, compare temp_celsius_i thresholds
  Output trefi_cycles_o is registered (never glitchy)
  Hysteresis: 2°C band around threshold transitions
```

### Integration in hbm4_ctrl.sv

```systemverilog
hbm4_ctrl_trefi_ctrl u_trefi (
  .clk_i          (clk_i),
  .rst_ni         (rst_ni),
  .temp_valid_i   (temp_valid_i),
  .temp_celsius_i (temp_celsius_i),
  .trefi_cycles_o (trefi_dynamic)
);
// Pass trefi_dynamic to refresh_mgr via drfm_trefi_o port
```

### New top-level ports

```systemverilog
input  logic        temp_valid_i,
input  logic [7:0]  temp_celsius_i,
output logic [15:0] trefi_cycles_o,   // expose for monitoring
output logic [1:0]  temp_range_o,
```

### Formal properties

```systemverilog
// P5.F1: trefi_cycles_o in {COLD, NORMAL, HOT} only (no intermediate garbage)
// P5.F2: trefi changes only when temp_valid_i asserted
// P5.F3: hysteresis — no oscillation between two values in same cycle
```

### DV tests

```python
test_trefi_normal_temp:       temp=60 → trefi = TREFI_NORMAL_CYCLES
test_trefi_hot:               temp=90 → trefi = TREFI_HOT_CYCLES (halved)
test_trefi_cold:              temp=30 → trefi = TREFI_COLD_CYCLES (doubled)
test_trefi_hysteresis:        temp=85 → 84 → 86 → no oscillation, clean transition
test_trefi_refresh_rate:      verify REF interval tracks trefi_cycles_o dynamically
```

---

## PHASE 6 — Write Leveling / Read Training Hooks
### Branch: feat/hbm4-ctrl-v0.2-training (branch from P5)

**Goal:** Add DFI 5.0 training mode hooks that allow a PHY to perform
write leveling (align DQS to CK) and read gate training (align read capture).
Controller provides request/grant; PHY executes training and returns done.

### New file: hbm4_ctrl_training.sv

```
Module: hbm4_ctrl_training
Purpose: Training sequencer — orchestrates DFI training signals
Ports:
  clk_i, rst_ni
  training_req_i          — from CSR register (software-initiated)
  training_type_i [1:0]   — 00=WRLVL, 01=RDGATE, 10=RDEYE, 11=WREYE
  training_done_o
  training_err_o

  // DFI training signals
  dfi_wrlvl_req_o
  dfi_wrlvl_en_o
  dfi_wrlvl_strobe_i [DFI_DATA_W-1:0]
  dfi_rdlvl_req_o
  dfi_rdlvl_gate_req_o
  dfi_rdlvl_load_mr_i

  // Inhibit normal traffic during training
  inhibit_normal_cmds_o

Training FSM:
  IDLE → CHECK_TYPE → WRLVL_REQ → WRLVL_WAIT → WRLVL_DONE → IDLE
                    → RDGATE_REQ → RDGATE_WAIT → RDGATE_DONE → IDLE
  Timeout counter: if PHY does not respond in 1024 cycles → training_err_o
```

### Write leveling sequence

```
1. Assert dfi_wrlvl_req_o
2. Wait dfi_wrlvl_en_i from PHY (PHY enters leveling mode)
3. Issue MRS command to DRAM (ODT config for leveling)
4. Monitor dfi_wrlvl_strobe_i for each byte lane
5. Controller records per-lane delay (expose via CSR)
6. Deassert dfi_wrlvl_req_o → PHY exits
7. Assert training_done_o
```

### CSR additions (data/hbm4_ctrl.hjson)

```hjson
{
  name: "TRAINING_CTRL",
  swaccess: "rw", hwaccess: "hro",
  fields: [ {bits: "0", name: "WRLVL_REQ"},
            {bits: "1", name: "RDGATE_REQ"},
            {bits: "8", name: "TRAINING_DONE", swaccess: "ro"},
            {bits: "9", name: "TRAINING_ERR",  swaccess: "ro"} ]
},
{
  name: "WRLVL_RESULT_0",  // byte lanes 3:0
  swaccess: "ro", hwaccess: "hwo",
  fields: [ {bits: "31:0", name: "DELAY_TAPS"} ]
}
```

### Formal properties

```systemverilog
// P6.F1: inhibit_normal_cmds_o held for full duration of training
// P6.F2: training_done_o only asserts after req deasserted by PHY
// P6.F3: timeout always fires if PHY never responds (within 1024 cycles)
// P6.F4: training_err and training_done mutually exclusive
```

### DV tests

```python
test_wrlvl_basic:             Assert WRLVL_REQ; PHY model responds; done asserted
test_rdgate_basic:            Assert RDGATE_REQ; PHY model responds; done asserted
test_training_timeout:        PHY model holds req without ack; err asserts at 1024 cyc
test_no_traffic_during_train: Verify AXI4 req stalled during training window
test_training_result_csr:     WRLVL_RESULT_0 updated after successful leveling
```

---

## PHASE 7 — QoS + Priority Scheduler
### Branch: feat/hbm4-ctrl-v0.2-qos (branch from P6)

**Goal:** Replace the round-robin scheduler in hbm4_ctrl_scheduler.sv with
a QoS-aware weighted priority scheduler supporting 4 priority classes.

### hbm4_ctrl_scheduler.sv full rewrite spec

```
Priority classes: P0 (urgent) > P1 (high) > P2 (normal) > P3 (background)
Weights: P0=8, P1=4, P2=2, P3=1 (configurable via parameters)

AXI4 QoS mapping:
  awqos[3:2] == 2'b11 → P0
  awqos[3:2] == 2'b10 → P1
  awqos[3:2] == 2'b01 → P2
  awqos[3:2] == 2'b00 → P3

Scheduling algorithm: Deficit Weighted Round Robin (DWRR)
  - Each class has a deficit counter
  - Serve highest-priority non-empty queue with remaining deficit
  - On deficit exhaustion, replenish from weight and move to next class
  - Starvation prevention: P3 guaranteed minimum 1 slot per 64 cycles

Bank-level policies:
  - Open-page policy: prefer same-row requests (row hit = no ACT/PRE overhead)
  - Closed-page policy: PRE after every RD/WR (reduces row conflicts)
  - Adaptive: switch based on hit rate counter (configurable threshold)

Reorder buffer: 4-entry out-of-order completion (AXI4 ID tracking)
```

### New ports to add

```systemverilog
input  logic [3:0]  awqos_i [NUM_CHANNELS-1:0],  // per-channel AXI QoS
input  logic [3:0]  arqos_i [NUM_CHANNELS-1:0],
input  logic [1:0]  page_policy_i,               // 00=open, 01=closed, 10=adaptive
output logic [31:0] sched_stats_o,               // hit/miss counters for tuning
```

### Formal properties

```systemverilog
// P7.F1: P0 request served within 4 cycles (bounded latency)
// P7.F2: No P3 starvation — served at least once per 64 cycles
// P7.F3: Same bank, same row → prefer row-hit scheduling
// P7.F4: DWRR deficit never underflows below 0
```

### DV tests

```python
test_qos_p0_priority:         P0 and P3 simultaneous; P0 served first
test_qos_no_starvation:       P0 flood for 200 cycles; P3 still served >=3 times
test_page_policy_open:        Repeated same-row access; no ACT/PRE between them
test_page_policy_closed:      PRE after every RD even with same-row next request
test_page_policy_adaptive:    Low hit rate → auto-switch to closed-page
test_dwrr_weights:            measure serving ratio P0:P1:P2:P3 over 1000 cycles
test_reorder_completion:      4 outstanding requests; completions reordered by ID
```

---

## PHASE 8 — RAS / Error Injection
### Branch: feat/hbm4-ctrl-v0.2-ras (branch from P7)

**Goal:** Add Reliability, Availability, and Serviceability infrastructure:
ECC integration hooks, error logging, error injection for DV, and
correctable/uncorrectable error reporting via AXI4 interrupt.

### New file: hbm4_ctrl_ras.sv

```
Module: hbm4_ctrl_ras
Purpose: Error detection, logging, injection control
Ports:
  clk_i, rst_ni
  // From ECC IP (already in repo)
  ecc_ce_i              — correctable error from hw/ip/ecc
  ecc_ue_i              — uncorrectable error from hw/ip/ecc
  ecc_addr_i [39:0]     — failing address
  ecc_syndrome_i [7:0]  — syndrome for diagnosis

  // Error injection (DV only, guarded by OPENHBM_FPV or SIM define)
  inject_ce_i           — force correctable error on next RD
  inject_ue_i           — force uncorrectable error on next RD
  inject_addr_i [39:0]  — target address for injection

  // Output
  irq_ce_o              — level interrupt, correctable error
  irq_ue_o              — level interrupt, uncorrectable error
  err_log_valid_o       — new entry in error log
  err_log_addr_o [39:0]
  err_log_type_o [1:0]  // 00=none, 01=CE, 10=UE
  err_count_ce_o [15:0] — saturating counter
  err_count_ue_o [15:0]
```

### Error log FIFO spec

```
Depth: 8 entries (enough to capture burst errors)
Entry: {addr[39:0], type[1:0], timestamp[31:0]}
Full behaviour: oldest entry overwritten (circular), log_overflow flag set
Drain: AXI4 read of ERR_LOG_0..7 CSRs
```

### CSR additions

```hjson
{name: "ERR_COUNT_CE",  swaccess: "ro", hwaccess: "hwo"},
{name: "ERR_COUNT_UE",  swaccess: "ro", hwaccess: "hwo"},
{name: "ERR_INJECT",    swaccess: "rw", hwaccess: "hro",
  fields: [{bits:"0", name:"INJECT_CE"}, {bits:"1", name:"INJECT_UE"},
           {bits:"2", name:"INJECT_EN"}]},
{name: "ERR_LOG_0",     swaccess: "ro", hwaccess: "hwo"},  // oldest entry
// ... ERR_LOG_1 through ERR_LOG_7
{name: "ERR_STATUS",    swaccess: "rw1c", hwaccess: "hwo",
  fields: [{bits:"0", name:"CE_PENDING"}, {bits:"1", name:"UE_PENDING"},
           {bits:"2", name:"LOG_OVERFLOW"}]}
```

### Formal properties

```systemverilog
// P8.F1: irq_ce_o must not assert without ecc_ce_i (no spurious interrupt)
// P8.F2: irq_ue_o causes inhibit_cmds until software clears ERR_STATUS
// P8.F3: err_count_ce saturates at 16'hFFFF (never wraps)
// P8.F4: inject_* only reachable under `ifndef SYNTHESIS guard
```

### DV tests

```python
test_ce_irq_fires:            ecc_ce_i pulse → irq_ce_o asserts, count increments
test_ue_irq_fires:            ecc_ue_i pulse → irq_ue_o asserts, cmds inhibited
test_ue_clears_on_sw_ack:     write ERR_STATUS[1]=1 → irq_ue_o deasserts
test_inject_ce:               inject_ce_i → next RD returns modified data + CE logged
test_inject_ue:               inject_ue_i → UE irq fires, UE count increments
test_err_log_fifo:            8 CE errors → log full; 9th overwrites oldest
test_err_count_saturate:      65536 CE events → count stays at 0xFFFF
```

---

## PHASE 9 — HBM4 PHY Stub (SerDes Model)
### Branch: feat/hbm4-ctrl-v0.2-phy (branch from P8)

**Goal:** Implement a behavioural (non-synthesisable) PHY model that
consumes DFI 5.0 signals and presents the HBM4 electrical interface.
This is a DV/FPV stub — not real SerDes — but it makes the system
simulatable end-to-end without a proprietary PHY.

### New files

```
hw/ip/hbm4_ctrl/rtl/
  hbm4_ctrl_phy_pkg.sv    — HBM4 PHY signal widths and timing params
hw/ip/hbm4_ctrl/dv/
  models/
    hbm4_phy_model.sv     — behavioural PHY (synthesis-off guard)
    hbm4_dram_model.sv    — simple DRAM array model (16 banks, 32KB each)
```

### hbm4_phy_model.sv spec

```systemverilog
// SYNTHESIS GUARD — this file is DV only
`ifndef SYNTHESIS
module hbm4_phy_model (
  input  logic dfi_clk_i,
  input  logic dfi_rst_ni,
  // All DFI 5.0 input signals from controller
  ...
  // HBM4 pseudo-channel output (drives hbm4_dram_model)
  output logic [9:0]   hbm_ca_o,   // command/address
  output logic         hbm_cke_o,
  output logic [127:0] hbm_dq_o,
  output logic [15:0]  hbm_dqs_o,
  input  logic [127:0] hbm_dq_i,
  input  logic [15:0]  hbm_dqs_i
);
  // Timing model: add configurable DFI latency parameters
  // tDFI_RDDATA_EN = 3 (cycles from rddata_en to data capture)
  // tDFI_WRDATA_EN = 1 (cycles from wrdata_en to data output)
  // Model write leveling: return strobe after WRLVL_DELAY cycles
endmodule
`endif
```

### hbm4_dram_model.sv spec

```systemverilog
`ifndef SYNTHESIS
module hbm4_dram_model #(
  parameter int BANKS      = 16,
  parameter int ROWS        = 32768,  // 2^15
  parameter int COLS        = 64,     // 2^6
  parameter int DATA_WIDTH  = 128
) (
  input  logic         hbm_cke_i,
  input  logic [9:0]   hbm_ca_i,
  input  logic [127:0] hbm_dq_i,
  output logic [127:0] hbm_dq_o,
  input  logic [15:0]  hbm_dqs_i
);
  // Internal memory array
  logic [DATA_WIDTH-1:0] mem [BANKS][ROWS][COLS];
  // Decode CA bus → command
  // Execute ACT/RD/WR/PRE/REF with simple timing checks
  // Flag protocol violations (RD to IDLE bank etc.)
endmodule
`endif
```

### Integration in DV testbench

```python
# cocotb: instantiate phy+dram model in Makefile via VERILOG_SOURCES
# Run end-to-end: AXI4 WR → ctrl → DFI → PHY → DRAM → readback via AXI4 RD
test_e2e_write_readback:    Write pattern via AXI4; read back via AXI4; data matches
test_e2e_burst_rw:          4-beat burst WR then RD same address; all bytes match
test_phy_rddata_latency:    Measure actual DFI read latency vs tDFI_RDDATA_EN
```

---

## PHASE 10 — Power Management Unit
### Branch: feat/hbm4-ctrl-v0.2-pmu (branch from P9)

**Goal:** Centralised PMU that monitors channel activity, drives power-down
decisions, manages clock gating, and exposes power telemetry via CSR.

### New file: hbm4_ctrl_pmu.sv

```
Module: hbm4_ctrl_pmu
Purpose: Channel-level power orchestration
Ports:
  clk_i, rst_ni
  chan_active_i [NUM_CHANNELS-1:0]    — any pending request on channel
  temp_range_i  [NUM_CHANNELS-1:0][1:0] — from trefi_ctrl per channel
  
  // Power-down control (feeds hbm4_ctrl_pwrdn per channel)
  pwrdn_req_o   [NUM_CHANNELS-1:0]
  sref_req_o    [NUM_CHANNELS-1:0]
  
  // Clock gating
  clk_en_o      [NUM_CHANNELS-1:0]    — channel clock enable
  
  // Telemetry CSRs
  active_cycles_o  [31:0]   — cycles with >=1 active channel
  idle_cycles_o    [31:0]   — cycles all channels idle
  pd_entry_count_o [15:0]   — power-down entry events
  energy_budget_i  [15:0]   — software-set cap (units: mW equiv tokens)
  throttle_o                 — assert to slow AXI4 acceptance if over budget

PMU policy (configurable via CSR):
  idle_threshold = N cycles all channels idle → assert pwrdn_req
  temp_hot       = if any channel temp_range==HOT → force sref after idle
  energy_cap     = if active_cycles > energy_budget → throttle AXI4
```

### Formal properties

```systemverilog
// P10.F1: clk_en_o only deasserts after pwrdn_ack from that channel
// P10.F2: throttle_o deasserts within 4 cycles of active_cycles dropping
// P10.F3: idle_cycles + active_cycles == total elapsed cycles (no leak)
// P10.F4: sref_req only when temp_range == HOT or sw CSR request
```

### DV tests

```python
test_pmu_pd_on_idle:          All channels idle N cycles → pwrdn_req asserts
test_pmu_clk_gate:            PD entered → clk_en deasserts; exit → reasserts
test_pmu_throttle:            energy_budget exceeded → throttle asserted, AXI stalls
test_pmu_telemetry:           Run 1000 cycles 50% active; check active/idle counters
test_pmu_hot_sref:            temp_range = HOT + idle → sref_req asserts
```

---

## FINAL INTEGRATION: hbm4_ctrl_v0.2 Top Level

After all 10 phases, hbm4_ctrl.sv instantiates:

```
hbm4_ctrl.sv (top)
├── hbm4_ctrl_axi4_slave.sv    × NUM_CHANNELS  [P1]
├── hbm4_ctrl_chan_top.sv      × NUM_CHANNELS  [P2]
│   ├── hbm4_ctrl_bank_fsm.sv × 16            [P4 extended]
│   └── hbm4_ctrl_dfi_bridge.sv               [P3]
├── hbm4_ctrl_scheduler.sv     (QoS DWRR)     [P7]
├── hbm4_ctrl_trefi_ctrl.sv    × NUM_CHANNELS  [P5]
├── hbm4_ctrl_training.sv                      [P6]
├── hbm4_ctrl_ras.sv                           [P8]
├── hbm4_ctrl_pwrdn.sv         × NUM_CHANNELS  [P4]
└── hbm4_ctrl_pmu.sv                           [P10]
```

DFI 5.0 interface exits the top and connects to:
```
(DV) → hbm4_phy_model.sv → hbm4_dram_model.sv   [P9]
(FPV)→ hbm4_ctrl_abs.sv (abstract PHY)
```

---

## EVAL TARGET PROJECTION (v0.2, --no-mutation)

| Stage    | v0.1 | v0.2 Target | Delta |
|----------|------|-------------|-------|
| lint     | 10   | 10          | =     |
| elab     | 10   | 10          | =     |
| sim_pass | 20   | 20          | =     |
| func_cov | 20   | 20          | =     |
| formal   | 25   | 25          | =     |
| **IP value** | prototype | licensable | +++ |

Score stays 100/100 — but the IP is now fundable-grade.

---

## SBY COMMANDS (per phase, always with timeout)

```bash
# Phase 3 DFI
timeout 150 sby -f hw/ip/hbm4_ctrl/fpv/hbm4_ctrl_dfi_liveness.sby 2>&1 | tail -20

# Phase 4 Power-down
timeout 150 sby -f hw/ip/hbm4_ctrl/fpv/hbm4_ctrl_pwrdn_liveness.sby 2>&1 | tail -20

# Phase 7 Scheduler
timeout 150 sby -f hw/ip/hbm4_ctrl/fpv/hbm4_ctrl_sched_liveness.sby 2>&1 | tail -20

# Full regression
timeout 150 sby -f hw/ip/hbm4_ctrl/fpv/hbm4_ctrl_liveness.sby 2>&1 | tail -20
```

## SIM COMMANDS

```bash
# Per-phase sim (activate venv + OSS-CAD first)
cd hw/ip/hbm4_ctrl/dv && make SIM=verilator 2>&1 | tail -30

# With multi-channel
cd hw/ip/hbm4_ctrl/dv && make SIM=verilator EXTRA_ARGS="-GNUM_CHANNELS=4" 2>&1 | tail -30
```

## NIEDA-EVAL COMMAND

```bash
python3 -m tools.agent_eval.harness.run --ip hbm4_ctrl --no-mutation
```

---

## CURSOR AGENT EXECUTION ORDER

Execute ONE phase at a time. After each phase:
1. Run lint → must be clean
2. Run elab → must be clean  
3. Run sim → all tests pass
4. Run formal → PASS
5. Run nieda-eval → score regression check
6. Git commit: feat/hbm4-ctrl-v0.2-phaseN
7. Only then proceed to next phase

DO NOT batch multiple phases. Each phase is its own commit.


