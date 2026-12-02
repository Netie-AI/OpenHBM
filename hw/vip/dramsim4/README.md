# `hw/vip/dramsim4` -- behavioural HBM4 BFM (DRAMsim3 fork)

This is the project's most strategically important VIP. It is a fork of
[DRAMsim3](https://github.com/umd-memsys/DRAMsim3) (MIT license), patched
with HBM4 timing parameters and exposed to cocotb via DPI.

The HBM4 timing parameter set is **derived clean-room** from the
publicly-available JEDEC JESD270-4A registration PDF (which is itself
not redistributable). See
[`docs/spec/hbm4_timing.adoc`](../../../docs/spec/hbm4_timing.adoc) for
the bounds we use. Ini values are engineering bounds (many rows stay
`[SEE-SPEC]` in the adoc); do not treat them as JEDEC exacts.

## Status

Vendored DRAMsim3 tree is present at `third_party/dramsim3_ref/` (MIT;
pin in `hw/vendor/dramsim3_ref.lock.hjson`). Refresh with
`python util/vendor.py --refresh dramsim3_ref`.

Concretely shipped today:

- `third_party/dramsim3_ref/` -- upstream DRAMsim3 sources at the locked SHA.
- `cfg/hbm4_8gbps.ini` -- DRAMsim3-compatible HBM4 config; timing keys bound
  to `docs/spec/hbm4_timing.adoc` via `scripts/patch_dramsim3_for_hbm4.py`
  (apply / `--check`) and linted by `util/lint/check_dramsim4_timing_bind.py`.
- `dpi/dramsim4_dpi.cc` (+ `dramsim4_dpi.h`, `dpi/Makefile`, `dpi/README.md`)
  -- C ABI wrapping vendored `MemorySystem`; surface lint
  `util/lint/check_dramsim4_dpi_surface.py`. Build the shared lib with
  `make -C hw/vip/dramsim4/dpi` when a host C++ toolchain is present.
- `python/dramsim4_dpi.py` -- ctypes path into that shared lib when built;
  labeled **stub fallback** only if load fails (stub is not the DPI BFM).

Shipped for H05-04 (directed smoke):

- `hw/ip/hbm4_ctrl/dv/tests/test_dramsim4_dpi_smoke.py` -- `test_sc40_dramsim4_dpi_tick`
  drives tick + ACT/RD through the ctypes DPI bridge when `libdramsim4_dpi` is
  built; if the shared lib is absent (no host C++ toolchain), the node
  `pytest.skip`s with an explicit TICKET-H05-04 residual (not stub-as-pass).
  Surface files are asserted first so the module is non-vacuous.

Epic Mode B gate (H05-05):

- `util/lint/check_dramsim4_ready.py` -- orchestrates vendor lock + tree,
  timing-bind, DPI-surface, sc40 smoke file, and README honesty; wired into
  `make lint-docs`. Does not require the shared lib to link on the host
  (same residual as H05-03/04 / H02-04).

Out of scope for EPIC-H05: any full JESD270-4A compliance claim.

EPIC-H06 phy_shim bridge (directed smoke shipped under H06-04):

- `hw/ip/hbm4_phy_shim/` -- leaf DFI boundary IP (H06-01..03 RTL + decode
  pytest + coverplan + formal BMC).
- `hw/ip/hbm4_phy_shim/dv/tests/test_sc10_ctrl_shim_dramsim4_bridge.py` --
  ctrl DFI CA vocabulary -> phy_shim decode -> DRAMsim4 DPI tick/ACT/RD
  when `libdramsim4_dpi` loads; honest `pytest.skip` with TICKET-H06-04
  residual if the shared lib is absent (same host pattern as H05-04).
  Does **not** wire addr_map/ecc/refresh_mgr (H07) and does **not** claim
  stub fallback == DPI.
- H05-04 `test_sc40_dramsim4_dpi_tick` no longer asserts phy_shim absence
  (anti-presence retired when the shim tree landed).

## Plan-of-record

1. `util/vendor.py --refresh dramsim3_ref` pulls upstream into
   `third_party/dramsim3_ref/` -- **done** (H05-01).
2. `scripts/patch_dramsim3_for_hbm4.py` stages / verifies the HBM4 timing
   bind into `hw/vip/dramsim4/cfg/hbm4_8gbps.ini` (default = apply;
   `--check` = drift gate). Lint:
   `python util/lint/check_dramsim4_timing_bind.py` -- **done** (H05-02).
   YAGNI: no full DRAMsim3 tree fork under `src/` yet; config surface only.
3. `hw/vip/dramsim4/dpi/dramsim4_dpi.cc` wraps the simulator in a C ABI /
   DPI-C shared-lib surface (`dramsim4_init` / `tick` / `cmd_*`); Python
   loads it via ctypes when built -- **done** (H05-03). Lint:
   `python util/lint/check_dramsim4_dpi_surface.py`.
4. cocotb / pytest-importable smoke against `hbm4_ctrl` DV connects through
   that DPI -- **done** (H05-04; shared-lib load may residual-skip on hosts
   without a C++ linker, same honesty pattern as H02-04 `make sim`).
5. Epic Mode B surface
   `python util/lint/check_dramsim4_ready.py` (+ `lint-docs`) -- **done**
   (H05-05).

This is the project's single highest-value upstream contribution per
`Plan.md` s3 Phase 1, because no open JESD270-4 BFM exists.
