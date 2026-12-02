# Spec start-here (under 10 minutes)

OpenHBM is a **simulation-first HBM4 controller scaffold**. Read these three
in order:

1. **Numeric timing source:** [`hbm4_timing.adoc`](hbm4_timing.adoc) --
   clean-room / `[SEE-SPEC]` / CSR placeholders only. Do not invent JEDEC
   numbers; do not treat burned RTL constants as parametric truth.
2. **Phase order (no timing tables):** [`arrival_timeline_cleanroom.md`](arrival_timeline_cleanroom.md) --
   named arrival events and bring-up order for the controller.
3. **Honesty pair (H08):** Phase-1 **E2E simulation path proven** (named
   [`coverplan_e2e.txt`](../../hw/subsystems/hbm4_ctrl_path/dv/coverplan_e2e.txt),
   directed sc20..sc23, recipe `make e2e-phase1`; prefer Docker
   `openhbm-sim:local` -- DPI may residual-skip on bare Windows). Full
   JESD270-4A compliance is still **not** claimed; still **not**
   JEDEC-certified. Policy and false-green history:
   [`../prd/PRD-001.md`](../prd/PRD-001.md) (EPIC-H01) and Cortex finding
   `docs/subagents_findings/2026-08-03_openhbm-jesd-falsegreen.md`.
   Repo CI: `python util/lint/check_compliance_claims.py` (do not weaken).

Repo README Status links here. Parent epic: [`../epics/EPIC-H01.md`](../epics/EPIC-H01.md).
