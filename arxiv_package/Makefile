# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
# arXiv preprint build — run from arxiv_package/

TEX      := paper
LATEX    := pdflatex
PYTHON   := python3

FIG_SCRIPTS := figures/score_chart.py \
               figures/arch_diagram.py \
               figures/verification_flow.py

.PHONY: all pdf figures clean

all: pdf

figures:
	@echo "Figures 1--5 are pre-rendered PNGs in figures/"

pdf: $(TEX).tex
	$(LATEX) -interaction=nonstopmode $(TEX).tex
	$(LATEX) -interaction=nonstopmode $(TEX).tex
	@echo "Built $(TEX).pdf"

clean:
	rm -f $(TEX).aux $(TEX).bbl $(TEX).blg $(TEX).log $(TEX).out $(TEX).pdf
	rm -f $(FIG_PDFS)
