# hbm4_phy_shim rtl

Synthesisable leaf: `hbm4_phy_shim.sv`.

Adopts `hbm4_ctrl_dfi_pkg` (H02 freeze). Maps DFI CA/command (+ stub
datapath) into BFM/DPI vocabulary (`bfm_tick_o`, `bfm_cmd_*`, wrdata).
Cocotb / formal arrive in H06-03; E2E smoke in H06-04.
