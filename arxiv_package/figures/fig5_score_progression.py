#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Generate fig5_score_progression.png for arXiv package."""

import matplotlib

matplotlib.use("Agg")
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

phases = ["v0.1", "P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10"]
scores = [100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100]
tests = [8, 10, 12, 15, 20, 25, 30, 35, 40, 45, 50]

fig, ax1 = plt.subplots(figsize=(8, 4))
ax2 = ax1.twinx()

x = np.arange(len(phases))

bars = ax1.bar(x, scores, color="#2d7d2d", alpha=0.85, label="nieda-eval score (/100)", zorder=2)
(line,) = ax2.plot(
    x,
    tests,
    "o--",
    color="#1a4fa0",
    linewidth=2,
    markersize=7,
    label="Cumulative cocotb tests",
    zorder=3,
)

ax1.axhline(80, color="#cc3333", linestyle="--", linewidth=1.2, label="Pass threshold (80/100)")

ax1.set_xticks(x)
ax1.set_xticklabels(phases, fontsize=9)
ax1.set_ylim(0, 115)
ax1.set_ylabel("nieda-eval Score", fontsize=10)
ax1.set_xlabel("Implementation Phase", fontsize=10)
ax2.set_ylim(0, 65)
ax2.set_ylabel("Cumulative Test Count", fontsize=10, color="#1a4fa0")
ax2.tick_params(axis="y", labelcolor="#1a4fa0")

for i, (s, t) in enumerate(zip(scores, tests)):
    ax1.text(
        i, s + 2, str(s), ha="center", va="bottom", fontsize=8, fontweight="bold", color="#1a5c1a"
    )
    ax2.text(i, t + 1.5, str(t), ha="center", va="bottom", fontsize=8, color="#1a4fa0")

handles = [
    bars,
    line,
    mpatches.Patch(color="#cc3333", linestyle="--", label="Pass threshold (80/100)"),
]
ax1.legend(handles=handles, loc="lower right", fontsize=8)

plt.title("OpenHBM v0.2 — nieda-eval Score and Test Count by Phase", fontsize=11, fontweight="bold")
plt.tight_layout()

out = Path(__file__).resolve().parent / "fig5_score_progression.png"
plt.savefig(out, dpi=150, bbox_inches="tight")
print(f"Saved {out}")
