---
id: TICKET-H05-01
epic: EPIC-H05
ip: dramsim4
status: closed
gates: G0,G8
---

## Problem

EPIC-H05 / PRD Wave 3 require vendoring DRAMsim3 and an honest README upgrade.
Today the lockfile is a placeholder and the tree was never refreshed; README
still says Phase-0 scaffold only.

Evidence:

- `hw/vendor/dramsim3_ref.lock.hjson` — `rev` is all zeros
  (`0000000000000000000000000000000000000000`); cannot refresh hermetically
- `third_party/dramsim3_ref/` — absent (lock `target_dir` never populated)
- `hw/vip/dramsim4/README.md` — "Phase-0 scaffolding only"; plan-of-record
  names `util/vendor.py --refresh dramsim3_ref` but that cannot succeed
- `util/vendor.py` exists and loads `*.lock.hjson`; `--list` will show
  `dramsim3_ref` but refresh against zero SHA fails

## Acceptance (EARS)

WHEN `python util/vendor.py --refresh dramsim3_ref` runs against the pinned
lockfile, THE SYSTEM SHALL populate `third_party/dramsim3_ref/` with MIT
DRAMsim3 sources at a real upstream SHA (not all-zeros), AND
`hw/vip/dramsim4/README.md` SHALL state vendored status honestly (what
landed vs still missing: timing patch, DPI, cocotb smoke) without claiming
full JESD compliance or phy_shim integration.

## Acceptance one-liner (for verify run)

```bash
python util/vendor.py --refresh dramsim3_ref && python -c "from pathlib import Path; p=Path('third_party/dramsim3_ref'); assert p.is_dir() and any(p.iterdir()), p; print('OK vendored', p)"
```

(Also open README: must not retain "Phase-0 scaffolding only" as the sole
status line after this ticket.)

## Why it is not a one-liner

Must pick a real DRAMsim3 commit, make refresh hermetic under existing
`util/vendor.py`, and rewrite README status without lying about DPI/timing
(those are later tickets). Zero-SHA lock is an irreversible pin decision.

## Step: 4 / 4

## Agent prompt

> Implement TICKET-H05-01 for EPIC-H05. Read `docs/epics/EPIC-H05.md`, this
> ticket, `hw/vip/dramsim4/README.md`, `hw/vendor/dramsim3_ref.lock.hjson`,
> and `util/vendor.py`. Laptop-ASCII only. No phy_shim. No GitHub numbers.
> No H06+. No JEDEC table paste. No Cadence/Synopsys (H12).
>
> 1. Pin a real upstream SHA in `hw/vendor/dramsim3_ref.lock.hjson` for
>    https://github.com/umd-memsys/DRAMsim3.git (MIT). Keep
>    `target_dir: third_party/dramsim3_ref`. Document the chosen rev in the
>    lock comment (date + why if not tip).
> 2. Run `python util/vendor.py --refresh dramsim3_ref` so
>    `third_party/dramsim3_ref/` exists with sources. Ensure refresh is
>    reproducible (`--verify` path remains valid for this lock).
> 3. Upgrade `hw/vip/dramsim4/README.md` Status: remove "Phase-0 scaffolding
>    only" as the shipped claim. State clearly: vendored tree present;
>    timing patch / DPI / cocotb smoke still forthcoming (name H05-02..04).
>    Keep clean-room timing pointer to `docs/spec/hbm4_timing.adoc`.
> 4. Do **not** invent `scripts/patch_dramsim3_for_hbm4.py`, DPI `.cc`, or
>    cocotb smoke here.
>
> Min verify: acceptance one-liner. Prefer python-invokable; do not require
> `make sim`. Do **not** close. Update `Step: N / 4`.
