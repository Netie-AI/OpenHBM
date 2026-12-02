# DRAMsim4 DPI / shared-library surface

C ABI header: `dramsim4_dpi.h`. Implementation: `dramsim4_dpi.cc`.
Build recipe: `Makefile` (links vendored `third_party/dramsim3_ref`).

No `hw/ip/hbm4_phy_shim/`. DFI names stay in `hbm4_ctrl_dfi_pkg` (H02).

## Export list (DPI-C / ctypes)

| Symbol | Role |
|--------|------|
| `dramsim4_init(const char* config_path)` | Load VIP ini (`cfg/hbm4_8gbps.ini`), stage DRAMsim3-loadable copy, construct `MemorySystem` |
| `dramsim4_shutdown()` | Tear down |
| `dramsim4_tick()` | One DRAM clock / `ClockTick` |
| `dramsim4_cmd_act(ch, pch, bg, ba, row)` | Activate |
| `dramsim4_cmd_pre(ch, pch, bg, ba)` | Precharge |
| `dramsim4_cmd_rd(ch, pch, bg, ba, col)` | Read (+ `AddTransaction`) |
| `dramsim4_cmd_wr(ch, pch, bg, ba, col)` | Write (+ `AddTransaction`) |
| `dramsim4_poll_read(...)` | Pop CL-ready read metadata |
| `dramsim4_using_dramsim3()` | 1 when MemorySystem is live |
| `dramsim4_cycle()` | BFM cycle counter |

`pch` maps to DRAMsim3 rank. Staging remaps `protocol=HBM4` -> `HBM2` and
VIP timing aliases (`tCCDS` -> `tCCD_S`, ...) so stock DRAMsim3 can load.

## Build

```bash
make -C hw/vip/dramsim4/dpi
```

Output: `hw/vip/dramsim4/dpi/build/libdramsim4_dpi.so` (or `.dylib` / `.dll`).

Host without a C++ linker: sources + this export list still satisfy the
surface checker; load/tick smoke is an honest residual until the toolchain
is present (see `util/lint/check_dramsim4_dpi_surface.py`).

## Python

`hw/vip/dramsim4/python/dramsim4_dpi.py` loads the shared lib via ctypes when
present; otherwise uses a clearly labeled **stub fallback** (not claimed as
DPI).
