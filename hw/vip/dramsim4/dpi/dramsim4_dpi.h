// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// C ABI for the DRAMsim4 behavioural BFM (shared-lib / DPI-C).
// Names match hw/vip/dramsim4/python/dramsim4_dpi.py.
// No phy_shim. DFI wire names stay in hbm4_ctrl_dfi_pkg (H02).

#ifndef DRAMSIM4_DPI_H_
#define DRAMSIM4_DPI_H_

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#if defined(_WIN32) || defined(__CYGWIN__)
#if defined(DRAMSIM4_DPI_BUILD)
#define DRAMSIM4_API __declspec(dllexport)
#else
#define DRAMSIM4_API __declspec(dllimport)
#endif
#else
#define DRAMSIM4_API __attribute__((visibility("default")))
#endif

// Return 0 on success, non-zero on failure.
DRAMSIM4_API int dramsim4_init(const char* config_path);

DRAMSIM4_API void dramsim4_shutdown(void);

// Advance one DRAM clock (tCK).
DRAMSIM4_API void dramsim4_tick(void);

// Command surface (channel / pseudo-channel / bank-group / bank).
DRAMSIM4_API void dramsim4_cmd_act(int ch, int pch, int bg, int ba,
                                   int row);
DRAMSIM4_API void dramsim4_cmd_pre(int ch, int pch, int bg, int ba);
DRAMSIM4_API void dramsim4_cmd_rd(int ch, int pch, int bg, int ba, int col);
DRAMSIM4_API void dramsim4_cmd_wr(int ch, int pch, int bg, int ba, int col);

// Pop one ready read for (ch, pch). Returns 1 and fills outs if ready, else 0.
DRAMSIM4_API int dramsim4_poll_read(int ch, int pch, int* out_bg, int* out_ba,
                                    int* out_col, int* out_row);

// 1 if MemorySystem from third_party/dramsim3_ref is live; 0 if cmd-only path.
DRAMSIM4_API int dramsim4_using_dramsim3(void);

// Current cycle counter (post-tick).
DRAMSIM4_API uint64_t dramsim4_cycle(void);

#ifdef __cplusplus
}
#endif

#endif  // DRAMSIM4_DPI_H_
