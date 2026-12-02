# `hw/ip/refresh_mgr`

Per-bank refresh scheduling for HBM4 with DRFM (DRAM Refresh Management) and
PRAC (Per-Row Activation Counter) rowhammer mitigation. See
[`docs/agent-prompts/refresh_mgr.md`](../../../docs/agent-prompts/refresh_mgr.md)
for the functional spec and test plan.

Leaf RTL: `rtl/refresh_mgr.sv`. Types/params: `rtl/refresh_mgr_pkg.sv`.
Thresholds and window lengths are clean-room parameters; do not paste JEDEC
tables here -- see `docs/spec/hbm4_timing.adoc` `[SEE-SPEC]` for timing.

## Port and parameter table

Single clock domain `clk_i` / `rst_ni`. Defaults below match module / package
parameters (`PracThresh=1024`, `PracTopK=64`, `NumBanks=16`, `CreditMax=4`,
`RowW=17`, `BgW=2`, `BaW=2`, `CountW=16`).

| name | dir | width | clock domain | reset value |
| --- | --- | --- | --- | --- |
| `clk_i` | in | 1 | clk_i | - |
| `rst_ni` | in | 1 | clk_i | - |
| `act_valid_i` | in | 1 | clk_i | - |
| `act_bg_i` | in | `BgW` (2) | clk_i | - |
| `act_ba_i` | in | `BaW` (2) | clk_i | - |
| `act_row_i` | in | `RowW` (17) | clk_i | - |
| `trefw_tick_i` | in | 1 | clk_i | - |
| `credit_release_i` | in | 1 | clk_i | - |
| `drfm_pending_o` | out | 1 | clk_i | `1'b0` |
| `drfm_target_bg_o` | out | `BgW` (2) | clk_i | `'0` |
| `drfm_target_ba_o` | out | `BaW` (2) | clk_i | `'0` |
| `drfm_target_row_o` | out | `RowW` (17) | clk_i | `'0` |
| `drfm_ack_i` | in | 1 | clk_i | - |
| `prac_overflow_alert_o` | out | 1 | clk_i | comb from sticky state |

Module parameters: `PracThresh`, `PracTopK`, `NumBanks`, `CreditMax`,
`RowW`, `BgW`, `BaW`, `CountW` (override package defaults when elaborated).

## Cycle narrative

Canonical happy path (activation storm -> DRFM arm -> ack), rising-edge
update order as in `refresh_mgr.sv`:

1. While not in a `tREFW` tick cycle, assert `act_valid_i` with
   `act_bg_i` / `act_ba_i` / `act_row_i`; Misra-Gries updates the per-bank
   top-K PRAC slot for that row.
2. When a slot count reaches `PracThresh`, the hit bank still has credit,
   and no request is already pending: arm `drfm_pending_o` and latch
   `drfm_target_*_o` to the hit bank/row.
3. Downstream consumes the DRFM and pulses `drfm_ack_i` while pending:
   credit for the latched bank decrements, matching PRAC slots clear, and
   sticky pending deasserts. (`tREFW` ticks decay counters and replenish
   credits on a separate path; overflow alert fires if thresh is hit with
   no credits left.)

## Diagram

Refresh / DRFM / PRAC handshake: [`docs/diagrams/refresh_mgr.mmd`](../../../docs/diagrams/refresh_mgr.mmd)

## Files

| Path | Purpose |
| --- | --- |
| `rtl/refresh_mgr_pkg.sv` | Types, parameters, FSM encodings |
| `rtl/refresh_mgr.sv` | Top refresh manager |
| `data/refresh_mgr.hjson` | IP metadata (no CSRs in v0.2) |
| `dv/env/refresh_mgr_ref.py` | Pure-Python golden |
| `dv/tests/test_refresh_mgr.py` | Cocotb tests |
| `fpv/refresh_liveness.sby` | SymbiYosys: pending-refresh liveness BMC |
| `fpv/abs_bank_machine.sv` | Formal abstractions |
| `fpv/refresh_liveness.sv` | Formal wrapper |
| `dv/mcy/` | Mutation coverage (MCY) |

## Scenario traceback

Maps every `dv/coverplan.txt` bin to a repo-local scenario ID and cocotb test.
Scenario IDs are for coverplan/docs traceback (not JEDEC).

| bin | scenario | test | notes |
| --- | --- | --- | --- |
| `policy.tick_refills` | sc01 | `test_sc01_corner_tick_refill_credit` | tREFW tick refills credit |
| `prac.pending_rise` | sc02 | `test_sc02_corner_prac_pending_and_ack` | PRAC thresh arms DRFM |
| `handshake.ack_clears` | sc02 | `test_sc02_corner_prac_pending_and_ack` | ack clears pending |
| `defer.credit_exhaust` | sc03 | `test_sc03_corner_credit_exhaust_alert` | no credit left |
| `defer.overflow_seen` | sc03 | `test_sc03_corner_credit_exhaust_alert` | overflow alert |
| `credit.release_with_tick_pulse` | sc04 | `test_sc04_corner_credit_release_path` | release + tick |
| `drfm.decay_via_tick` | sc05 | `test_sc05_corner_decay_defers_overflow` | tick decay path |
| `crt.completed_1000` | sc06 | `test_sc06_crt_thousand_seeds` | CRT seed sweep |
| `crt.pyvsc_dut_lockstep` | sc07 | `test_sc07_pyvsc_constrained_pkg` | pyvsc vs DUT |
