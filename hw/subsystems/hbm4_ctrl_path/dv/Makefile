# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
#
# Cocotb runner for hbm4_ctrl_path cross-IP smoke (TICKET-H07-04).
# Phase-1 E2E recipe target: e2e-phase1 (TICKET-H08-01).
#
# Prefer Docker:
#   docker run --rm -v "$PWD":/work -w /work openhbm-sim:local \
#     make -C hw/subsystems/hbm4_ctrl_path/dv
#   docker run --rm -v "$PWD":/work -w /work openhbm-sim:local \
#     make -C hw/subsystems/hbm4_ctrl_path/dv e2e-phase1
#
# Bare Windows without Verilator/GNU make: skip this Makefile; run
#   python -m pytest hw/subsystems/hbm4_ctrl_path/dv/tests/test_hbm4_ctrl_path_cross_ip.py -q
#   python hw/subsystems/hbm4_ctrl_path/dv/check_anti_stub.py
# and the H08-01 python coverplan structural one-liner in README.md.
# Treat full Verilator / DPI as an honest host residual (H05/H06/H08).

SIM ?= verilator
TOPLEVEL_LANG ?= verilog
TOPLEVEL = hbm4_ctrl_path
MODULE   = test_hbm4_ctrl_path_sim

PRAC_THRESH ?= 4
export PRAC_THRESH

REPO_ROOT := $(abspath $(CURDIR)/../../../..)
export PYTHONPATH := $(CURDIR)/tests$(if $(PYTHONPATH),:$(PYTHONPATH),)
export COCOTB_RESULTS_FILE := $(CURDIR)/results.xml

# Leaf RTL + tREFI helper + subsystem top.
VERILOG_SOURCES = \
  $(REPO_ROOT)/hw/ip/addr_map/rtl/addr_map_pkg.sv \
  $(REPO_ROOT)/hw/ip/addr_map/rtl/addr_map_xor.sv \
  $(REPO_ROOT)/hw/ip/addr_map/rtl/addr_map_region_table.sv \
  $(REPO_ROOT)/hw/ip/addr_map/rtl/addr_map_reg_top.sv \
  $(REPO_ROOT)/hw/ip/addr_map/rtl/addr_map.sv \
  $(REPO_ROOT)/hw/ip/ecc/rtl/ecc_pkg.sv \
  $(REPO_ROOT)/hw/ip/ecc/rtl/ecc_encode.sv \
  $(REPO_ROOT)/hw/ip/ecc/rtl/ecc_decode.sv \
  $(REPO_ROOT)/hw/ip/ecc/rtl/ecc.sv \
  $(REPO_ROOT)/hw/ip/refresh_mgr/rtl/refresh_mgr_pkg.sv \
  $(REPO_ROOT)/hw/ip/refresh_mgr/rtl/refresh_mgr.sv \
  $(REPO_ROOT)/hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_pkg.sv \
  $(REPO_ROOT)/hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_trefi_ctrl.sv \
  $(REPO_ROOT)/hw/subsystems/hbm4_ctrl_path/rtl/hbm4_ctrl_path.sv

COMPILE_ARGS += -Wno-fatal
EXTRA_ARGS += -Wno-fatal -I$(REPO_ROOT)/hw/ip/ecc/rtl

# Top-level PracThresh feeds u_refresh_mgr (see hbm4_ctrl_path.sv).
ifeq ($(SIM),verilator)
EXTRA_ARGS += -GPracThresh=$(PRAC_THRESH)
endif

CUSTOM_COMPILE_DEPS += $(CURDIR)/Makefile

# H08-01/02: Phase-1 E2E coverplan + directed _scNN_ scenarios.
# DPI bins may skip with H08-02 residual when libdramsim4_dpi is absent.
.PHONY: e2e-phase1
e2e-phase1:
	@echo "[e2e-phase1] H08-02 directed E2E scNN (coverplan + wired leafs + phy_shim + DRAMsim4)"
	@echo "[e2e-phase1] path: hbm4_ctrl_path (wired leafs) + hbm4_phy_shim + DRAMsim4 DPI"
	@echo "[e2e-phase1] coverplan: $(CURDIR)/coverplan_e2e.txt"
	@echo "[e2e-phase1] Docker stranger recipe:"
	@echo "  docker run --rm -v \"\$$PWD\":/work -w /work openhbm-sim:local make e2e-phase1"
	@test -f $(CURDIR)/coverplan_e2e.txt || (echo "[e2e-phase1] FAIL: missing coverplan_e2e.txt"; exit 1)
	@grep -qiE 'phy_shim|hbm4_phy_shim' $(CURDIR)/coverplan_e2e.txt \
	  || (echo "[e2e-phase1] FAIL: coverplan must name phy_shim"; exit 1)
	@grep -qi 'dramsim' $(CURDIR)/coverplan_e2e.txt \
	  || (echo "[e2e-phase1] FAIL: coverplan must name DRAMsim4"; exit 1)
	@echo "[e2e-phase1] scenario IDs:"
	@grep -E '^ctrl_path_e2e\.sc' $(CURDIR)/coverplan_e2e.txt || true
	@echo "[e2e-phase1] running directed E2E pytest (H08-02)..."
	cd $(REPO_ROOT) && python -m pytest \
	  hw/subsystems/hbm4_ctrl_path/dv/tests/test_sc20_ctrl_path_e2e.py -q
	@echo "[e2e-phase1] OK (E2E scNN surface exercised; DPI may residual-skip)"
	@echo "[e2e-phase1] residual: no JEDEC compliance claim; prefer Docker for DPI green"

include $(shell cocotb-config --makefiles)/Makefile.sim