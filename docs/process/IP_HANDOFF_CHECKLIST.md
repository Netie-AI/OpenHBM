# IP handoff checklist — G0 through G9

Every leaf IP and every integration milestone passes explicit gates before it
is "handed off" to the next epic or parent block. Gates are cumulative: a
higher gate assumes all lower gates still pass.

Enforcement today: `Makefile`, `.github/workflows/*`, `tools/agent_eval/`.
See [`TOOL_PLUGINS.md`](TOOL_PLUGINS.md) for commercial plug points.

---

## Gate summary

| Gate | Name | Question answered | Enforced by | Phase-1 default |
|------|------|-------------------|-------------|-----------------|
| **G0** | Spec | Do we know what we're building? | Human review + RFC | **Required** |
| **G1** | Lint | Is RTL style-safe? | `make lint` | **Required** |
| **G2** | Sim | Does directed behaviour match golden ref? | `make sim TOP=<ip>` | **Required** |
| **G3** | Func cov | Are protocol crosses exercised? | cocotb-coverage / coverplan | **Required** |
| **G4** | Formal | Do SVA properties hold? | `make formal TOP=<ip>` | **Required** (if ≤10k gates) |
| **G5** | Agent-eval | Does the IP score ≥80 with mutation? | `make agent-eval PROMPT=…` | **Required** for agent-authored RTL |
| **G6** | Interface freeze | Are ports/parameters stable? | RFC + `info.yaml` + reggen lock | Before cross-IP wiring |
| **G7** | Integrate | Does it work in subsystem context? | E2E cocotb / top sim | Integration epics |
| **G8** | Protocol timing | JEDEC/HBM4 windows respected? | `docs/spec/hbm4_timing.adoc` + VIP | Controller/PHY epics |
| **G9** | STA / PD | Silicon PPA acceptable? | `make pd FLOW=<pdk> TOP=<ip>` | Phase-2+ only |

---

## G0 — Spec

**Pass when:**

- [ ] `docs/agent-prompts/<ip>.md` or IP `doc/<ip>.md` exists with port table, parameters, timing narrative
- [ ] SVA invariants listed before RTL (assertion-first per `CLAUDE.md`)
- [ ] CSR blocks use `data/*.hjson` + reggen — never hand-written CSRs
- [ ] JEDEC-derived numbers cite `docs/spec/` — no PDF in repo

**Evidence:** link to RFC if policy-level (e.g. `docs/rfcs/0001-addr-map-policy.md`).

---

## G1 — Lint

**Pass when:**

```bash
make lint
```

- [ ] Zero verible violations (`.rules.verible_lint`)
- [ ] `util/lint/cdc_check.py` clean for multi-clock IPs

---

## G2 — Sim

**Pass when:**

```bash
make sim TOP=<ip>
```

- [ ] All cocotb tests pass (Verilator backend)
- [ ] `dv/env/<ip>_ref.py` golden reference exists
- [ ] No `$random` / behavioural delays in RTL

---

## G3 — Functional coverage

**Pass when:**

- [ ] `hw/ip/<ip>/dv/coverplan.txt` defines crosses
- [ ] ≥95% on declared protocol coverage points (agent-eval weight: 20)
- [ ] Coverage regression not dropped vs parent commit

---

## G4 — Formal

**Pass when:**

```bash
make formal TOP=<ip>
```

- [ ] At least one `fpv/*.sby` per leaf IP ≤10k gates (`CLAUDE.md` §9)
- [ ] sv2v-flat policy per [`docs/formal/SCHEME.md`](../formal/SCHEME.md)
- [ ] Merge-blocking tasks use `hard_fail` keywords in filename where appropriate
- [ ] CI `formal.yml` matrix includes the IP

---

## G5 — Agent-eval

**Pass when:**

```bash
make agent-eval PROMPT=docs/agent-prompts/<ip>.md
```

- [ ] Score ≥ 80/100 (`tools/agent_eval/harness/scoring.py`)
- [ ] Mutation coverage ≥80% killed (mcy stage)
- [ ] No hard_fail formal task failing (`bijection`, `liveness`, `no_aliasing`, `no_overlap`)

Structured feedback on failure: `tools/agent_eval/harness/feedback.py`.

---

## G6 — Interface freeze

**Pass when:**

- [ ] Port list and packed structs match `hw/ip/<ip>/info.yaml` (or top-level integration doc)
- [ ] Parameter defaults documented; breaking changes require RFC
- [ ] Generated CSR headers (`build/reggen/`) committed or CI-regenerated
- [ ] Epic records `Contract impact: none | additive | breaking`

**Freeze event:** epic-agent reports `COMPLETE` on a boundary epic; downstream integration epics may start.

---

## G7 — Integrate

**Pass when:**

- [ ] Leaf IP wired in parent (`hw/subsystems/`, `hw/top/`) per integration epic
- [ ] Directed E2E test passes (may be `hw/top/<top>/dv/` when present)
- [ ] No silent tie-offs; explicit stubs documented in RFC or epic

**H07 owns the wire for `hbm4_ctrl_path`:** Mode B surface is
`python util/lint/check_leaf_wire_ready.py` (also under `make lint-docs`).
That gate proves subsystem top + `addr_map` / `ecc` / `refresh_mgr`
instances + cross-IP anti-stub + coverplan. Do **not** claim SoC-wide G7
beyond this ctrl_path — diagrams that draw a full SoC remain aspirational
until a later top epic.

**H08 owns Phase-1 E2E ready** (not LPU / H09): Mode B COMPLETE
2026-08-05 — surface is `python util/lint/check_e2e_phase1_ready.py`
(also under `make lint-docs` after H07). That gate re-derives named E2E
coverplan + `_scNN_` surface + traceback + `check_compliance_claims.py`
still green. Phase-1 DoD (PRD s4 / item 8) met with OK residuals
(DPI / make host-blocked / ctrl 48/50). Do **not** claim H09 LPU from
this gate.

**H09 owns dual-AXI / LPU Port-1 + QoS ready** (not mesh / H10): Mode B
surface is `python util/lint/check_lpu_axi_qos_ready.py` (also under
`make lint-docs` after H08). That gate re-derives dual-AXI/F8 contract +
dual `hbm4_ctrl_axi4_slave` + anti-overwrite evidence + named
`coverplan_qos.txt` / `_scNN_` + `check_compliance_claims.py` still
green. Honest residuals (DPI / make host-blocked / ctrl 48/50) print OK.
Do **not** claim LPU mesh (H10), PD (H11), commercial EDA (H12), or full
JESD270-4A compliance from this gate.

**H10 owns LPU mesh MVP ready** (not RedMulE / 16-tile / H11 PD): Mode B
surface is `python util/lint/check_lpu_mesh_mvp_ready.py` (also under
`make lint-docs` after H09). That gate re-derives mesh MVP contract +
stub LPU master + N>=2 mesh top generate + named `coverplan.txt` /
`_scNN_` + `check_compliance_claims.py` still green. Honest residuals
(DPI / make host-blocked / ctrl 48/50) print OK. Do **not** claim
production RedMulE fabric, PD (H11), commercial EDA (H12), or full
JESD270-4A compliance from this gate.

**H11 owns PD signoff honesty / open-PDK PPA reports** (not tapeout /
H12): Mode B surface is `python util/lint/check_pd_signoff_ready.py`
(also under `make lint-docs` after H10). That gate re-derives PD
signoff contract + open-PDK SC path + OpenROAD-vs-iEDA cross-flow
honesty + `check_compliance_claims.py` still green. Honest residuals
(Docker/SC/iEDA demo skip / DPI / make host-blocked / ctrl 48/50)
print OK. Do **not** claim tapeout ready, commercial shuttle signed
off from sky130 alone, commercial EDA (H12), or full JESD270-4A
compliance from this gate.

---

## G8 — Protocol timing

**Pass when:**

- [ ] DRAMsim4/VIP or cycle-accurate BFM used for controller paths
- [ ] Timing parameters trace to `docs/spec/hbm4_timing.adoc`
- [ ] Refresh/activate/precharge windows checked in sim or formal assumptions

Blocked on clean-room timing completion and DRAMsim4 DPI maturity.

---

## G9 — STA / PD

**Pass when:**

```bash
make pd FLOW=<sky130|ihp130|asap7|…> TOP=<ip>
```

- [ ] Synthesis/elaboration clean via `make synth-check` (minimum bar)
- [ ] SiliconCompiler flow completes for declared PDK
- [ ] Timing/power signoff per Phase-2 plan — commercial STA via plug-in when licensed
- [ ] H11 Mode B honesty surface green:
  `python util/lint/check_pd_signoff_ready.py` (open-PDK PPA reports /
  OpenROAD + iEDA second-source honesty — **not** tapeout ready)

Not required for Phase-1 leaf IP merge. Live SC/iEDA may residual-skip
on bare Windows; prefer Docker / CI `asic.yml`.

---

## Handoff packet (what epic-agent attaches to `COMPLETE`)

```markdown
## Handoff — <ip>
| Gate | Command | Result |
|------|---------|--------|
| G0 | spec review | linked |
| G1 | make lint | pass |
| G2 | make sim TOP=<ip> | pass |
| G3 | coverplan | >=95% |
| G4 | make formal TOP=<ip> | pass (list .sby) |
| G5 | make agent-eval … | score NN |
| G6-G9 | n/a or … | … |
```

---

## Epic type → required gates

| Epic type | Gates |
|-----------|-------|
| Leaf IP (new module) | G0–G5 |
| Leaf IP hardening | G1–G5 (G0 if spec changed) |
| Cross-IP integration | G6–G7 (+ G1–G2 on top) |
| Controller / PHY timing | G0–G5 + G8 |
| Tapeout / shuttle | G0–G9 |
