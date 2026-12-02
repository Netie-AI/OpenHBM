# hbm4_phy_shim fpv

BMC: `hbm4_phy_shim_reset_idle.sby` (sv2v-flat, no `import` in wrapper).
Invariant: reset holds BFM idle/NOP; ACT CA -> DFI_ACT one cycle later.

```bash
# WSL / Linux with oss-cad-suite
source ~/oss-cad-suite/environment
sby -f hw/ip/hbm4_phy_shim/fpv/hbm4_phy_shim_reset_idle.sby
```

Windows native: use WSL (SCHEME.md). H06-05 may wire formal matrix.
