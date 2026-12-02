# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
#
# lpu_mesh DV Makefile (TICKET-H10-04).
#
# Prefer Docker openhbm-sim:local for Verilator/cocotb. Bare Windows without
# GNU make / Verilator: use the pytest recipe in README.md (structural +
# directed mesh->Port-1 model; honest residual).

SIM ?= verilator
TOPLEVEL_LANG ?= verilog
TOPLEVEL = lpu_mesh_top
MODULE   = test_lpu_mesh

export PYTHONPATH := $(CURDIR)/tests:$(CURDIR)/env$(if $(PYTHONPATH),:$(PYTHONPATH),)

VERILOG_SOURCES = \
  $(PWD)/../../hbm4_ctrl/rtl/hbm4_ctrl_pkg.sv \
  $(PWD)/../rtl/lpu_stub_master.sv \
  $(PWD)/../rtl/lpu_mesh_top.sv

COMPILE_ARGS += -Wno-fatal
EXTRA_ARGS += -Wno-fatal

CUSTOM_COMPILE_DEPS += $(CURDIR)/Makefile

# Directed pytest (no Verilator) -- stranger-runnable on bare hosts.
.PHONY: pytest-directed
pytest-directed:
	python -m pytest $(CURDIR)/tests/ -q -k sc

include $(shell cocotb-config --makefiles)/Makefile.sim
