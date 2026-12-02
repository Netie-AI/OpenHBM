---
keywords: [jesd270-4a, hbm4, clean-room, arrival-timeline, tRCD, CL, CWL, DRFM, dfi, phy_shim, cycle-stub, false-green]
main_idea: "Named HBM4 arrival events and AXI->DFI->pad pipeline documented clean-room; RTL row timers are tiny cycle stubs with no CL/CWL datapath or column/refresh timing."
models: [composer]
workflow: pdf-read-then-rtl-audit
reuse: golden_rule
status: verified
cite: D:/Cortex/docs/subagents_findings/2026-08-03_openhbm-jesd-falsegreen.md
repo: OpenHBM
date: 2026-08-04
---

# JESD arrival timeline (clean-room)

## Main idea

- Consulted gitignored `JESD270-4A.pdf` for **phase order only** (ACT->RCD->CAS->data, refresh/DRFM overlays, BL=8, RL/WL via MR2/MR1).
- Produced `docs/spec/arrival_timeline_cleanroom.md` + five `.mmd` diagram skeletons under `docs/spec/diagrams_src/`.
- No JEDEC tables or proprietary numerics committed; all exact values left `[SEE-SPEC]` per `hbm4_timing.adoc`.
- Present RTL: bank FSM enforces `T_RCD/RAS/RP/RC` as 4/10/4/14 **cycle stubs**; DFI bridge is combinational; AXI R/W datapath stubbed (R on CAS_fire, W not forwarded).
- **Not JESD-compliant** — cite Cortex false-green finding before any compliance claim.

## Keywords (search)

`jesd270-4a`, `hbm4`, `clean-room`, `arrival-timeline`, `ACT_fire`, `RCD_done`, `CAS_fire`, `RDDATA_first_beat`, `WRDATA_launch`, `REF_window`, `DRFM`, `tCCD`, `tFAW`, `CL`, `CWL`, `phy_shim`, `cycle-stub`

## Named arrival events (summary)

1. `AXI_AW_accept` / `AXI_AR_accept` — host handshake
2. `CORE_REQ_issue` — decoded (bank,row,col,we) to FSM
3. `ACT_fire` — row open at DFI
4. `RCD_done` — after `tRCDRD`/`tRCDWR` `[SEE-SPEC]`
5. `CAS_fire` — RD/WR column command
6. `RDDATA_first_beat` — RL nCK after CAS at pads `[SEE-SPEC]`
7. `WRDATA_launch` — WL nCK after CAS at pads `[SEE-SPEC]`
8. `WR_recovery_done` — after `tWR` `[SEE-SPEC]`
9. `PRE_fire` / `RP_done` — close row (`tRTP`/`tWR` gates PRE)
10. `REF_window_open` / `REF_fire` / `REF_done` — refresh path
11. `DRFM_sample` / `DRFM_fire` / `DRFM_ack` — rowhammer mitigation overlay

## Top 5 RTL gaps

1. **No CL/CWL datapath** — `dfi_wrdata_o` zeroed; `rdata_o` fabricated on `CAS_fire`; `hbm4_phy_shim` missing.
2. **Column spacing absent** — no `tCCD_S/L`, `tWTR_S/L`, `tRRD_S/L`, `tFAW` enforcement in scheduler/FSM.
3. **Row timers are DV stubs** — `T_RCD=4` etc. not CSR/ns-converted from `hbm4_timing.adoc`.
4. **`refresh_mgr` not integrated** — 240-cycle DRFM timer stub; `trefi_cycles` unused for REF scheduling.
5. **DFI bridge same-cycle accept** — no `tWR`, `tRTP`, PHY backpressure, or `tRFC` after REF.

## Artifacts

| Path | Purpose |
|------|---------|
| `docs/spec/arrival_timeline_cleanroom.md` | Master arrival-event + pipeline doc |
| `docs/spec/diagrams_src/single_read.mmd` | Read sequence skeleton |
| `docs/spec/diagrams_src/single_write.mmd` | Write sequence skeleton |
| `docs/spec/diagrams_src/awlen3_write_burst.mmd` | Multi-beat AXI write |
| `docs/spec/diagrams_src/bank_conflict_pre_act.mmd` | PRE+ACT row change |
| `docs/spec/diagrams_src/refresh_interrupt.mmd` | REF/DRFM defer |

## Verify

```bash
# No numerics from PDF in repo — grep guard
rg -i "tRCD.*=.*14|240.*ns|Table 108" docs/spec/arrival_timeline_cleanroom.md docs/spec/diagrams_src/
# Should return empty or only [SEE-SPEC] references
```

## Promote?

Yes — link `arrival_timeline_cleanroom.md` from `docs/agent-prompts/hbm4_phy_shim.md` and next `hbm4_ctrl` integration ticket.
