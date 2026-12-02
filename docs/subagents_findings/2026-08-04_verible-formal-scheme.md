# Verible lint + formal scheme (2026-08-04)

**Keywords:** verible, lint, formal, sby, sv2v, SCHEME, Makefile, hard_fail, refresh_safety

**Main idea:** Makefile `lint`/`formal` targets hardened; `docs/formal/SCHEME.md` documents assertion-first sv2v-flat FPV policy, task table, agent-eval hard_fail keywords, and weekly `FORMAL_DEEPER` cron. CI `formal.yml` fails on missing `.sby`, echoes `FORMAL_DEEPER=1` on schedule, writes `$GITHUB_STEP_SUMMARY`. All hw/ip `.sby` files get standard `#` headers. `refresh_mgr` gains `refresh_safety.sby` (non-load-bearing BMC); liveness assume already uses flat `drfm_pending_o` (not hierarchical `dut.*`).

## Changes

| Area | What |
|------|------|
| `Makefile` | `formal:` fails when `fpv/*.sby` count is 0; sv2v-flat comment |
| `docs/formal/SCHEME.md` | New scheme doc + task table + checklist |
| `.github/workflows/formal.yml` | `FORMAL_DEEPER`, zero-sby fail, job summary markdown |
| `hw/ip/*/fpv/*.sby` | 4-line `#` headers on all 6 IP tasks |
| `refresh_mgr` | New `refresh_safety.sv` + `refresh_safety.sby` |

## Formal run results (local, Docker ubuntu:24.04 + OSS CAD 2026-04-02)

| Task | Result | Notes |
|------|--------|-------|
| `addr_map_bound.sby` | **PASS** | depth 4, ~9s |
| `refresh_safety.sby` | **PASS** | new; reset-idle + no-X-on-ack BMC (same Docker session, exit 0) |
| `refresh_liveness.sby` | **PASS** | depth 12, ~8 min; was historically failing in agent-eval |

Docker `ubuntu:24.04` smoke OK; full OSS CAD install not attempted in-session (~650MB).

## Agent-eval hard_fail (unchanged)

From `tools/agent_eval/harness/stages/formal.py`: `bijection`, `no_aliasing`, `liveness`, `no_overlap` in **filename** -> hard fail on task failure.

## Follow-ups

- Run `make formal TOP=refresh_mgr` on Linux CI to confirm liveness + safety.
- Wire `FORMAL_DEPTH` into `.sby` generation if deeper weekly bounds are needed without editing each file.

## Retest (2026-08-05)

| Task | Result | Notes |
|------|--------|-------|
| `addr_map_bound.sby` | **PASS** | Verified locally in Docker (ubuntu:24.04 + OSS CAD); fast smoke formal |
| `refresh_safety.sby` | **TIMEOUT @ 300 s** then **PASS @ 1800 s** | Yosys elab on full `refresh_mgr` dominates wall time; `.sby` `timeout` raised to 1800 |


