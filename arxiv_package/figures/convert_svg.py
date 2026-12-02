#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Convert an SVG figure to PDF for LaTeX inclusion."""

import sys
from pathlib import Path

from svglib.svglib import svg2rlg
from reportlab.graphics import renderPDF

if len(sys.argv) != 3:
    print(f"Usage: {sys.argv[0]} input.svg output.pdf")
    sys.exit(1)

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
drawing = svg2rlg(str(src))
renderPDF.drawToFile(drawing, str(dst))
print(f"Saved {dst}")
