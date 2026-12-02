# Tool plugins — OSS path + commercial PARK points

OpenHBM verification and PD flows use a **plugin map**: OSS tools run today;
commercial EDA tools attach via feature flags and MCP hosts without blocking
the open-source path.

**Law:** `make lint`, `make sim`, `make formal`, and `make agent-eval` MUST
remain runnable on OSS CAD Suite + repo venv alone.

---

## 1. Plugin map (today)

| Stage | Gate | OSS (default) | Command / path | CI |
|-------|------|---------------|----------------|-----|
| Lint | G1 | Verible | `make lint` | yes |
| Elab | G2 pre | Verilator | cocotb `sim_build/` | yes |
| Sim | G2 | Verilator + cocotb | `make sim TOP=<ip>` | yes |
| Func cov | G3 | cocotb-coverage | `hw/ip/<ip>/dv/coverplan.txt` | via agent-eval |
| Formal | G4 | SymbiYosys + sv2v | `make formal TOP=<ip>` | `formal.yml` |
| Mutation | G5 | mcy | `tools/agent_eval/harness/stages/mutation.py` | agent-eval |
| Score | G5 | agent-eval harness | `make agent-eval PROMPT=…` | `agent-eval.yml` |
| Synth check | G9 pre | Yosys | `make synth-check` | partial |
| PD | G9 | SiliconCompiler | `make pd FLOW=<pdk> TOP=<ip>` | manual |
| Memory VIP | G8 | DRAMsim4 DPI | `hw/vip/dramsim4/` | forthcoming |

Environment (WSL/Linux):

```bash
source ~/oss-cad-suite/environment
source .venv/bin/activate
```

Windows native: prefer WSL for `sby` (needs `sh` for sv2v exec). See
[`docs/subagents_findings/2026-08-04_verible-formal-scheme.md`](../subagents_findings/2026-08-04_verible-formal-scheme.md).

---

## 2. Feature flags (repo + env)

| Flag | Default | Effect |
|------|---------|--------|
| `OPENHBM_SIM_BACKEND` | `verilator` | `verilator` \| `icarus` \| `xcelium` \| `vcs` |
| `OPENHBM_FORMAL_BACKEND` | `sby` | `sby` only today |
| `OPENHBM_UVM_ENABLE` | `0` | `1` → UVM tests via commercial sim (PARK) |
| `OPENHBM_STA_BACKEND` | `none` | `none` \| `openroad` \| `dc` \| `genus` |
| `OPENHBM_LICENSE_MCP` | unset | URL of license-server MCP host (PARK) |

Flags are read by future `tools/plugins/` shims. **Until shims land**, only
OSS backends are wired; setting commercial flags without MCP must print a clear
`PARK: <tool> not configured` and exit non-zero if explicitly requested — but
must not break default `make sim`.

---

## 3. PARK — future commercial plugins

Do not implement fake license checks. Document plug points only.

### Cadence Xcelium + UVM

| Item | Plug point |
|------|------------|
| Sim backend | `OPENHBM_SIM_BACKEND=xcelium` |
| UVM tests | `hw/ip/<ip>/dv-uvm/` (not created until licensed) |
| MCP host | `OPENHBM_LICENSE_MCP` → job queue + `xrun` wrapper |
| WSL/VM | License server on corporate VM; MCP exposes `run_sim(job)` |

### Synopsys VCS

| Item | Plug point |
|------|------------|
| Sim backend | `OPENHBM_SIM_BACKEND=vcs` |
| MCP | Same host pattern as Xcelium |
| CI | Optional matrix job; `continue-on-error` until licensed |

### Synopsys Design Compiler / PrimeTime

| Item | Plug point |
|------|------------|
| STA | `OPENHBM_STA_BACKEND=dc` |
| Flow | `pd/sc_flows/commercial_dc.py` (stub) |
| Signoff | G9 epic only; never blocks G1–G5 |

### Constraint

Commercial jobs **supplement** OSS regression. A green Xcelium run does not
replace `make sim TOP=<ip>` with Verilator.

---

## 4. Agent-eval integration

`tools/agent_eval/harness/stages/` maps 1:1 to gates:

| Stage module | Gate | Plugin |
|--------------|------|--------|
| `lint.py` | G1 | verible |
| `elab.py` | G2 | verilator |
| `sim.py` | G2 | cocotb |
| `func_cov.py` | G3 | cocotb-coverage |
| `formal.py` | G4 | sby |
| `mutation.py` | G5 | mcy |

Weights: `tools/agent_eval/README.md`. Per-IP overrides in
`docs/agent-prompts/<ip>.md`.

---

## 5. Adding a plugin (checklist)

1. Add env flag to this doc and `scripts/delivery_loop/status.py` help text.
2. Implement shim under `tools/plugins/<name>.py` (when needed — YAGNI until license).
3. Default code path unchanged when flag unset.
4. Add PARK section ticket; do not claim G2/G4 pass on commercial-only evidence.
5. Update [`IP_HANDOFF_CHECKLIST.md`](IP_HANDOFF_CHECKLIST.md) if gate meaning shifts.

---

## 6. Makefile surface (canonical)

```bash
make help
make lint
make sim TOP=<ip>
make sim-all
make formal TOP=<ip>
make synth-check
make agent-eval PROMPT=<path>
make pd FLOW=<pdk> TOP=<ip>
make smoke
```

Formal scheme: [`docs/formal/SCHEME.md`](../formal/SCHEME.md).
