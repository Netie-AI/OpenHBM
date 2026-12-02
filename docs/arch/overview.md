# Architecture overview

Netie Open HBM at one glance.

**Honesty (H07-03):** five leaf IPs exist under `hw/ip/` (`addr_map`, `ecc`,
`hbm4_ctrl`, `refresh_mgr`, `hbm4_phy_shim`). Path top
[`hw/subsystems/hbm4_ctrl_path/`](../../hw/subsystems/hbm4_ctrl_path/)
instantiates `u_addr_map`, `u_ecc`, and `u_refresh_mgr`. Solid path->leaf
edges below mean those instances exist; dotted leaf->ctrl edges mean the
`hbm4_ctrl` leaf is **not yet parented** under the path (bind later).
G7 for `hbm4_ctrl_path` Mode B COMPLETE (H07; anti-stub + ready gate).
Do not claim SoC-wide G7. Phase-1 E2E ready (H08) does **not** unlock
compliance. Second AXI + QoS attach (H09 dual-slave / F8) is the Wave-5
surface via `check_lpu_axi_qos_ready.py`. Minimal LPU mesh exercises
Port-1 (H10 Mode B):
[`hw/ip/lpu_mesh/doc/lpu_mesh.md`](../../hw/ip/lpu_mesh/doc/lpu_mesh.md)
via `check_lpu_mesh_mvp_ready.py` (contract + stub + N>=2 + coverplan).
Not production accel_core / RedMulE. 16-tile / TileLink-C below is
**aspirational / deferred** -- not the Wave-5 MVP.

```mermaid
flowchart TB
    subgraph host [Host]
      cpu[CPU + DMA]
    end

    subgraph chip [Netie Open HBM SoC]
      path[hbm4_ctrl_path H07]
      addr[addr_map]
      ctrl[hbm4_ctrl]
      ecc[ecc]
      ref[refresh_mgr]
      phy[hbm4_phy_shim]
      mesh[lpu_mesh MVP N>=2 stubs]
      lpu[accel_core: 16 LPU tiles aspirational deferred]
      noc[NoC: TileLink-C 4x4 aspirational deferred]
    end

    subgraph mem [HBM4 stack]
      hbm[(32 ch x 2 pCh x 16 banks)]
    end

    cpu -- AXI4 + APB --> path
    path --> addr
    path --> ecc
    path --> ref
    path -.-> ctrl
    addr -.-> ctrl
    ref -.-> ctrl
    ecc -.-> ctrl
    ctrl -- DFI --> phy
    phy <--> hbm

    mesh -- Port-1 lpu AXI --> ctrl
    cpu -. TileLink-C aspirational .-> noc
    noc -.-> lpu
    lpu -.-> ctrl
```

## Reading order

1. `Plan.md` -- the 36-month strategic plan.
2. `docs/arch/overview.md` -- this file.
3. `docs/spec/hbm4_timing.adoc` -- clean-room HBM4 timing summary.
4. `docs/agent-prompts/<ip>.md` -- per-IP agent prompts.
5. `hw/ip/<ip>/doc/<ip>.md` -- per-IP detail.

## Cross-cutting concerns

| Concern              | Where it lives                                    |
| -------------------- | ------------------------------------------------- |
| Style contract       | `CLAUDE.md`, `AGENTS.md`                          |
| Toolchain            | `flake.nix`, `.devcontainer/`, `pyproject.toml`   |
| CI                   | `.github/workflows/`                              |
| Verification harness | `tools/agent_eval/`                               |
| Open EDA flows       | `pd/sc_flows/`                                    |
| PD signoff honesty   | `docs/pd/pd_signoff_honesty.md` + `check_pd_signoff_ready.py` (Wave 6 open-PDK PPA / OpenROAD+iEDA honesty; not tapeout) |
| Custom cells         | `pd/cells/`                                       |
| Packaging screening  | `pkg/openems/`                                    |
| Export-control posture | `docs/legal/export_control.md`                  |
