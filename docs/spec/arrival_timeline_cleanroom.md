# HBM4 arrival timeline (clean-room)

WARNING: This document is a **clean-room** timing narrative for the Netie Open HBM
controller. It names phases, relative order, and CSR placeholders only. Numeric
values required to be exact per JESD270-4A are marked `[SEE-SPEC]`; engineering
defaults from `docs/spec/hbm4_timing.adoc` are marked `[CSR-DEFAULT]`.

**Numeric values live only in** [`docs/spec/hbm4_timing.adoc`](hbm4_timing.adoc)
(the sole numeric timing source). This file must not grow timing tables.

**Legal:** The gitignored `JESD270-4A.pdf` was consulted for phase ordering only.
No JEDEC tables, diagrams, or proprietary numeric timing values are reproduced here.

**Compliance posture:** Per Cortex finding
[`2026-08-03_openhbm-jesd-falsegreen.md`](D:/Cortex/docs/subagents_findings/2026-08-03_openhbm-jesd-falsegreen.md),
OpenHBM is Phase-0/early Phase-1 scaffold — **not** a JESD270-4A-compliant 32x2 stack.
This doc guides controller bring-up; it is not a compliance certificate.

## Geometry (public, from `hbm4_timing.adoc`)

| Parameter | Value | Source |
|-----------|-------|--------|
| Channels | 32 | JEDEC press release Dec 2025 |
| Pseudo-channels / ch | 2 | JEDEC press release Dec 2025 |
| Data bus / ch | 64 bit DDR | JEDEC press release Dec 2025 |
| Burst length | 8 (BL=8) | HBM family convention; `[SEE-SPEC]` for HBM4 edge cases |
| Speed bins | 4.8 / 6.4 / 8.0 / 9.6 Gb/s | `[CSR-DEFAULT]` in `hbm4_timing.adoc` |

## Latency naming (spec vs RTL)

| Spec symbol | Mode-register field | Controller name | Unit |
|-------------|---------------------|-----------------|------|
| RL (read latency) | MR2 OP[7:0] | `CL` / `RL` CSR | nCK `[SEE-SPEC]` |
| WL (write latency) | MR1 OP[4:0] | `CWL` / `WL` CSR | nCK `[SEE-SPEC]` |
| tRCDRD | AC table | `tRCD_RD` CSR | ns `[SEE-SPEC]` |
| tRCDWR | AC table | `tRCD_WR` CSR | ns `[SEE-SPEC]` |

HBM4 uses **RL** and **WL** (not legacy DDR "CL/CWL" naming in the spec prose), but
the controller CSR block in `hbm4_timing.adoc` retains `CL` / `CWL` as aliases.

## Named arrival events

Events are listed in typical single-bank access order. "Depends on" gives the
**minimum** predecessor; "Units" is how production RTL should program the CSR.

### Host / AXI front-end

| Event | Depends on | Units | RTL today |
|-------|------------|-------|-----------|
| `AXI_AW_accept` | AW valid+ready, prior AW FIFO slot | cycles | `hbm4_ctrl_axi4_slave` depth-4 FIFO |
| `AXI_W_first_beat` | AW accepted; W valid+ready | cycles | W gated on AW queued |
| `AXI_AR_accept` | AR valid+ready | cycles | same FIFO |
| `CORE_REQ_issue` | AXI beat decoded to (bank, row, col, we) | cycles | issues to bank FSM when `req_ready` |

### Row / bank command path

| Event | Depends on | Units | RTL today |
|-------|------------|-------|-----------|
| `ACT_fire` | Bank idle or after `RP_done`; `tRC` satisfied; `tFAW`/`tRRD` windows clear | nCK after prior ACT `[SEE-SPEC]` | `hbm4_ctrl_bank_fsm` S_ACT -> DFI same cycle |
| `RCD_done` | `ACT_fire` + `tRCD` (RD uses `tRCDRD`, WR uses `tRCDWR`) | ns -> RU(nCK) `[SEE-SPEC]` | `P_T_RCD=4` cycle **stub** |
| `CAS_fire` | `RCD_done`; scheduler grant | nCK | RD/WR emitted in S_ACTIVE |
| `RAS_ok` | `ACT_fire` + `tRAS` | ns `[SEE-SPEC]` | `P_T_RAS=10` cycle **stub** |
| `PRE_fire` | `RAS_ok` (explicit PRE) or auto-precharge path | nCK | S_PRE after S_WAIT_RAS or row conflict |
| `RP_done` | `PRE_fire` + `tRP` | ns `[SEE-SPEC]` | `P_T_RP=4` cycle **stub** |
| `RC_ok` | `ACT_fire` + `tRC` (= `tRAS` + `tRP`) | ns `[SEE-SPEC]` | `P_T_RC=14` cycle **stub**; gates new ACT from S_IDLE |

### Column / burst spacing

| Event | Depends on | Units | RTL today |
|-------|------------|-------|-----------|
| `tCCD_gap` | prior CAS_fire to next CAS (same/diff BG) | `tCCD_S` `[CSR-DEFAULT]` 8 nCK; `tCCD_L` `[SEE-SPEC]` | **not implemented** |
| `tRRD_gap` | prior ACT to ACT (same/diff BG) | `tRRD_S` / `tRRD_L` `[SEE-SPEC]` | **not implemented** |
| `tFAW_window` | rolling ACT count limit | `tFAW` `[SEE-SPEC]` | **not implemented** |
| `tWTR_gap` | prior WR CAS to RD CAS (BG-dependent) | `tWTR_S` / `tWTR_L` `[SEE-SPEC]` | **not implemented** |
| `tRTW_gap` | prior RD data burst to WR data launch | ns (system turnaround) `[SEE-SPEC]` | **not implemented** |
| `WR_recovery_done` | WR burst end + `tWR` | ns `[SEE-SPEC]` | **not implemented** |
| `RTP_ok` | RD CAS to PRE (same bank) | `tRTP` nCK `[SEE-SPEC]` | **not implemented** |

### Data arrival (DRAM pads vs controller)

| Event | Depends on | Units | RTL today |
|-------|------------|-------|-----------|
| `WRDATA_launch` | `CAS_fire` (WR) + WL + `tDQSS` | nCK `[SEE-SPEC]` | DFI `dfi_wrdata_en` same cycle as WR cmd; **no WL pipeline** |
| `WRDATA_first_beat` | `WRDATA_launch` | nCK | `dfi_wrdata_o` tied zero; AXI W not forwarded |
| `RDDATA_first_beat` | `CAS_fire` (RD) + RL + strobe delays | nCK `[SEE-SPEC]` | AXI `rdata_o` fabricated on `CAS_fire` same cycle |
| `RDDATA_last_beat` | `RDDATA_first_beat` + BL-1 | nCK | no DRAM model hookup in channel datapath |
| `PRE_after_WR_ok` | WR burst end + WL + 2 + RU(`tWR`/tCK) | nCK `[SEE-SPEC]` | bank FSM uses `tRAS` only, not `tWR` |

Read return at DRAM pads (spec order, no numeric values):

1. `CAS_fire` (RD) on column command bus.
2. WDQS preamble (RL-2)*tCK region).
3. RDQS toggles (RL-1)*tCK region).
4. `RDDATA_first_beat` aligned to third RDQS rising edge.
5. Eight beats (BL=8), then bus Hi-Z unless another RD is pending.

Write launch at DRAM pads (spec order):

1. `CAS_fire` (WR) on column command bus.
2. WDQS preamble at (WL-1)*tCK + `tDQSS`.
3. `WRDATA_first_beat` at WL*tCK + `tDQSS`.
4. `WR_recovery_done` starts at burst end (WL + BL/4)*tCK); PRE must wait until `tWR` satisfied.

### Refresh / DRFM

| Event | Depends on | Units | RTL today |
|-------|------------|-------|-----------|
| `REF_window_open` | average interval `tREFI` `[SEE-SPEC]`; max postpone rules | ns | `trefi_cycles` from `hbm4_ctrl_trefi_ctrl` (ns@1GHz bound) |
| `REF_fire` | all banks precharged; `tRFC` elapsed since prior REF | ns `[SEE-SPEC]` | bank FSM REF cmd from `refresh_req_i` |
| `REF_done` | `REF_fire` + `tRFC_ab` / `tRFC_pb` `[SEE-SPEC]` | ns | no RFC counter |
| `DRFM_sample` | ACT with DRFM=1; bank opens + row captured | nCK | `refresh_mgr` exists; **not wired** to `hbm4_ctrl` |
| `DRFM_fire` | `DRFM_sample` + `tDRFM` `[SEE-SPEC]` | ns | 240-cycle timer stub in `hbm4_ctrl_chan_top` |
| `DRFM_ack` | scheduler accepts REF/RFMpb handshake | cycles | `drfm_ack_i` -> bank0 `refresh_req` only |

## End-to-end pipeline (AXI -> DRAM pads)

Present RTL is **command-path only**; datapath is stubbed per team briefing.

```
AXI slave                Bank FSM + scheduler          DFI bridge           phy_shim (missing)      DRAM stack
---------                --------------------          ----------           ----------------      ----------
AXI_AW/W beat ------> CORE_REQ_issue ----------> ACT_fire / CAS_fire --> dfi_*_n_o ----------> (not wired) --> pads
                       (addr decode)              (tRCD/tRAS/tRP            same-cycle           CL/CWL delay
                                                  cycle stubs)              cmd accept           WDQS/RDQS
                                                                                                 BL=8 serdes
AXI R channel  <------ rdata fabricated <------ (no read return path) <--- dfi_rddata_* unused
on CAS_fire            on CAS_fire
```

| Stage | What arrives | Present RTL |
|-------|--------------|-------------|
| 1 AXI beat | Address + data (W) or address (AR) | FIFO + decode in `hbm4_ctrl_axi4_slave` |
| 2 Core request | (bank, row, col, we) | Round-robin to per-bank FSM |
| 3 Bank command | ACT / RD / WR / PRE / REF enum | `hbm4_ctrl_bank_fsm` + `hbm4_ctrl_scheduler` |
| 4 DFI CA | Encoded RAS/CAS/WE/addr/bank | `hbm4_ctrl_dfi_bridge` (combinational) |
| 5 PHY shim | RL/WL-aligned data, training | **Missing** (`hbm4_phy_shim` not in tree) |
| 6 DRAM pads | DQ/RDQS/WDQS | VIP model exists under `hw/vip/dramsim4`; not integrated E2E |

**Target** (Phase-2 per `docs/agent-prompts/hbm4_phy_shim.md`):

- `WRDATA_launch` at DFI = `CAS_fire` + CWL CSR (minus PHY pipeline).
- `RDDATA_first_beat` at DFI = `CAS_fire` + CL CSR.
- Pad arrival adds PHY `tDQSS` / `tWDQS2DQ` margins `[SEE-SPEC]` (SI/PI out of scope).

## Relative order cheat-sheet (single open-page access)

Read (closed bank):

```
AXI_AR -> CORE_REQ -> ACT_fire -> [tRCD] -> RCD_done -> CAS_fire(RD)
  -> [RL] -> RDDATA_first_beat -> ... BL=8 ... -> [optional tRTP] -> PRE_fire -> [tRP] -> RP_done
```

Write (closed bank):

```
AXI_AW/W -> CORE_REQ -> ACT_fire -> [tRCDWR] -> RCD_done -> CAS_fire(WR)
  -> [WL] -> WRDATA_launch -> ... BL=8 ... -> [tWR] -> WR_recovery_done -> PRE_fire -> [tRP]
```

Back-to-back column (same bank, page hit):

```
CAS_fire -> [tCCD] -> CAS_fire -> ...
```

Row change (bank conflict):

```
... -> PRE_fire (needs RAS_ok) -> [tRP] -> RP_done -> ACT_fire (needs RC_ok, tRRD, tFAW) -> ...
```

Refresh interrupt:

```
REF_window_open -> (all banks idle/PRE) -> REF_fire -> [tRFC] -> REF_done -> resume traffic
```

DRFM overlay (when `refresh_mgr` integrated):

```
ACT_fire(DRFM=1) -> DRFM_sample -> traffic continues under tRAS/tRC rules
  -> DRFM_fire -> [tDRFM] -> DRFM_ack -> clear sample
```

## RTL parameter audit (cycle stub vs ns-derived)

| Parameter | Location | Value | Kind | Gap |
|-----------|----------|-------|------|-----|
| `T_RCD` | `hbm4_ctrl_pkg` | 4 | cycle stub | Should be CSR from `tRCDRD`/`tRCDWR` ns |
| `T_RAS` | `hbm4_ctrl_pkg` | 10 | cycle stub | Should track MR4 RAS / `tRAS` ns |
| `T_RP` | `hbm4_ctrl_pkg` | 4 | cycle stub | Should be CSR from `tRP` ns |
| `T_RC` | `hbm4_ctrl_pkg` | 14 | cycle stub | Should be `tRAS`+`tRP` converted |
| `T_CKE` / `T_CKESR` / `T_XSR` / `T_XPDLL` | `hbm4_ctrl_pkg` | 3/4/200/10 | cycle @1GHz guess | pwrdn FSM only |
| `TREFI_BASE/COLD/HOT` | `hbm4_ctrl_pkg` | 7800/15600/3900 | ns@1GHz bound | not wired to REF scheduler |
| `tCCD_S` | `hbm4_timing.adoc` only | 8 nCK | CSR-DEFAULT | **no RTL** |
| `CL` / `CWL` | `hbm4_timing.adoc`, dramsim4 ini | `[SEE-SPEC]` / bounds | CSR target | **no RTL** |
| DRFM period | `hbm4_ctrl_chan_top` | 240 cycles | hardcoded stub | replace with `refresh_mgr` + `tREFW` |
| `T_REFI_CYCLES` | `refresh_mgr/fpv` | 48 | abstract formal | not production timer |

## Diagram sources

Mermaid sequence skeletons for draw.io / Excalidraw redraw:

- `docs/spec/diagrams_src/single_read.mmd`
- `docs/spec/diagrams_src/single_write.mmd`
- `docs/spec/diagrams_src/awlen3_write_burst.mmd`
- `docs/spec/diagrams_src/bank_conflict_pre_act.mmd`
- `docs/spec/diagrams_src/refresh_interrupt.mmd`

## References

- `docs/spec/hbm4_timing.adoc` — public geometry + CSR placeholders
- `docs/rfcs/0002-refresh-policy.md` — DRFM / PRAC policy (no JEDEC numerics)
- `docs/subagents_findings/2026-08-04_team-briefing-modules-axi.md` — datapath stubbed
- Cortex: `D:/Cortex/docs/subagents_findings/2026-08-03_openhbm-jesd-falsegreen.md`
