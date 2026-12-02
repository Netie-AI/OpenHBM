# OpenHBM arXiv Package — v0.2.0

This folder contains the arXiv preprint source, verified metrics, and reproduction
artifacts for OpenHBM v0.2. All verification outputs were captured live on
**2026-05-26** from branch `feat/hbm4-ctrl-v0.2-pmu` at commit `bc95d62`.

## Preprint Build

```bash
# Figures (requires matplotlib)
python figures/score_chart.py
python figures/arch_diagram.py
python figures/verification_flow.py

# PDF (requires TeX Live: pdflatex + booktabs)
make pdf
```

Outputs: `paper.pdf`, `figures/score_chart.pdf`, `figures/arch_diagram.pdf`,
`figures/verification_flow.pdf`.

## Folder Structure

```text
arxiv_package/
├── paper.tex                 ← IEEE two-column preprint (≤8 pages target)
├── references.bib            ← APA BibTeX (verified entries)
├── Makefile                  ← make pdf → pdflatex ×2
├── README.md
│
├── knowledge/
│   └── 00_verified_facts.md  ← single source of truth (no invented metrics)
│
├── rtl/                      ← 14 RTL .sv files (2,654 lines)
├── verification/             ← cocotb + formal wrapper
├── eval_results/             ← harness + sim + formal logs
│
├── figures/
│   ├── score_chart.py / .pdf
│   ├── arch_diagram.py / .pdf
│   ├── verification_flow.py / .pdf
│   └── fig1–fig5 SVG placeholders (Gemini illustration)
│
└── tables/
    ├── table1_phase_summary.tex
    ├── table2_toolchain.tex
    └── table3_modules.tex
```

## Verified Metrics (use these only)

| Metric | Value | Source |
|--------|------:|--------|
| RTL files | 14 (11 modules + 3 pkg) | `rtl/` |
| RTL source lines | **2,654** | `wc -l rtl/*.sv` |
| sv2v flattened | 2,644 | `eval_results/hbm4_ctrl_flat.v` |
| cocotb tests | 50/50 PASS | `eval_results/sim_results.txt` |
| Formal SVA | 30 proved (BMC d=24) | `verification/hbm4_ctrl_wrapper.sv` |
| nieda-eval | 100.0/100 (threshold 80) | `eval_results/eval_output.txt` |
| SKY130 / IHP PPA | **Pending** | no `sc_summary.json` in repo |

## Hard Constraints (enforced in paper.tex)

- HBM4 standard: **JESD270-4** (not JESD238)
- ECC chipkill: **stub only** — not wired to datapath
- PHY: **behavioural simulation model** — not silicon-proven
- ASAP7: synthesis comparison only — **not a fab target**
- No hallucinated benchmark numbers

## arXiv Submission

1. Build `paper.pdf` with `make pdf`.
2. Upload to **arXiv cs.AR** (Hardware Architecture).
3. Wait for arXiv DOI (~1–2 weeks) before grant applications.

## Reproduce Verification

```bash
source ~/oss-cad-suite/environment
PATH=~/OpenHBM/.venv/bin:~/oss-cad-suite/bin:/usr/bin:/bin:$PATH \
  python3 -m tools.agent_eval.harness.run --ip hbm4_ctrl --no-mutation
make -C hw/ip/hbm4_ctrl/dv
sby -f hw/ip/hbm4_ctrl/fpv/hbm4_ctrl_liveness.sby
```

## Gemini Architectural Illustration (optional)

After running the `.py` figure scripts, use the prompt in the main project chat
to generate `figures/fig1_toplevel_block.svg` as a publication-quality vector
(host AXI4 → controller → DFI → HBM stack + verification CI layer).
