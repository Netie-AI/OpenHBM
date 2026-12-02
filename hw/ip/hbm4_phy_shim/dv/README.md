# hbm4_phy_shim dv

Directed decode: `tests/test_hbm4_phy_shim_decode.py` (pytest, no sim).
RTL lockstep: `tests/test_hbm4_phy_shim.py` (cocotb + Verilator).
Bridge smoke: `tests/test_sc10_ctrl_shim_dramsim4_bridge.py` (ctrl DFI ->
shim decode -> DRAMsim4 DPI; skip if shared lib missing).
Coverplan: `coverplan.txt`. Makefile: `make sim` from this directory.

Residual: hosts without Verilator/GNU make run pytest decode + sc10 surface
asserts; DPI pass needs `libdramsim4_dpi` (H05-04 / H06-04 honesty).
