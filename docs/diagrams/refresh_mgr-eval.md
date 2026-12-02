# refresh_mgr agent eval feedback summary

Source: `tools/agent_eval/feedback/refresh_mgr/*.md` (6 runs).  
Other IPs: only `refresh_mgr/` exists under `tools/agent_eval/feedback/` (plus `.gitkeep`).

Pass threshold: **80 / 100**. Stages in feedback JSON use weights lint 10, elab 10, sim_pass 20, func_cov 20, formal 25 (mutation not reported in these runs). Diagram `openhbm-architecture.drawio` page 2 uses the pipeline weights lint(10) -> elab(10) -> sim(25) -> cov(20) -> formal(20) -> mutation(15).

## Score timeline

| Run (UTC) | Total | Result |
| --- | ---: | --- |
| 20260511T082200Z | 0.0 | FAIL |
| 20260511T083121Z | 54.1 | FAIL |
| 20260511T084005Z | 52.9 | FAIL |
| 20260511T085613Z | 67.5 | FAIL (best) |
| 20260512T010207Z | 0.0 | FAIL |
| 20260512T010302Z | 0.0 | FAIL (newest) |

---

## Run 1: 20260511T082200Z -- 0.0 / 100

| stage | unit | weight | hard_fail | detail |
| --- | ---: | ---: | :---: | --- |
| lint | 0.00 | 10 | | verible-verilog-lint not on PATH |
| elab | 0.70 | 10 | | Invalid option `--top-module=refresh_mgr` |
| sim_pass | 0.00 | 20 | | no tests reported |
| func_cov | 1.00 | 20 | | 4/4 bins (100%) |
| formal | 0.00 | 25 | **YES** | FAIL `refresh_liveness.sby` |

**Why so low:** Formal liveness hard-fail zeros the total regardless of partial elab/cov credit. Lint and sim also at zero.

---

## Run 2: 20260511T083121Z -- 54.1 / 100

| stage | unit | weight | hard_fail | detail |
| --- | ---: | ---: | :---: | --- |
| lint | 0.00 | 10 | | verible not on PATH |
| elab | 0.10 | 10 | | Missing `sva_lib`, `prim_generic/rtl` paths |
| sim_pass | 0.00 | 20 | | no tests reported |
| func_cov | 1.00 | 20 | | 4/4 bins |
| formal | 1.00 | 25 | | 1/1 sby tasks passed |

**Why:** Environment/path fixes let formal pass; elab still broken; lint/sim still zero.

---

## Run 3: 20260511T084005Z -- 52.9 / 100

| stage | unit | weight | hard_fail | detail |
| --- | ---: | ---: | :---: | --- |
| lint | 0.00 | 10 | | verible not on PATH |
| elab | 0.00 | 10 | | `prac_slot_t` used before declaration (pkg order) |
| sim_pass | 0.00 | 20 | | no tests reported |
| func_cov | 1.00 | 20 | | 4/4 bins |
| formal | 1.00 | 25 | | 1/1 sby tasks passed |

**Why:** RTL typedef ordering broke elab; score dipped vs run 2 despite formal still green.

---

## Run 4: 20260511T085613Z -- 67.5 / 100 (peak)

| stage | unit | weight | hard_fail | detail |
| --- | ---: | ---: | :---: | --- |
| lint | 0.24 | 10 | | Verible config flag + style violations |
| elab | 1.00 | 10 | | clean |
| sim_pass | 0.00 | 20 | | no tests reported |
| func_cov | 1.00 | 20 | | 4/4 bins |
| formal | 1.00 | 25 | | 1/1 sby tasks passed |

**Why:** Elab and formal both clean; blocked below 80 by lint (~2.4 pts), sim (0 pts), and style noise in `refresh_mgr.sv`.

---

## Run 5: 20260512T010207Z -- 0.0 / 100

| stage | unit | weight | hard_fail | detail |
| --- | ---: | ---: | :---: | --- |
| lint | 0.24 | 10 | | config + style (same class as run 4) |
| elab | 1.00 | 10 | | clean |
| sim_pass | 0.00 | 20 | | no tests reported |
| func_cov | 1.00 | 20 | | 4/4 bins |
| formal | 0.00 | 25 | **YES** | FAIL `refresh_liveness.sby` |

**Why:** Formal hard-fail again collapses total to 0 even though elab/cov look good.

---

## Run 6: 20260512T010302Z -- 0.0 / 100 (newest)

| stage | unit | weight | hard_fail | detail |
| --- | ---: | ---: | :---: | --- |
| lint | 0.24 | 10 | | Unable to parse config: invalid flag `package-filename-suffix`; line-length; many `always-ff-non-blocking` style hits |
| elab | 1.00 | 10 | | clean |
| sim_pass | 0.00 | 20 | | no tests reported |
| func_cov | 1.00 | 20 | | 4/4 bins (100%) |
| formal | 0.00 | 25 | **YES** | 0/1 sby tasks; FAIL `refresh_liveness.sby` (rc=1) |

### Why newest is 0 / 100 (plain English)

1. **Formal hard fail (primary):** `refresh_liveness.sby` failed. Policy treats failing `*_liveness.sby` (or bijection) as **HARD FAIL**, which forces **total score 0** and blocks merge even if other stages contribute points. Run 4 had the same lint/sim gaps but formal passed (67.5); runs 5-6 regressed formal.

2. **Simulation never ran:** Every run reports `sim_pass` unit 0.00 with "no tests reported" -- no Cocotb/Verilator results wired through `dv/Makefile` / `COCOTB_RESULTS_FILE`, so the sim stage never awards points.

3. **Lint stuck at 0.24:** Verible runs but the lint config is incompatible (`package-filename-suffix` unknown), and RTL still violates style (line 76 >100 chars; locals in `always_ff` should use blocking assignments per project rules). That caps lint at ~24% of its 10-point weight.

**Net:** Newest run looks "half green" on elab (1.0) and functional coverage (1.0), but **formal liveness failure zeroes the headline score**, and **sim + lint** remain unresolved carryovers from all six runs.

## Recommended fix order (from feedback themes)

1. Debug `fpv/refresh_liveness.sby` trace (`fpv/refresh_liveness_check/engine_*/trace.vcd`); strengthen `fpv/abs_*.sv` before DUT assumes.
2. Add directed DV tests and ensure eval picks up `COCOTB_RESULTS_FILE`.
3. Fix Verible config for installed OSS CAD Suite version; clean `always_ff` assignment style and line length in `refresh_mgr.sv`.
