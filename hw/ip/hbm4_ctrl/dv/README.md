# hbm4_ctrl DV

Leaf cocotb / directed tests for `hbm4_ctrl`.

## Coverplans

| File | Scope |
| ---- | ----- |
| `coverplan.txt` | Phase-1 leaf bins (axi / multichan) -- agent-eval |
| `coverplan_qos.txt` | EPIC-H09 / F8 second-port QoS (do not merge into Phase-1 E2E) |

Phase-1 E2E remains at
`hw/subsystems/hbm4_ctrl_path/dv/coverplan_e2e.txt` (do not rename).

## H09 QoS recipe (TICKET-H09-04)

Named coverplan: `coverplan_qos.txt`. Directed scenarios:
`tests/test_qos_anti_overwrite.py` (`test_sc41_*`..`test_sc45_*`).

```bash
# Prefer Docker when openhbm-sim:local is built (full Verilator path):
docker run --rm -v "$PWD":/work -w /work openhbm-sim:local \
  python -m pytest hw/ip/hbm4_ctrl/dv/tests/test_qos_anti_overwrite.py -q

# Same directed suite on a host with pytest (no Verilator required for H09-04):
python -m pytest hw/ip/hbm4_ctrl/dv/tests/test_qos_anti_overwrite.py -q

# Structural acceptance one-liner (Windows-safe):
python -c "from pathlib import Path; cps=list(Path('hw/ip/hbm4_ctrl').rglob('*coverplan*'))+list(Path('hw/subsystems').rglob('*coverplan*qos*'))+list(Path('hw/ip/hbm4_ctrl').rglob('*qos*coverplan*')); cps=[p for p in cps if p.is_file()]; text='\n'.join(p.read_text(encoding='utf-8',errors='replace') for p in cps); assert cps and ('qos' in text.lower() or 'lpu' in text.lower() or 'port' in text.lower()), 'missing H09 QoS coverplan'; tests=list(Path('hw/ip/hbm4_ctrl/dv/tests').glob('test*.py')); body='\n'.join(p.read_text(encoding='utf-8',errors='replace') for p in tests); assert 'test_sc' in body or '_sc' in body; assert 'assert True' not in body.replace(' ', ''); print('OK H09-04 coverplan+scNN', *[str(p) for p in cps])"
```

Bare Windows residual: directed pytest above is the H09-04 proof surface;
full-chip dual-port cocotb via `make -C hw/ip/hbm4_ctrl/dv` may remain
host-blocked without GNU make / WSL / Docker. Do **not** claim LPU mesh
(H10) or JESD270-4A compliance from dual-port green.

## Scenario traceback (H09 QoS)

Maps every `coverplan_qos.txt` bin to a repo-local scenario ID and test.
Scenario IDs are for coverplan/docs traceback (not JEDEC).

| bin | scenario | test | notes |
| --- | --- | --- | --- |
| `qos.sc42_lpu_second_port_present` | sc42 | `test_sc42_lpu_second_port_present` | Port-1 LPU present + admits traffic |
| `qos.sc43_priority_class_preferred` | sc43 | `test_sc43_qos_priority_class_preferred` | higher qos_class preferred |
| `qos.sc44_anti_overwrite_backpressure` | sc44 | `test_sc44_anti_overwrite_backpressure` | inflight lock / no stomp |
| `qos.sc45_same_class_bandwidth_dwrr` | sc45 | `test_sc45_qos_same_class_bandwidth_dwrr` | same-class DWRR share |

Leaf Phase-1 traceback stays in `doc/hbm4_ctrl.md` (`coverplan.txt`).
