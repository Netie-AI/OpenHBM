#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Generate verification_flow.pdf — three-layer verification methodology."""

import matplotlib

matplotlib.use("Agg")
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

fig, ax = plt.subplots(figsize=(7.5, 4.5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")

FONT = 9


def rbox(x, y, w, h, title, lines, fill="white"):
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.1",
        linewidth=1.2,
        edgecolor="black",
        facecolor=fill,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h - 0.28, title, ha="center", va="top", fontsize=FONT, fontweight="bold")
    for i, line in enumerate(lines):
        ax.text(x + 0.15, y + h - 0.55 - i * 0.28, f"• {line}", ha="left", va="top", fontsize=7.8)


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


ax.text(5, 5.75, "OpenHBM Three-Layer Verification Stack", ha="center", fontsize=11, fontweight="bold")

# Layer 1 — dynamic
rbox(
    0.4,
    3.6,
    2.8,
    1.7,
    "Layer 1: Dynamic (cocotb)",
    [
        "Verilator backend",
        "Python golden reference",
        "50 directed + random tests",
        "Protocol cross-check vs RTL",
    ],
    fill="#f7f7f7",
)

# Layer 2 — formal
rbox(
    3.6,
    3.6,
    2.8,
    1.7,
    "Layer 2: Formal (SymbiYosys)",
    [
        "sv2v-flattened RTL",
        "BMC depth 24, bitwuzla",
        "30 SVA properties proved",
        "DFI / QoS / PMU invariants",
    ],
    fill="#f7f7f7",
)

# Layer 3 — silicon path
rbox(
    6.8,
    3.6,
    2.8,
    1.7,
    "Layer 3: ASIC PD (CI)",
    [
        "SiliconCompiler flows",
        "SKY130 + IHP SG13G2",
        "Weekly GitHub Actions",
        "PPA: pending artifact coll.",
    ],
    fill="#f7f7f7",
)

# DUT center
rbox(
    3.3,
    1.55,
    3.4,
    1.5,
    "DUT: hbm4_ctrl RTL",
    [
        "14 SystemVerilog files",
        "2,654 source lines",
        "Apache-2.0, lint-clean",
    ],
)

arrow(1.8, 3.6, 4.2, 3.05)
arrow(5.0, 3.6, 5.0, 3.05)
arrow(8.2, 3.6, 5.8, 3.05)

# Harness gate
rbox(
    2.0,
    0.15,
    6.0,
    1.1,
    "nieda-eval harness (quantitative gate)",
    [
        "Weighted score 0–100: lint, elab, sim, coverage, formal",
        "Pass threshold 80/100; v0.2 release score 100/100",
        "Phase-gated development: v0.1 → P10 before merge",
    ],
    fill="#efefef",
)

arrow(5.0, 1.55, 5.0, 1.25)

out = Path(__file__).resolve().parent / "verification_flow.pdf"
plt.savefig(out, format="pdf", bbox_inches="tight")
print(f"Saved {out}")
