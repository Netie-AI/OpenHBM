SIM ?= verilator
TOPLEVEL_LANG ?= verilog
TOPLEVEL = hbm4_phy_shim
MODULE   = test_hbm4_phy_shim

export PYTHONPATH := $(CURDIR)/tests:$(CURDIR)/env$(if $(PYTHONPATH),:$(PYTHONPATH),)

VERILOG_SOURCES = \
  $(PWD)/../../hbm4_ctrl/rtl/hbm4_ctrl_dfi_pkg.sv \
  $(PWD)/../rtl/hbm4_phy_shim.sv

COMPILE_ARGS += -Wno-fatal
EXTRA_ARGS += -Wno-fatal

CUSTOM_COMPILE_DEPS += $(CURDIR)/Makefile

include $(shell cocotb-config --makefiles)/Makefile.sim
