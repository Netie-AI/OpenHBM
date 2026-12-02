---
id: TICKET-H08-01
epic: EPIC-H08
ip: hbm4_ctrl_path
status: closed
gates: G0
---

## Problem

PRD-001 s4 / EPIC-H08 require a **named Phase-1 E2E coverplan** and a
stranger-runnable recipe for the path ctrl_path + phy_shim + DRAMsim4.
Today the only subsystem coverplan is H07 cross-IP anti-stub and
explicitly disclaims E2E; phy_shim is still "not yet" on the ctrl_path
README; there is no single documented make/Docker entry that a stranger
can follow for Phase-1 E2E without tribal knowledge.

Evidence:

- `hw/subsystems/hbm4_ctrl_path/dv/coverplan.txt` — header: "Not an H08
  Phase-1 E2E claim"; bins are `ctrl_path_cross.sc01..sc04` only
- `hw/subsystems/hbm4_ctrl_path/README.md` — `hbm4_phy_shim` row status
  "not yet"; "Not an H08 E2E claim"
- No `dv/coverplan_e2e.txt` / `docs/.../phase1_e2e*` / root make target
  naming Phase-1 E2E
- H06 leaf smoke and H07 cross-IP live in separate trees; no composed
  stranger recipe for the full Phase-1 chain

## Acceptance (EARS)

WHEN a stranger opens the Phase-1 E2E doc / coverplan + recipe, THE
SYSTEM SHALL name the coverplan file, the intended scenario IDs, and a
Makefile and/or Docker `openhbm-sim:local` command that documents the
path through wired ctrl_path + `hbm4_phy_shim` + DRAMsim4 — without
claiming the scenarios already pass (H08-02) and without unlocking
JEDEC compliance language (H08-04). Bare Windows MAY document an
honest residual (python structural gate only) when Docker is absent.

## Acceptance one-liner (for verify run)

```bash
python -c "from pathlib import Path; cands=list(Path('.').rglob('*e2e*coverplan*'))+list(Path('.').rglob('*coverplan*e2e*'))+[Path('hw/subsystems/hbm4_ctrl_path/dv/coverplan_e2e.txt'),Path('docs/spec/phase1_e2e_coverplan.txt')]; hit=[p for p in cands if p.is_file()]; assert hit, 'missing named Phase-1 E2E coverplan'; text='\n'.join(p.read_text(encoding='utf-8',errors='replace') for p in hit); assert 'phy_shim' in text.lower() or 'hbm4_phy_shim' in text; assert 'dramsim' in text.lower(); print('OK H08-01 coverplan', *[str(p) for p in hit])"
```

## Why it is not a one-liner

Naming the E2E surface is irreversible narrative: if docs keep saying
"not H08" while inventing bins no test can hit, or if the recipe points
only at H07 anti-stub, later tickets inherit a false-green DoD story.
Must separate coverplan+recipe from scenario implementation (H08-02)
and must not weaken compliance language.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H08-01 for EPIC-H08. Read `docs/epics/EPIC-H08.md`,
> this ticket, PRD-001 s4 (Blueprint), `hw/subsystems/hbm4_ctrl_path/`,
> H06 phy_shim dv smoke, and H05 DPI README. Laptop-ASCII only. No
> GitHub numbers. No H09+. No JEDEC paste. No Cadence/Synopsys (H12).
> Prefer Docker `openhbm-sim:local` in the recipe. Do **not** weaken
> `check_compliance_claims.py`.
>
> 1. Create a **named** Phase-1 E2E coverplan file (prefer
>    `hw/subsystems/hbm4_ctrl_path/dv/coverplan_e2e.txt` or a clearly
>    named path under docs/spec — one canonical file). List a small set
>    of real bins that H08-02 will implement (ctrl_path wired leafs +
>    phy_shim + DRAMsim4 vocabulary). Do **not** claim green yet.
> 2. Document a stranger-runnable recipe: Makefile target and/or
>    Docker one-liner in `hbm4_ctrl_path` README / dv README (and light
>    root README or docs/spec pointer if needed). Path must name
>    ctrl_path + phy_shim + DRAMsim4. Honest residual text if host
>    lacks Docker/make.
> 3. Flip "not yet" / "Not an H08 E2E claim" narrative only to
>    "H08-01 coverplan+recipe landed; scenarios H08-02" — do **not**
>    claim E2E proven or JEDEC compliant.
> 4. Do **not** implement `_scNN_` E2E scenarios (H08-02). Do **not**
>    add traceback (H08-03). Do **not** change compliance gate
>    (H08-04). Do **not** add ready.py (H08-05). Do **not** fix
>    H05-04/H06-04 DPI residuals or ctrl 48/50 training/PMU.
>
> Min verify: acceptance one-liner. Do **not** close. Update
> `Step: N / 5`.
