# Netie Open HBM

> The RISC-V of memory and AI accelerators.

An open-source HBM4 memory-subsystem **scaffold** aimed at eventual JEDEC
JESD270-4A compliance (controller + PHY-shim + DFT + RAS), tightly coupled to
an open RISC-V-native LPU accelerator. Apache-2.0 RTL, CERN-OHL-W-2.0
analog/GDSII target, trademark-controlled compatibility certification planned.
**Not JEDEC-certified and not a complete 32x2 controller yet.**

## Status

**Start here (timing + honesty):** [`docs/spec/README.md`](docs/spec/README.md) -- under-10-minute path to clean-room timing, arrival order, and the compliance-claim ban.

**OpenHBM v0.2.x** -- five leaf IPs / 20 modules under `hw/ip/*/rtl/`
(`hbm4_ctrl`, `refresh_mgr`, `ecc`, `addr_map`, `hbm4_phy_shim`) with leaf
cocotb suites, SymbiYosys BMC on small invariants, and an agent-eval harness.
Cross-IP controller-path wiring lives under
[`hw/subsystems/hbm4_ctrl_path/`](hw/subsystems/hbm4_ctrl_path/) (H07 leafs
wired). **Phase-1 E2E simulation path proven** (named
[`coverplan_e2e.txt`](hw/subsystems/hbm4_ctrl_path/dv/coverplan_e2e.txt),
directed sc20..sc23, recipe `make e2e-phase1`; prefer Docker
`openhbm-sim:local` -- DPI may residual-skip on bare Windows). Still **not**
JEDEC-certified and **not** JESD270-4A compliant. See
[CHANGELOG.md](CHANGELOG.md).

**Phase 0 / early Phase 1** -- repository skeleton, toolchain pinning, and leaf
IP bootstrap. See [Plan.md](Plan.md) for the 36-month strategic plan. Clean-room
timing placeholders live in [`docs/spec/hbm4_timing.adoc`](docs/spec/hbm4_timing.adoc)
(`[SEE-SPEC]` / CSR-programmable; do not treat burned RTL constants as
JESD270-4A parametric truth). Blueprint / PRD pointer:
[`docs/prd/PRD-001.md`](docs/prd/PRD-001.md).

## What this is

A simulation-first HBM4 controller **prototype** plus supporting leaf IP that:

- Targets JEDEC JESD270-4A geometry (32 channels x 2 pseudo-channels x 2048-bit)
  as the end-state; current `hbm4_ctrl` is parameterizable multi-channel AXI +
  bank FSM + DFI bridge (not full dual-command / dual-PC / init-MRS yet)
- Runs leaf-IP regression on Verilator + cocotb; HBM4 BFM (`hw/vip/dramsim4/`)
  is still a scaffold, not a full DRAMsim3 fork
- Aims to synthesise through OpenROAD (and iEDA as second source) on open PDKs
- Ships an AI-agent training pipeline (`tools/agent_eval/`) that turns
  agent-authored RTL into a numeric CI gate (lint -> sim -> coverage -> formal
  -> mutation -> score)

## Repository layout

```text
netie-open-hbm/
  CLAUDE.md AGENTS.md LICENSE NOTICE README.md
  flake.nix .devcontainer/
  .github/workflows/         # CI: lint, sim, formal, fpga, asic, agent-eval, chiplet
  docs/                      # spec, arch, rfcs, agent-prompts, legal, grants
  hw/ip/                     # five leaf IPs (present today)
    addr_map/                # programmable XOR address mapping
    hbm4_ctrl/               # HBM4 controller skeleton (AXI + bank FSM + DFI)
    ecc/                     # Reed-Solomon chipkill-style link ECC
    refresh_mgr/             # DRFM + PRAC counters (not yet wired into ctrl)
    hbm4_phy_shim/           # DFI <-> DRAMsim4 BFM/DPI shim (H06)
  hw/subsystems/             # integration homes (H07 wired; H08 E2E naming)
    hbm4_ctrl_path/          # addr_map/ecc/refresh_mgr wired; coverplan_e2e (H08-01)
  # Planned / not yet in tree: cdc, mbist_wrapper, accel_core, prim_generic
  hw/vendor/                 # vendored deps (via util/vendor.py)
  hw/vip/                    # dramsim4 scaffold, axi/dfi VIP stubs
  tools/agent_eval/          # AI-agent RTL evaluation harness
  util/                      # vendor.py, reggen, testplanner, dvsim
```

**Canonical RTL** lives under `hw/ip/`. The `arxiv_package/` tree (if present) is a
frozen snapshot for preprint drops â€” do not edit it for product development.

## Pinned toolchain

| Tool                  | Version     | Source                                          |
| --------------------- | ----------- | ----------------------------------------------- |
| OSS CAD Suite         | 2026-04-02  | https://github.com/YosysHQ/oss-cad-suite-build  |
| Verilator             | 5.046+      | bundled in OSS CAD Suite                        |
| cocotb                | 2.0.1       | pip                                              |
| pyuvm                 | 4.0.1       | pip                                              |
| SiliconCompiler       | 0.34.0      | pip                                              |
| ASAP7 PDK             | r1p7        | https://github.com/The-OpenROAD-Project/asap7   |
| SkyWater 130 PDK      | latest      | https://github.com/google/skywater-pdk          |
| IHP SG13G2 PDK        | latest      | https://github.com/IHP-GmbH/IHP-Open-PDK        |
| iEDA (second-source)  | docker tag `iedaopensource/release:latest` | https://github.com/OSCC-Project/iEDA |
| JESD270-4A            | v1.1 (Dec 2025) | JEDEC free registration                     |

## Getting started

```bash
nix develop                                           # or: devcontainer up
make lint                                              # verible
make sim TOP=addr_map                                  # cocotb x Verilator
make formal TOP=addr_map                               # SymbiYosys
make pd FLOW=asap7 TOP=addr_map                        # SiliconCompiler -> ASAP7
make agent-eval PROMPT=docs/agent-prompts/addr_map.md  # gate threshold 80/100
```

See [`docs/getting_started.md`](docs/getting_started.md) and the per-IP `doc/`
directories.

Phase-1 E2E simulation path proven (H08-01..03): coverplan
[`hw/subsystems/hbm4_ctrl_path/dv/coverplan_e2e.txt`](hw/subsystems/hbm4_ctrl_path/dv/coverplan_e2e.txt);
directed `_scNN_` in
[`test_sc20_ctrl_path_e2e.py`](hw/subsystems/hbm4_ctrl_path/dv/tests/test_sc20_ctrl_path_e2e.py);
recipe `make e2e-phase1` or
`docker run --rm -v "$PWD":/work -w /work openhbm-sim:local make e2e-phase1`.
DPI may honest-skip on bare Windows (Docker residual honesty). Second AXI
+ QoS attach (H09: LPU Port-1 / F8 anti overwrite-queue) lands under
`python util/lint/check_lpu_axi_qos_ready.py`. Minimal LPU mesh that
exercises Port-1 (H10: N>=2 stub tiles) lands under
`python util/lint/check_lpu_mesh_mvp_ready.py` — that is **not**
production RedMulE / 16-tile fabric, still **not** JEDEC-certified, and
does **not** claim full JESD270-4A compliance. Wave-6 open-PDK PPA reports / OpenROAD + iEDA second-source honesty
lives at [`docs/pd/pd_signoff_honesty.md`](docs/pd/pd_signoff_honesty.md)
and Mode B `python util/lint/check_pd_signoff_ready.py` — that is
**not** tapeout ready, **not** shuttle signed off from sky130 alone,
still **not** JEDEC-certified, and does **not** claim full JESD270-4A
compliance.

### Windows devcontainer note

The devcontainer mounts a host-side cache for the OSS CAD Suite tarball
(`.devcontainer/devcontainer.json` -> `mounts`) so it isn't re-downloaded on
every rebuild. The mount source is `${localEnv:HOME}/.cache/oss-cad-suite`.

On Windows you must set `HOME` before opening the devcontainer (PowerShell does
not set it by default). If `HOME` is unset, Docker may fail with
`bind source path does not exist: /.cache/oss-cad-suite`.

Set `HOME` in your session or PowerShell profile before **Reopen in Container**:

```powershell
if (-not $env:HOME) { $env:HOME = $env:USERPROFILE }
```

After `HOME` is set, create the cache directory once before first opening the
devcontainer:

```powershell
New-Item -ItemType Directory -Force -Path "$env:HOME\.cache\oss-cad-suite"
```

## License

- RTL: Apache-2.0 (this file's [LICENSE](LICENSE))
- Analog / mixed-signal PHY / GDSII: CERN-OHL-W-2.0 (forthcoming with phy_shim)
- Documentation: CC-BY-4.0
- Trademark: "Netie Open HBM Compatible(TM)" -- compatibility certification mark,
  managed per [`docs/legal/trademark_policy.md`](docs/legal/trademark_policy.md)

Every commit must carry a Developer Certificate of Origin sign-off
(`git commit -s`). For larger contributions an ICLA will be required before
silicon-bound RTL freeze; see [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md).

## Citation

```bibtex
@misc{netie_open_hbm_2026,
  title  = {Netie Open HBM: a simulation-first HBM4 controller scaffold (not JEDEC-certified) and RISC-V-native LPU},
  author = {{The Netie Open HBM Authors}},
  year   = {2026},
  howpublished = {\url{https://github.com/netie-open-hbm/netie-open-hbm}},
  note   = {arXiv preprint forthcoming}
}
```
