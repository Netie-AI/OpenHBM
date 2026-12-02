# lpu_mesh DV (TICKET-H10-04 / EPIC-H10)

Named mesh MVP coverplan + `_scNN_` scenarios proving second-port traffic
reaches controller **Port-1 via `lpu_mesh_top`** (stub tile soft cmd ->
edge mux), not TB-only Port-1 poke as the sole proof.

| File | Role |
| ---- | ---- |
| `coverplan.txt` | `mesh.sc50_*` / `mesh.sc51_*` bins |
| `tests/test_lpu_mesh.py` | `test_sc50_*` / `test_sc51_*` |
| `env/lpu_mesh_ref.py` | Directed edge-mux golden |

Do **not** treat `hw/ip/hbm4_ctrl/dv/coverplan_qos.txt` (H09 qos.sc42..45)
as mesh proof. Do **not** claim RedMulE / 16-tile TileLink-C / JESD
compliance. Mode B ready.py is H10-05 (not this ticket).

## Prefer Docker

```bash
docker run --rm -v "$PWD":/work -w /work openhbm-sim:local \
  python -m pytest hw/ip/lpu_mesh/dv/tests/ -q -k sc
```

Full Verilator cocotb (when GNU make + cocotb + Verilator present):

```bash
make -C hw/ip/lpu_mesh/dv sim
```

## Bare Windows residual (honest)

Host may lack Verilator / GNU make. Directed pytest still binds mesh RTL
tokens + coverplan and fails if they are missing:

```bash
python -m pytest hw/ip/lpu_mesh/dv/tests/ -q -k sc
```

Or via Makefile target (needs make):

```bash
make -C hw/ip/lpu_mesh/dv pytest-directed
```

## Scenario traceback

| bin | scenario | test |
| --- | --- | --- |
| `mesh.sc50_two_tile_elaborate` | sc50 | `test_sc50_two_tile_elaborate` |
| `mesh.sc51_tile_drives_port1` | sc51 | `test_sc51_tile_drives_port1` |
