#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Generate arch_diagram.pdf — 14-module hbm4_ctrl hierarchy (IEEE B/W)."""

import matplotlib

matplotlib.use("Agg")
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

fig, ax = plt.subplots(figsize=(7.5, 5.0))
ax.set_xlim(0, 10)
ax.set_ylim(0, 7)
ax.axis("off")

FONT = 9
TITLE = 11


def box(x, y, w, h, label, sublabel=None, style="module"):
    fc = "white" if style == "module" else "#f0f0f0"
    ec = "black"
    lw = 1.2 if style == "module" else 1.5
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        linewidth=lw,
        edgecolor=ec,
        facecolor=fc,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2 + (0.12 if sublabel else 0), label, ha="center", va="center", fontsize=FONT)
    if sublabel:
        ax.text(x + w / 2, y + h / 2 - 0.22, sublabel, ha="center", va="center", fontsize=7.5, color="#333333")


def arrow(x1, y1, x2, y2):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=10,
            linewidth=1.0,
            color="black",
        )
    )


ax.text(5, 6.7, "OpenHBM hbm4_ctrl — 14 RTL Files (11 modules + 3 packages)", ha="center", fontsize=TITLE, fontweight="bold")

# Host
box(0.3, 5.6, 1.4, 0.7, "Host", "AXI4 master", style="external")
arrow(1.7, 5.95, 2.2, 5.95)

# Top wrapper
box(2.2, 4.9, 7.3, 1.3, "hbm4_ctrl.sv", "NUM_CHANNELS parametric instances", style="top")
arrow(5.85, 4.9, 5.85, 4.55)

# Channel top
box(2.2, 3.55, 7.3, 0.95, "hbm4_ctrl_chan_top.sv", "Per-channel integration wrapper", style="top")

# Datapath column
y0 = 0.55
h = 0.55
gap = 0.12
labels = [
    ("hbm4_ctrl_axi4_slave.sv", "AXI4 slave, FIFOs"),
    ("hbm4_ctrl_scheduler.sv", "DWRR QoS arbiter"),
    ("hbm4_ctrl_bank_fsm.sv", "16 bank FSMs"),
    ("hbm4_ctrl_dfi_bridge.sv", "DFI 5.0 bridge"),
]
x_dp = 2.35
for i, (name, sub) in enumerate(labels):
    y = y0 + i * (h + gap)
    box(x_dp, y, 2.6, h, name.replace("hbm4_ctrl_", ""), sub)
    if i < len(labels) - 1:
        arrow(x_dp + 1.3, y + h, x_dp + 1.3, y + h + gap)

# Support modules
support = [
    ("pwrdn.sv", "PD / SREF"),
    ("trefi_ctrl.sv", "tREFI bands"),
    ("training.sv", "WL / RD train"),
    ("ras.sv", "CE/UE logging"),
    ("pmu.sv", "Activity throttle"),
]
x_sup = 5.35
for i, (name, sub) in enumerate(support):
    y = y0 + i * (h + gap)
    box(x_sup, y, 2.0, h, name, sub)

# Packages
box(7.65, 0.55, 1.7, 2.9, "Packages", "pkg / axi4_pkg / dfi_pkg", style="external")

# PHY boundary
box(2.35, 0.05, 2.6, 0.38, "PHY shim (behavioural)", "Simulation-only boundary", style="external")
arrow(x_dp + 1.3, y0, x_dp + 1.3, 0.43)

ax.text(
    5,
    0.02,
    "ECC (hw/ip/ecc): stub — not connected to datapath in v0.2",
    ha="center",
    fontsize=7.5,
    style="italic",
)

out = Path(__file__).resolve().parent / "arch_diagram.pdf"
plt.savefig(out, format="pdf", bbox_inches="tight")
print(f"Saved {out}")
