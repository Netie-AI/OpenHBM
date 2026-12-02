#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Generate score_chart.pdf — nieda-eval phase scores for arXiv preprint."""

import matplotlib

matplotlib.use("Agg")
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

# Verified from arxiv_package/tables/table1_phase_summary.tex and eval_output.txt
phases = ["v0.1", "P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10"]
scores = [100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100]
tests = [8, 10, 12, 15, 20, 25, 30, 35, 40, 45, 50]

fig, ax1 = plt.subplots(figsize=(7.5, 3.5))
ax2 = ax1.twinx()

x = np.arange(len(phases))
bars = ax1.bar(
    x,
    scores,
    color="#2d7d2d",
    alpha=0.9,
    edgecolor="#1a5c1a",
    linewidth=0.6,
    label="nieda-eval score (/100)",
    zorder=2,
)
(line,) = ax2.plot(
    x,
    tests,
    "o--",
    color="#1a4fa0",
    linewidth=1.8,
    markersize=6,
    label="Cumulative cocotb tests",
    zorder=3,
)

ax1.axhline(80, color="#cc3333", linestyle="--", linewidth=1.0, label="Pass threshold (80/100)")

ax1.set_xticks(x)
ax1.set_xticklabels(phases, fontsize=9)
ax1.set_ylim(0, 115)
ax1.set_ylabel("nieda-eval Score", fontsize=10)
ax1.set_xlabel("Implementation Phase", fontsize=10)
ax2.set_ylim(0, 60)
ax2.set_ylabel("Cumulative Test Count", fontsize=10, color="#1a4fa0")
ax2.tick_params(axis="y", labelcolor="#1a4fa0")

for i, (s, t) in enumerate(zip(scores, tests)):
    ax1.text(i, s + 2, str(s), ha="center", va="bottom", fontsize=7.5, fontweight="bold")
    ax2.text(i, t + 1.2, str(t), ha="center", va="bottom", fontsize=7.5, color="#1a4fa0")

handles = [
    bars,
    line,
    mpatches.Patch(facecolor="none", edgecolor="#cc3333", linestyle="--", label="Threshold 80"),
]
ax1.legend(handles=handles, loc="lower right", fontsize=8, framealpha=0.9)

plt.title(
    "OpenHBM v0.2 — Phase-Gated Development Scores",
    fontsize=10.5,
    fontweight="bold",
)
plt.tight_layout()

out = Path(__file__).resolve().parent / "score_chart.pdf"
plt.savefig(out, format="pdf", bbox_inches="tight")
print(f"Saved {out}")
