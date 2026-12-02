# hbm4_ctrl_path DV (TICKET-H07-04 / H08-01)

Cross-IP anti-stub + directed smoke for the controller-path subsystem,
plus the **named Phase-1 E2E coverplan + stranger recipe** (H08-01).

## Always (bare Windows OK)

```bash
python hw/subsystems/hbm4_ctrl_path/dv/check_anti_stub.py
python -m pytest hw/subsystems/hbm4_ctrl_path/dv/tests/test_hbm4_ctrl_path_cross_ip.py -q
```

Negative proof (must exit 0 = "stubbing fails as required"):

```bash
python hw/subsystems/hbm4_ctrl_path/dv/check_anti_stub.py --mutate-stub u_ecc
python hw/subsystems/hbm4_ctrl_path/dv/check_anti_stub.py --mutate-stub u_addr_map
python hw/subsystems/hbm4_ctrl_path/dv/check_anti_stub.py --mutate-stub u_refresh_mgr
```

## Docker / Verilator cocotb (H07 cross-IP; preferred when available)

```bash
docker run --rm -v "$PWD":/work -w /work openhbm-sim:local \
  make -C hw/subsystems/hbm4_ctrl_path/dv
```

Host residual: if GNU make / Verilator / `openhbm-sim:local` is absent,
structural anti-stub (above) is the H07 gate; do **not** invent Phase-1
E2E green from sc01-sc03 alone. sc04 bins are hit only under sim.

## Phase-1 E2E coverplan + recipe (H08-01/02)

Canonical coverplan: [`coverplan_e2e.txt`](coverplan_e2e.txt)

Composed path (H08-02 directed `_scNN_` in
`tests/test_sc20_ctrl_path_e2e.py`):

1. wired `hbm4_ctrl_path` leafs (`addr_map` / `ecc` / `refresh_mgr`)
2. `hbm4_phy_shim` (thin TB / Python golden bind)
3. DRAMsim4 DPI (`hw/vip/dramsim4`)

Scenario IDs (coverplan <-> tests):

- `ctrl_path_e2e.sc01_wired_leafs_present` <-> `test_sc20_e2e_wired_leafs_present`
- `ctrl_path_e2e.sc02_phy_shim_dfi_bind` <-> `test_sc21_e2e_phy_shim_dfi_bind`
- `ctrl_path_e2e.sc03_dramsim4_dpi_act_rd` <-> `test_sc22_e2e_dramsim4_dpi_act_rd`
- `ctrl_path_e2e.sc04_composed_ctrl_path_shim_dramsim4` <-> `test_sc23_e2e_composed_ctrl_path_shim_dramsim4`

Stranger-runnable recipe (prefer Docker for DPI green):

```bash
docker run --rm -v "$PWD":/work -w /work openhbm-sim:local \
  make e2e-phase1
```

Equivalent without Docker (GNU make on host):

```bash
make e2e-phase1
# or:
make -C hw/subsystems/hbm4_ctrl_path/dv e2e-phase1
```

Bare Windows / no Docker residual: run directed E2E pytest directly.
sc01/sc02 are structural; sc03/sc04 `pytest.skip` with explicit
H08-02 residual when `libdramsim4_dpi` cannot load (never stub-as-green).
No JEDEC compliance claim:

```bash
python -m pytest hw/subsystems/hbm4_ctrl_path/dv/tests/test_sc20_ctrl_path_e2e.py -q
```

E2E Scenario/Coverplan traceback: parent [`README.md`](../README.md)
(H08-03). Compliance-gate honesty is H08-04.

## Coverplans

| File | Scope |
| ---- | ----- |
| `coverplan.txt` | H07 cross-IP anti-stub (`ctrl_path_cross.sc01`..`sc04`) |
| `coverplan_e2e.txt` | Phase-1 E2E (`ctrl_path_e2e.sc01`..`sc04`); H08-02 `_scNN_` landed |
