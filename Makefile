# Netie Open HBM -- top-level Makefile
# This is a thin orchestrator. Real work lives in:
#   - hw/ip/<ip>/dv/Makefile         (cocotb sims)
#   - hw/ip/<ip>/fpv/<ip>.sby        (formal proofs)
#   - pd/sc_flows/<target>.py        (SiliconCompiler flows)
#   - tools/agent_eval/harness/run.py (agent eval harness)
#
# Run `make help` to see the surface area.

# Prefer repo venv Python (has rich, cocotb, etc.); never use system pip on PATH.
PY              ?= $(firstword $(wildcard .venv/bin/python3) $(wildcard .venv/bin/python) python3)
UV              ?= uv
VERILATOR       ?= verilator
YOSYS           ?= yosys
SBY             ?= sby
VERIBLE_LINT    ?= verible-verilog-lint
COCOTB_MAKE     ?= make
SC              ?= sc

ALL_RTL := $(shell find hw/ip hw/subsystems hw/top hw/formal hw/vip -name '*.sv' 2>/dev/null)

.PHONY: help install lint lint-docs synth-check sim formal pd agent-eval smoke clean e2e-phase1

help:
	@echo "Netie Open HBM make targets:"
	@echo ""
	@echo "  install                       -- install Python deps via uv"
	@echo "  lint                          -- docs lint + verible over hw/"
	@echo "  lint-docs                     -- timing freeze + compliance-claim checks"
	@echo "  synth-check                   -- yosys hierarchy -check on every IP"
	@echo "  sim       TOP=<ip>            -- cocotb regression (Verilator) for one IP"
	@echo "  sim-all                       -- cocotb regression for every IP"
	@echo "  formal    TOP=<ip>            -- SymbiYosys BMC + PROVE for one IP"
	@echo "  pd        FLOW=<target> TOP=<ip>"
	@echo "                                -- SiliconCompiler flow (sky130, ihp130, asap7,"
	@echo "                                   freepdk45, ieda_sky130) for one IP"
	@echo "  agent-eval PROMPT=<path>      -- run the AI-agent eval harness"
	@echo "  e2e-phase1                    -- Phase-1 E2E scNN (H08-02; DPI may residual-skip)"
	@echo "  smoke                         -- minimum-effort end-to-end sanity"
	@echo "  clean                         -- remove build artefacts"
	@echo ""
	@echo "Examples:"
	@echo "  make sim TOP=addr_map"
	@echo "  make formal TOP=addr_map"
	@echo "  make pd FLOW=asap7 TOP=addr_map"
	@echo "  make agent-eval PROMPT=docs/agent-prompts/addr_map.md"
	@echo "  make e2e-phase1"
	@echo "  docker run --rm -v \"\$$PWD\":/work -w /work openhbm-sim:local make e2e-phase1"

install:
	$(UV) sync

lint-docs:
	@echo "[lint-docs] timing freeze"
	@$(PY) util/lint/check_timing_freeze.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] compliance claims"
	@$(PY) util/lint/check_compliance_claims.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] cycle stub labels"
	@$(PY) util/lint/check_cycle_stub_labels.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H02 contract freeze (AXI + DFI + stub RFC)"
	@$(PY) util/lint/check_contract_freeze.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H09 dual-AXI / LPU Port-1 contract + F8 overwrite ban"
	@$(PY) util/lint/check_dual_axi_contract.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H03 verify co-location (CLAUDE / preamble / contract)"
	@$(PY) util/lint/check_verify_colocation.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H03 scenario IDs in cocotb tests"
	@$(PY) util/lint/check_scenario_ids.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H04 IP doc skeleton (ports + cycle + diagram)"
	@$(PY) util/lint/check_ip_doc_skeleton.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H04 IP diagram links (docs/diagrams/*.mmd)"
	@$(PY) util/lint/check_ip_diagrams.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H04/H08 coverplan traceback (leaf IPs + Phase-1 E2E)"
	@$(PY) util/lint/check_coverplan_traceback.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H05 dramsim4 ready (vendor + timing + DPI + smoke)"
	@$(PY) util/lint/check_dramsim4_ready.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H06 phy_shim ready (RTL + H02 + coverplan + fpv + smoke)"
	@$(PY) util/lint/check_phy_shim_ready.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H07 leaf-wire ready (ctrl_path + three leafs + anti-stub)"
	@$(PY) util/lint/check_leaf_wire_ready.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H08 Phase-1 E2E ready (coverplan + scNN + traceback + compliance)"
	@$(PY) util/lint/check_e2e_phase1_ready.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H09 LPU dual-AXI + QoS ready (contract + dual slave + anti-stomp + coverplan + compliance)"
	@$(PY) util/lint/check_lpu_axi_qos_ready.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H10 LPU mesh MVP contract (MVP vs deferred + Port-1 + F8)"
	@$(PY) util/lint/check_lpu_mesh_mvp_contract.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H10 LPU mesh MVP ready (contract + stub + N>=2 + coverplan + compliance)"
	@$(PY) util/lint/check_lpu_mesh_mvp_ready.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H11 PD signoff honesty contract (OpenROAD primary + iEDA second-source + bans)"
	@$(PY) util/lint/check_pd_signoff_contract.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H11 open-PDK SC path (one leaf + sky130/asap7 + sc_summary)"
	@$(PY) util/lint/check_pd_open_pdk_path.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H11 OpenROAD vs iEDA cross-flow delta honesty"
	@$(PY) util/lint/check_pd_cross_flow_honesty.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] H11 PD signoff ready (contract + open-PDK + cross-flow + compliance)"
	@$(PY) util/lint/check_pd_signoff_ready.py || (echo "[lint-docs] FAILED"; exit 1)
	@echo "[lint-docs] OK"

lint: lint-docs
	@echo "[lint] verible over hw/"
	@$(VERIBLE_LINT) --rules_config=.rules.verible_lint $(ALL_RTL) || (echo "[lint] FAILED"; exit 1)
	@echo "[lint] OK"

synth-check:
	@for ip in $$(ls hw/ip); do \
	  echo "[synth-check] $$ip"; \
	  $(YOSYS) -q -p "read_verilog -sv hw/ip/$$ip/rtl/*.sv 2>/dev/null; hierarchy -check; proc; opt; check" \
	    || (echo "[synth-check] FAILED: $$ip"; exit 1); \
	done
	@echo "[synth-check] OK"

sim:
ifndef TOP
	$(error sim requires TOP=<ip>; e.g. make sim TOP=addr_map)
endif
	$(COCOTB_MAKE) -C hw/ip/$(TOP)/dv

sim-all:
	@for ip in $$(ls hw/ip); do \
	  if [ -d hw/ip/$$ip/dv ]; then \
	    echo "[sim] $$ip"; \
	    $(COCOTB_MAKE) -C hw/ip/$$ip/dv || exit 1; \
	  fi; \
	done

# SymbiYosys tasks under hw/ip/$(TOP)/fpv/*.sby must flatten RTL with sv2v
# (read_verilog on *_flat.v). Yosys cannot parse `import pkg::*`.
# Toolchain: source ~/oss-cad-suite/environment (or OSS_CAD_SUITE_HOME) for
# sby/yosys/bitwuzla; install sv2v separately (see .github/workflows/formal.yml).
formal:
ifndef TOP
	$(error formal requires TOP=<ip>)
endif
	@count=0; \
	for sby in hw/ip/$(TOP)/fpv/*.sby; do \
	  if [ -f "$$sby" ]; then \
	    count=$$((count+1)); \
	    echo "[formal] running $$sby"; \
	    $(SBY) -f "$$sby" || exit 1; \
	  fi; \
	done; \
	if [ "$$count" -eq 0 ]; then \
	  echo "[formal] FAILED: no fpv/*.sby for TOP=$(TOP)"; \
	  exit 1; \
	fi

pd:
ifndef FLOW
	$(error pd requires FLOW=<target>; one of sky130, ihp130, asap7, freepdk45, ieda_sky130)
endif
ifndef TOP
	$(error pd requires TOP=<ip>)
endif
	$(PY) pd/sc_flows/runner.py --flow $(FLOW) --top $(TOP)

agent-eval:
ifndef PROMPT
	$(error agent-eval requires PROMPT=<path-to-prompt.md>)
endif
	$(PY) tools/agent_eval/harness/run.py --prompt $(PROMPT)

# H08-01/02: Phase-1 E2E coverplan + directed _scNN_ (ctrl_path + phy_shim + DRAMsim4).
# Does NOT claim JEDEC compliance (H08-04). DPI may residual-skip on bare Windows.
E2E_COVERPLAN := hw/subsystems/hbm4_ctrl_path/dv/coverplan_e2e.txt
E2E_TESTS := hw/subsystems/hbm4_ctrl_path/dv/tests/test_sc20_ctrl_path_e2e.py

e2e-phase1:
	@echo "[e2e-phase1] H08-02 directed E2E scNN (wired leafs + phy_shim + DRAMsim4)"
	@echo "[e2e-phase1] path: hbm4_ctrl_path (wired leafs) + hbm4_phy_shim + DRAMsim4 DPI"
	@echo "[e2e-phase1] coverplan: $(E2E_COVERPLAN)"
	@echo "[e2e-phase1] Docker stranger recipe:"
	@echo "  docker run --rm -v \"\$$PWD\":/work -w /work openhbm-sim:local make e2e-phase1"
	@test -f $(E2E_COVERPLAN) || (echo "[e2e-phase1] FAIL: missing $(E2E_COVERPLAN)"; exit 1)
	@grep -qiE 'phy_shim|hbm4_phy_shim' $(E2E_COVERPLAN) \
	  || (echo "[e2e-phase1] FAIL: coverplan must name phy_shim"; exit 1)
	@grep -qi 'dramsim' $(E2E_COVERPLAN) \
	  || (echo "[e2e-phase1] FAIL: coverplan must name DRAMsim4"; exit 1)
	@echo "[e2e-phase1] scenario IDs:"
	@grep -E '^ctrl_path_e2e\.sc' $(E2E_COVERPLAN) || true
	@echo "[e2e-phase1] running directed E2E pytest (H08-02)..."
	$(PY) -m pytest $(E2E_TESTS) -q
	@echo "[e2e-phase1] OK (E2E scNN surface exercised; DPI may residual-skip)"
	@echo "[e2e-phase1] residual: bare Windows without Docker/DPI -> honest H08-02 skip;"
	@echo "  prefer openhbm-sim:local for DPI green (no JEDEC compliance claim)"

smoke:
	@echo "[smoke] checking toolchain..."
	@command -v $(YOSYS)        >/dev/null 2>&1 || { echo "MISSING: yosys"; exit 1; }
	@command -v $(VERILATOR)    >/dev/null 2>&1 || { echo "MISSING: verilator"; exit 1; }
	@command -v $(SBY)          >/dev/null 2>&1 || { echo "MISSING: sby"; exit 1; }
	@command -v $(VERIBLE_LINT) >/dev/null 2>&1 || { echo "MISSING: verible-verilog-lint"; exit 1; }
	@$(YOSYS) -V        | head -n 1
	@$(VERILATOR) --version | head -n 1
	@$(SBY) --version   | head -n 1
	@echo "[smoke] toolchain OK"

clean:
	@find . -name 'sim_build' -type d -exec rm -rf {} + 2>/dev/null || true
	@find . -name 'obj_dir'   -type d -exec rm -rf {} + 2>/dev/null || true
	@find . -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true
	@find . -name '*.vcd' -delete 2>/dev/null || true
	@find . -name '*.fst' -delete 2>/dev/null || true
	@rm -rf build/
	@echo "[clean] done"
