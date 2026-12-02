# AXI4 front-end contract -- `hbm4_ctrl`

**Freeze:** this file is the published AXI4 front-end wire for Phase-1.
Changing widths or the reduced-full subset is a contract bump (separate RFC).

Canonical RTL: `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_axi4_slave.sv`.
Widths: `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_pkg.sv`. Enums: `hbm4_ctrl_axi4_pkg.sv`.

## Parameters

| Name | Value | Source | Notes |
|------|-------|--------|-------|
| `AXI_ID_W` | 4 | `hbm4_ctrl_pkg` | Module param `P_AXI_ID_W` |
| `AXI_ADDR_W` | 32 | `hbm4_ctrl_pkg` | Module param `P_AXI_ADDR_W` |
| `AXI_DATA_W` | 64 | `hbm4_ctrl_pkg` | Module param `P_AXI_DATA_W` |
| `P_FIFO_D` | 4 | module default | AW and AR FIFO depth |
| Clock | `clk_i` | module port | Single domain |
| Reset | `rst_ni` | module port | Async assert, sync deassert |

## Port table (AXI channels)

All ports below are on `clk_i` / `rst_ni`. Widths use the parameters above.
Only signals present on `hbm4_ctrl_axi4_slave` are listed -- no unused AMBA
sidebands (`*lock`, `*cache`, `*prot`, `*region`, `*user`, etc.).

### Write address (AW)

| Port | Dir | Width |
|------|-----|-------|
| `awid_i` | in | `AXI_ID_W` |
| `awaddr_i` | in | `AXI_ADDR_W` |
| `awlen_i` | in | 8 |
| `awsize_i` | in | 3 |
| `awburst_i` | in | 2 |
| `awqos_i` | in | 4 |
| `awvalid_i` | in | 1 |
| `awready_o` | out | 1 |

### Write data (W)

| Port | Dir | Width |
|------|-----|-------|
| `wdata_i` | in | `AXI_DATA_W` |
| `wstrb_i` | in | `AXI_DATA_W/8` |
| `wlast_i` | in | 1 |
| `wvalid_i` | in | 1 |
| `wready_o` | out | 1 |

### Write response (B)

| Port | Dir | Width |
|------|-----|-------|
| `bid_o` | out | `AXI_ID_W` |
| `bresp_o` | out | 2 |
| `bvalid_o` | out | 1 |
| `bready_i` | in | 1 |

### Read address (AR)

| Port | Dir | Width |
|------|-----|-------|
| `arid_i` | in | `AXI_ID_W` |
| `araddr_i` | in | `AXI_ADDR_W` |
| `arlen_i` | in | 8 |
| `arsize_i` | in | 3 |
| `arburst_i` | in | 2 |
| `arqos_i` | in | 4 |
| `arvalid_i` | in | 1 |
| `arready_o` | out | 1 |

### Read data (R)

| Port | Dir | Width |
|------|-----|-------|
| `rid_o` | out | `AXI_ID_W` |
| `rdata_o` | out | `AXI_DATA_W` |
| `rresp_o` | out | 2 |
| `rlast_o` | out | 1 |
| `rvalid_o` | out | 1 |
| `rready_i` | in | 1 |

## Reduced-full subset

This is **not** full AXI4 and **not** AXI4-Lite. Phase-1 implements a
reduced-full subset:

| Rule | Behaviour |
|------|-----------|
| Burst | `INCR` (`BURST_INCR`) supported |
| Illegal burst | `WRAP` / `FIXED` marked illegal at AW/AR push; response is `DECERR` on B (after W last) or R |
| AW FIFO | depth 4 (`P_FIFO_D`) |
| AR FIFO | depth 4 (`P_FIFO_D`) |
| W handshake | `wready_o` requires AW FIFO non-empty (see RTL header) |
| QoS | `awqos_i[3:2]` / `arqos_i[3:2]` stored and driven to `qos_class_o` |

Response / burst enums: `hbm4_ctrl_axi4_pkg` (`RESP_*`, `BURST_*`).

Stub W/R datapath honesty (wdata not forwarded; fabricated `rdata_o`):
[RFC 0003](../../../../docs/rfcs/0003-axi-dfi-stub-datapath.md).

## Dual-AXI / Port 1 (LPU) -- Wave-5 additive freeze

**Freeze banner:** this section is the published dual-AXI / second-port
contract for Wave 5 (PRD-001 / F8, EPIC-H09). It is **additive** to the
Phase-1 Port-0 front-end above. Changing second-port wire names, widths,
or the reduced-full subset is a **contract bump** separate from any LPU
consumer / mesh (EPIC-H10). Port-1 RTL surface shipped in H09-02
(`u_axi_host` + `u_axi_lpu`); multi-port anti-stomp arb landed in H09-03
(`u_port_arb` / `hbm4_ctrl_port_arb`). Does **not** claim an LPU mesh.
LPU mesh MVP (Wave 5 / H10): see
[`lpu_mesh.md`](../../lpu_mesh/doc/lpu_mesh.md).

### Port naming (RTL surface -- H09-02)

| Port | Role | RTL instance | Top / chan_top wire prefix |
|------|------|--------------|----------------------------|
| Port 0 | Host-facing AXI slave | `u_axi_host` (`hbm4_ctrl_axi4_slave`) | Unprefixed (`awid_i`, `araddr_i`, ...) |
| Port 1 | LPU-facing AXI slave | `u_axi_lpu` (`hbm4_ctrl_axi4_slave`) | `lpu_` (`lpu_awid_i`, `lpu_araddr_i`, ...) |

**Contract bump (H09-02):** Port-1 wires land as `lpu_*` on
`hbm4_ctrl_chan_top` and per-channel arrays on `hbm4_ctrl`. Port-0 names
unchanged (Phase-1 freeze). Both ports adopt the same reduced-full subset
and width parameters from `hbm4_ctrl_pkg` / H02:

| Rule | Behaviour (Port 0 and Port 1) |
|------|-------------------------------|
| Burst | `INCR` supported |
| Illegal burst | `WRAP` / `FIXED` -> `DECERR` |
| AW / AR FIFO | depth 4 (`P_FIFO_D`) |
| Widths | `AXI_ID_W` / `AXI_ADDR_W` / `AXI_DATA_W` from `hbm4_ctrl_pkg` |

**Multi-port QoS admission (H09-03):** `hbm4_ctrl_chan_top` admits both
slaves' `core_req_*` through `hbm4_ctrl_port_arb` (`u_port_arb`). Host vs
LPU contend by `qos_class_e` priority (P0..P3) with same-class DWRR using
`QosW0`..`QosW3`. Exactly one winner per cycle into the bank path; the
loser is backpressured (`core_req_ready` low). After an admit handshake,
both ports stay locked until the matching RD/WR `sched_cmd` for that beat
-- never silent overwrite of an accepted in-flight command/beat (founder
F8). Cmd-fire completion is gated to the sticky granted port. Do not treat
dual-port green as LPU mesh (H10). H09-04 coverplan:
`hw/ip/hbm4_ctrl/dv/coverplan_qos.txt` + `dv/README.md`.

### QoS classes (priority / bandwidth) -- F8

Both ports carry AXI QoS sidebands mapped to scheduler classes:

- `awqos_i[3:2]` / `arqos_i[3:2]` -> `qos_class_o` -> `qos_class_e`
  (`QOS_P0`..`QOS_P3` in `hbm4_ctrl_pkg`: priority / bandwidth weights via
  DWRR; see scheduler + `hbm4_ctrl_port_arb`).
- Real QoS means class-aware scheduling and backpressure / queuing.

**Overwrite-queue ban (founder F8):** silent overwrite-queues that drop or
stomp in-flight beats are **never** allowed as a QoS mechanism. Agents
must **reject** any design that claims "QoS" by overwriting outstanding
AW/AR/W/R traffic. Backpressure (`*ready` low) or finite FIFOs that stall
are in scope; silent drop/stomp is out of scope. Directed proof:
`dv/tests/test_qos_anti_overwrite.py` (`test_sc41_*`).

### Stub W/R honesty on both ports

RFC 0003 stub W/R datapath honesty still applies to **both** Port 0 and
Port 1 until a later datapath bump: write data is not forwarded to DFI;
read data remains fabricated. Dual-port attach does not unlock
memory-accurate AXI R/W.
