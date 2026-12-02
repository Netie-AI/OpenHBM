---
id: TICKET-H09-04
epic: EPIC-H09
ip: hbm4_ctrl
status: closed
gates: G0,G5
---

## Problem

EPIC-H09 needs a **named coverplan** and directed `_scNN_` scenarios for
second-port QoS (priority / bandwidth + anti overwrite-queue). H09-03
may land one anti-stomp test; that is not a coverplan. Existing
`hbm4_ctrl` / `hbm4_ctrl_path` coverplans do not name LPU / port-1 /
dual-AXI bins. Without named bins + traceback-ready IDs, Mode B cannot
re-derive F8.

Evidence:

- `hw/ip/hbm4_ctrl/dv/coverplan.txt` — no dual-port / LPU / overwrite
  bins
- `hw/subsystems/hbm4_ctrl_path/dv/coverplan_e2e.txt` — Phase-1 E2E
  only; not H09
- No `coverplan*qos*` / `test_sc*lpu*` / `test_sc*dual*axi*` surface
  required by H09 EARS

## Acceptance (EARS)

WHEN a stranger opens the H09 QoS coverplan and matching cocotb files,
THE SYSTEM SHALL list a small set of real bins covering at least:
(1) second port present / accepts traffic, (2) higher-priority class
preferred vs lower when both request, (3) anti overwrite-queue /
backpressure under contention — with `_scNN_` / `test_scNN_` function
names and **zero** `assert True`. Prefer Docker `openhbm-sim:local`
recipe notes; bare Windows may document structural residual.

## Acceptance one-liner (for verify run)

```bash
python -c "from pathlib import Path; cps=list(Path('hw/ip/hbm4_ctrl').rglob('*coverplan*'))+list(Path('hw/subsystems').rglob('*coverplan*qos*'))+list(Path('hw/ip/hbm4_ctrl').rglob('*qos*coverplan*')); cps=[p for p in cps if p.is_file()]; text='\n'.join(p.read_text(encoding='utf-8',errors='replace') for p in cps); assert cps and ('qos' in text.lower() or 'lpu' in text.lower() or 'port' in text.lower()), 'missing H09 QoS coverplan'; tests=list(Path('hw/ip/hbm4_ctrl/dv/tests').glob('test*.py')); body='\n'.join(p.read_text(encoding='utf-8',errors='replace') for p in tests); assert 'test_sc' in body or '_sc' in body; assert 'assert True' not in body.replace(' ', ''); print('OK H09-04 coverplan+scNN', *[str(p) for p in cps])"
```

## Why it is not a one-liner

Coverplan without runnable scenario IDs is an H03/H08 false-green.
Must bind F8 bins to tests without claiming H10 mesh or JEDEC.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H09-04 for EPIC-H09. Requires H09-02 dual surface +
> H09-03 anti-stomp behaviour (extend H09-03 tests if needed). Read
> EPIC-H09, existing `hbm4_ctrl/dv/coverplan.txt`, H08 E2E coverplan
> shape (do **not** rename Phase-1 E2E), and
> `util/lint/check_scenario_ids.py`. Prefer Docker
> `openhbm-sim:local`. Laptop-ASCII. No H10+. No JEDEC paste. Do **not**
> weaken compliance gate.
>
> 1. Create a **named** H09 coverplan (prefer
>    `hw/ip/hbm4_ctrl/dv/coverplan_qos.txt` or a clearly titled section
>    / file under ctrl dv — one canonical file). Bins must name
>    second-port / LPU + QoS priority/bandwidth + anti-overwrite.
> 2. Implement directed cocotb `_scNN_` / `test_scNN_` scenarios that
>    hit those bins (may extend H09-03 file). No `assert True`.
> 3. Document Docker / make recipe pointer in ctrl dv README (honest
>    residual if host blocked).
> 4. Do **not** claim Phase-1 incomplete. Do **not** claim LPU mesh.
> 5. Do **not** add Mode B ready.py (H09-05 owns that).
>
> Min verify: acceptance one-liner (+ pytest under Docker if available).
> Do **not** close. Update `Step: N / 5`.
