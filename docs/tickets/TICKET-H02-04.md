---
id: TICKET-H02-04
epic: EPIC-H02
ip: hbm4_ctrl
status: verify
gates: G0
---

## Verify note (2026-08-05)

- `python util/lint/check_contract_freeze.py` -> exit **0** (parent independent verify).
- Local `make sim TOP=hbm4_ctrl` **blocked**: GNU `make` not on PATH; WSL has no bash
  (`execvpe(bash) failed`). Verilator exists at `C:\oss-cad-suite\bin\verilator`.
- NEEDS-YOU: install GNU Make (or nix/devcontainer) and re-run acceptance one-liner
  before flipping to `closed`. Until then Mode B may COMPLETE freeze surfaces and
  park sim as host-tool residual or CI-only gate.

## Problem

Even if H02-01..03 land docs and per-surface lints, EPIC-H02 acceptance still
requires a **single freeze check** that the three surfaces exist together with
the key signal vocabulary, and that publishing docs did not break leaf
lint/sim. Without this ticket, Mode B cannot run one epic-level assertion and
agents can ship docs that drift from RTL names.

Depends on artifacts from TICKET-H02-01, H02-02, H02-03 (same epic; runner
orders after those are verify-closed or implements only after their docs
exist in-tree).

## Acceptance (EARS)

WHEN `make lint-docs` and the contract-freeze checker run, THE SYSTEM SHALL
fail if any of the AXI contract doc, DFI contract doc, or stub-datapath RFC
0003 is missing or lacks the required key signal / honesty tokens, AND
`make lint` plus `make sim TOP=hbm4_ctrl` SHALL remain green on the leaf
controller.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_contract_freeze.py && make lint && make sim TOP=hbm4_ctrl
```

## Why it is not a one-liner

Must compose an epic-level checker (not re-open RTL), keep false-green ban,
and prove leaf sim still green after doc/lint wiring — the Mode B command
surface for EPIC-H02.

## Step: 4 / 4

## Agent prompt

> Implement TICKET-H02-04 for EPIC-H02. Requires H02-01..03 artifacts already
> in tree (or complete them first if this run is batched after their verify).
>
> 1. Create `util/lint/check_contract_freeze.py` that exits 0 iff **all** of:
>    - AXI contract path from H02-01 exists and names `awvalid_i`, `rdata_o`,
>      `AXI_DATA_W`, `INCR`, `DECERR`
>    - DFI contract path from H02-02 exists and names `dfi_ras_n_o`,
>      `dfi_wrdata_o`, `dfi_rddata_i`, `hbm4_ctrl_dfi_pkg`, `phy_shim`
>    - `docs/rfcs/0003-axi-dfi-stub-datapath.md` exists and matches the H02-03
>      honesty tokens (`fabricat`, `dfi_wrdata_o`, not-forwarded language)
>    - Optional: invoke the three focused checkers and fail if any fails
>      (preferred — one orchestrator, no duplicated regex drift)
>    Print a short OK summary listing the three paths. No `assert True`.
> 2. Wire `check_contract_freeze.py` into `make lint-docs` (can replace
>    calling the three scripts individually **only if** it subprocesses them;
>    do not drop coverage).
> 3. Confirm `hw/ip/hbm4_phy_shim/` still does **not** exist (script may
>    assert absence, or document in OK summary that phy_shim was not created).
> 4. Run min verify: acceptance one-liner. Capture that sim is green.
>
> Do **not** implement phy_shim or datapath. Do **not** close. Update
> `Step: N / 4`. After verify-close of this ticket, epic-agent Mode B can
> re-run the acceptance one-liner for EPIC-H02 completeness.
