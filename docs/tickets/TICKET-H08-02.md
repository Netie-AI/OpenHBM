---
id: TICKET-H08-02
epic: EPIC-H08
ip: hbm4_ctrl_path
status: closed
gates: G0,G5,G8
---

## Problem

PRD-001 s4 requires a runnable Phase-1 E2E path through wired leafs +
phy_shim + DRAMsim4. H07 landed anti-stub / sc04 leaf hooks only; H06
landed a leaf-level ctrl-shim-DRAMsim4 bridge; phy_shim is still unbound
on `hbm4_ctrl_path`. No directed `_scNN_` scenario exercises the
**composed** Phase-1 chain against the H08-01 E2E coverplan bins.

Evidence:

- `hbm4_ctrl_path` dv tests disclaim H08 E2E (`test_hbm4_ctrl_path_*.py`)
- README: phy_shim bind "not yet"
- H06 `test_sc10_ctrl_shim_dramsim4_bridge` is leaf phy_shim dv — does
  not assert wired `addr_map` / `ecc` / `refresh_mgr` on ctrl_path
- No subsystem test file naming Phase-1 E2E `_scNN_` bins from
  coverplan_e2e

## Acceptance (EARS)

WHEN the directed Phase-1 E2E `_scNN_` scenario(s) run (prefer Docker
`openhbm-sim:local`), THE SYSTEM SHALL exercise a path that names wired
ctrl_path leafs (`addr_map` / `ecc` / `refresh_mgr`) **and**
`hbm4_phy_shim` **and** DRAMsim4 DPI vocabulary, mapped to H08-01 E2E
coverplan bins — AND if Docker / Verilator / DPI lib is unavailable on
the host, the node SHALL `pytest.skip` with an explicit H08-02 residual
(never `assert True` or silent stub-as-green). No JEDEC compliance
claim.

## Acceptance one-liner (for verify run)

```bash
python -c "from pathlib import Path; import re; root=Path('hw/subsystems/hbm4_ctrl_path/dv/tests'); assert root.is_dir(); files=list(root.glob('*.py')); text='\n'.join(p.read_text(encoding='utf-8',errors='replace') for p in files); assert re.search(r'test_sc\d+_.*e2e|test_.*_sc\d+_.*e2e|_sc\d+_.*e2e', text, re.I) or re.search(r'def test_sc\d+_', text), 'missing E2E scNN test'; assert 'phy_shim' in text.lower() or 'hbm4_phy_shim' in text; assert 'dramsim' in text.lower(); print('OK H08-02 E2E scNN surface')"
```

(Full sim green preferred under Docker; bare Windows structural presence
+ honest skip residual is acceptable for min verify when host-blocked.)

## Why it is not a one-liner

Composing wired leafs + shim + DPI without inventing a fake green is the
trap: binding phy_shim into the path (or a TB that instantiates both)
while keeping H07 anti-stub honest, and skipping cleanly when the DPI
`.so` cannot load on bare Windows. Must not weaken H01 compliance ban
or claim full JEDEC from a smoke pass.

## Step: 5 / 5

## Notes (implement run; not closed)

- Added `hw/subsystems/hbm4_ctrl_path/dv/tests/test_sc20_ctrl_path_e2e.py`
  (`test_sc20`..`sc23`) mapped to `coverplan_e2e` bins.
- `make e2e-phase1` now runs the directed pytest.
- Bare Windows verify: 2 passed (sc20/sc21), 2 skipped with explicit
  H08-02 residual (unloadable Linux `libdramsim4_dpi.so`). Prefer
  Docker `openhbm-sim:local` for DPI green. Status remains **open**
  pending a different verify run.

## Agent prompt

> Implement TICKET-H08-02 for EPIC-H08. Requires H08-01 coverplan +
> recipe in tree (or complete them first). Read EPIC-H08, H08-01,
> `hbm4_ctrl_path` RTL/dv, H06 bridge smoke, H05 DPI. Laptop-ASCII.
> No H09+. No JEDEC paste. Prefer Docker `openhbm-sim:local` for sim
> acceptance. Do **not** weaken `check_compliance_claims.py`.
>
> 1. Add directed `_scNN_` / `test_scNN_` E2E scenario(s) under
>    `hw/subsystems/hbm4_ctrl_path/dv/tests/` (or clearly named E2E
>    companion) that exercise wired leafs + phy_shim + DRAMsim4. Thin
>    bind of phy_shim into the path TB is OK if needed; do not boil
>    the ocean into full memory-accurate ChipKill.
> 2. Map scenarios to H08-01 E2E coverplan bins (touch/writer if the
>    repo pattern requires it). No empty bins. No `assert True`.
> 3. Honest skip residual when Docker/Verilator/DPI unavailable
>    (mirror H05-04 / H06-04). Prefer Docker green for the claim.
> 4. Do **not** invent traceback tables yet (H08-03). Do **not**
>    change press compliance language beyond what H08-01 already
>    allowed (H08-04). Do **not** add ready.py (H08-05). Do **not**
>    fix ctrl training/PMU 48/50 unless E2E regresses those paths.
>
> Min verify: acceptance one-liner; Docker sim if available. Do **not**
> close. Update `Step: N / 5`.
