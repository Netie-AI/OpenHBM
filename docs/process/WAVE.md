# Wave 6 — PD signoff path (H11 CLOSED)

PRD: PRD-001 (`D:\Netie\Software Blueprint\OpenHBM\PRD-001-openhbm-controller-lpu.md`)
Started: 2026-08-04 (Wave 1); Waves 1-4 COMPLETE 2026-08-05;
**PRD-001 Phase-1 DoD COMPLETE** (H01-H08 closed).
**Wave 5 COMPLETE 2026-08-05:** EPIC-H09 (dual-AXI + F8 QoS) +
EPIC-H10 (mesh MVP N_TILE=2; not RedMulE) Mode B COMPLETE.
**Wave 6 COMPLETE 2026-08-05:** EPIC-H11 PD honesty / open-PDK PPA
surface (OpenROAD primary + iEDA second-source) Mode B COMPLETE.
Not Phase-1 DoD. Visible = PPA reports. Do **not** cut H12 tickets
(PARKED). Do **not** claim tapeout / commercial shuttle from open-PDK
PPA alone.
Epics closed through: **EPIC-H11**
**In flight:** none (Wave 6 H11 closed)
**Next:** EPIC-H12 remains **PARKED** — do **not** Mode A / cut tickets
unless founder unparks. Escalate to PRD Agent for Wave exit / next.
Human-inspectable: `docs/epics/EPIC-H11.md` Mode B COMPLETE;
EPIC-H01..H11 closed.

| Epic | Status | Hard verify | Notes |
|------|--------|-------------|-------|
| EPIC-H01 | **closed** (Mode B COMPLETE 2026-08-04) | G0, G8 + claim/timing/stub lint | Tickets H01-01..H01-04 closed |
| EPIC-H02 | **closed** (Mode B COMPLETE 2026-08-05) | G0 + contract freeze lint | H02-01..03 closed; H02-04 verify residual — do **not** reopen |
| EPIC-H03 | **closed** (Mode B COMPLETE 2026-08-05) | G0, G5 | H03-01..04 closed; EARS verified |
| EPIC-H04 | **closed** (Mode B COMPLETE 2026-08-05) | G0 (doc-check lint) | H04-01..04 closed |
| EPIC-H05 | **closed** (Mode B COMPLETE 2026-08-05) | G0, G8 (vendor + DPI smoke) | H05-01..03,05 closed; H05-04 verify residual OK |
| EPIC-H06 | **closed** (Mode B COMPLETE 2026-08-05) | G0, G2, G5, G8 | H06-01..03,05 closed; H06-04 verify residual OK |
| EPIC-H07 | **closed** (Mode B COMPLETE 2026-08-05) | G0, G2, G5, G7 | H07-01..05 closed; ctrl_path + anti-stub + ready |
| EPIC-H08 | **closed** (Mode B COMPLETE 2026-08-05) | G0, G5, G7, G8 | H08-01..05 closed; Phase-1 DoD |
| EPIC-H09 | **closed** (Mode B COMPLETE 2026-08-05) | G0, G2, G5, G7, G8 | H09-01..05 closed; dual-AXI F8 + ready |
| EPIC-H10 | **closed** (Mode B COMPLETE 2026-08-05) | G0, G2, G5, G7, G8 | H10-01..05 closed; mesh MVP ready; not RedMulE |
| EPIC-H11 | **closed** (Mode B COMPLETE 2026-08-05) | G0, G8, G9 | H11-01..04 closed; PD honesty / PPA; not tapeout |
| EPIC-H12 | **PARKED** | — | Cadence/Synopsys/UVM MCP — do **not** cut tickets |

## WIP rule

No epic in flight (H11 Mode B COMPLETE). EPIC-H12 stays **PARKED**.
Do **not** start H12 Mode A. Do **not** invent overwrite-queues (F8 /
H09 binding). Do **not** claim tapeout / shuttle / full JESD from
open-PDK PPA. Prefer Docker / CI `asic.yml` for heavy PD;
python-invokable checks OK on bare Windows. Reuse `pd/sc_flows/` (no
parallel flow tree). OK residuals (do not invent fix tickets):
Docker/SC/iEDA demo skip; H05-04/H06-04 DPI lib; make/Verilator
host-blocked; ctrl leaf-sim 48/50. Do **not** weaken
`check_compliance_claims.py`.

## Commands

```bash
python scripts/delivery_loop/status.py
# Wave 4 surface (still green): python util/lint/check_e2e_phase1_ready.py
# Wave 5 H09 surface (CLOSED): python util/lint/check_lpu_axi_qos_ready.py
# Wave 5 H10 surface (CLOSED): python util/lint/check_lpu_mesh_mvp_ready.py
# Wave 6 H11 surface (CLOSED): python util/lint/check_pd_signoff_ready.py
# H12 PARKED — no Mode B surface; do not cut tickets
```
