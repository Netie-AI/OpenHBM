# PD signoff honesty

**Freeze banner (Wave 6 / EPIC-H11):** this is the buyer-facing PD honesty /
signoff contract surface. It depends on **EPIC-H08** (Phase-1 E2E + still-no-
false-compliance; Phase-1 DoD already COMPLETE). Visible outcome = open-PDK
**PPA reports** (and related `sc_summary` artefacts) -- **not** Phase-1 DoD,
**not** full JESD270-4A compliance, and **not** commercial shuttle tapeout.

Canonical export / iEDA posture (binding): [`docs/legal/export_control.md`](../legal/export_control.md).

## Vocabulary (frozen)

| Term | Meaning |
| ---- | ------- |
| OpenROAD primary | OpenROAD-driven `pd/sc_flows/` path is the primary PD signoff shadow |
| iEDA second-source | iEDA (Docker tool) is a second-source for development confidence only |
| Sole signoff | Forbidden for iEDA alone; every iEDA artefact needs an OpenROAD shadow before commercial-shuttle consideration |
| Open PDK | sky130 / ihp130 (IHP SG13G2) / asap7 / freepdk45 -- iEDA allowed |
| Commercial PDK | TSMC / Intel / GF NDA paths -- OpenROAD-only; no iEDA in the loop |

## OpenROAD primary; iEDA second-source only

1. **OpenROAD primary / shadow.** OpenROAD remains the primary open PD path.
   Every iEDA-produced artefact MUST have an OpenROAD-produced shadow before it
   touches any commercial-shuttle flow.
2. **iEDA is second-source only** -- not sole signoff. Cite
   [`docs/legal/export_control.md`](../legal/export_control.md) (OpenROAD shadow
   rule; tool-not-contributor-channel).
3. Reuse existing flows under `pd/sc_flows/` (sky130, ihp130, asap7, freepdk45,
   ieda_sky130, runner, cross_flow_delta, common). Do **not** invent a parallel
   flow tree for H11.

## Open PDK vs commercial PDK

- **Open PDKs only for iEDA:** SkyWater 130 (sky130), IHP SG13G2 (ihp130),
  ASAP7 (asap7), FreePDK45 (freepdk45). Unrestricted second-source use.
- **Commercial PDKs are OpenROAD-only:** GF 22FDX, TSMC N16 / N7 / N5, Intel 16
  -- iEDA is **not** in the loop until US export-controls counsel signs off
  (see export_control.md PDK table).

## OpenROAD shadow / cross-flow delta

Honesty surface for EPIC-H11 clause (3). Reuses
`pd/sc_flows/cross_flow_delta.py` -- do **not** invent a parallel delta
reporter.

| Knob | Value |
| ---- | ----- |
| Primary (OpenROAD shadow) | OpenROAD-driven open-PDK flow (e.g. `sky130` via `pd/sc_flows/sky130.py`) |
| Second-source | `ieda_sky130` (`pd/sc_flows/ieda_sky130.py`, Docker tool only) |
| Compare | `cross_flow_delta.py` walks `**/sc_summary.json` and emits markdown |

Command (CI / artefact tree):

```bash
python pd/sc_flows/cross_flow_delta.py \
  --artifacts <dir> \
  --output <md> \
  [--threshold-pct 10]
```

Example (matches `.github/workflows/asic.yml` `cross-flow-delta` job):

```bash
python pd/sc_flows/cross_flow_delta.py \
  --artifacts artifacts/ \
  --output build/cross_flow_delta.md \
  --threshold-pct 10
```

Rules:

1. **iEDA is never sole signoff.** OpenROAD open-PDK flow(s) remain the
   primary shadow; iEDA is second-source only (export_control.md).
2. **Commercial PDKs never use iEDA** -- OpenROAD-only until counsel
   signs off.
3. **Skip / absent iEDA demo scripts is an OK residual**, not a pass for
   sole-iEDA signoff. Bare Windows must not require live iEDA Docker
   green for this honesty lint.
4. Soft warn / hard fail thresholds live in `cross_flow_delta.py`
   (`--threshold-pct` soft; >200% hard). Empty artefact trees yield an
   empty delta table -- not a tapeout claim.

## Hard ban: no tapeout / shuttle claim from open-PDK PPA alone

Do **not** claim any of the following from open-PDK PPA / `sc_summary` green
alone:

- "tapeout ready"
- Europractice / ChipFoundry / commercial shuttle ready
- sole-iEDA signoff for a commercial shuttle
- not full JESD270-4A compliance (never claim it from open-PDK PPA)
- Cadence / Synopsys / commercial UVM MCP readiness (that is **H12**, PARKED)

Open-PDK PPA reports are honesty artefacts for Wave-6 visibility. They are
**not** a tapeout bar and **not** a Phase-1 DoD item.

## Published open-PDK SC path (one leaf)

Stranger-runnable path for EPIC-H11 clause (2). Reuses existing
`pd/sc_flows/` only -- no parallel flow tree, no commercial EDA, no new
PDK module.

| Knob | Value |
| ---- | ----- |
| Leaf IP | `addr_map` (`hw/ip/addr_map/`) |
| Open PDK flow | `sky130` (`pd/sc_flows/sky130.py`) |
| Artefact | `build/addr_map/sky130/job0/sc_summary.json` |

Commands (either):

```bash
python -m pd.sc_flows.runner --flow sky130 --top addr_map
```

```bash
make pd FLOW=sky130 TOP=addr_map
```

(Equivalent: `python pd/sc_flows/runner.py --flow sky130 --top addr_map`.)

Behaviour:

1. Runner dispatches to `pd/sc_flows/sky130.py` via `pd/sc_flows/runner.py`.
2. On success (or honest skip when SiliconCompiler is absent), writes
   `build/addr_map/sky130/job0/sc_summary.json` via `write_summary_stub`
   (`status=ok` or `status=skipped: ...`).
3. A green / present `sc_summary` is a **PPA honesty artefact only** -- not
   tapeout, not commercial shuttle signoff, not sole-iEDA signoff, not
   Phase-1 DoD.

Host residual: bare Windows may lack SiliconCompiler / OpenROAD. Docs and
`util/lint/check_pd_open_pdk_path.py` stay green without a live SC run;
heavy PD belongs in Docker / CI (`.github/workflows/asic.yml`). Missing
`sc_summary.json` on a bare host is an OK residual, not a tapeout claim.

## What this surface is / is not

| Is | Is not |
| -- | ------ |
| Wave-6 PD signoff honesty freeze | Phase-1 Definition of Done |
| Pointer + rules for OpenROAD primary + iEDA second-source | Full-chip / base-die tapeout gate |
| Documented `addr_map` + `sky130` SC path + `sc_summary` | Tapeout / commercial shuttle from PPA alone |
| OpenROAD vs iEDA shadow via `cross_flow_delta` | Sole-iEDA signoff or commercial PDK + iEDA |
| Cite of export_control.md | License to vendor iEDA/OSCC source into `hw/vendor/` without legal review |
| Prerequisite narrative for H11-02..04 | H12 commercial EDA |

## Deferred / out of scope here

- **H12** Cadence / Synopsys / UVM MCP -- PARKED; do not start from this doc
- Full-chip base-die tapeout PPA as an H11 gate
- Vendoring iEDA / OSCC source without legal review
- Weakening `util/lint/check_compliance_claims.py`
- Inventing new SC flow modules (H11-02 reuses `pd/sc_flows/`)
- Inventing a parallel delta tool (H11-03 reuses `cross_flow_delta.py`)
- Mode B ready.py (H11-04)

## Lint

```bash
python util/lint/check_pd_signoff_contract.py
python util/lint/check_pd_open_pdk_path.py
python util/lint/check_pd_cross_flow_honesty.py
```

Wired into `make lint-docs` after H10 mesh ready checks, in order:
contract (H11-01), open-pdk path (H11-02), cross-flow honesty (H11-03).
Mode B ready wiring is H11-04.
