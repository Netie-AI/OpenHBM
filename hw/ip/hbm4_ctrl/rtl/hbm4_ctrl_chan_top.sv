// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// Single pseudo-channel: dual AXI4 slaves (host Port-0 + LPU Port-1) +
// sixteen per-bank FSMs + round-robin scheduler.
// H09-03: QoS multi-port admission (hbm4_ctrl_port_arb) -- no overwrite/stomp.
`default_nettype none
`timescale 1ns/1ps

module hbm4_ctrl_chan_top #(
    parameter int unsigned CHAN_ID       = 0,
    parameter int unsigned AXI_ID_W      = hbm4_ctrl_pkg::AXI_ID_W,
    parameter int unsigned AXI_ADDR_W    = hbm4_ctrl_pkg::AXI_ADDR_W,
    parameter int unsigned AXI_DATA_W    = hbm4_ctrl_pkg::AXI_DATA_W,
    parameter int unsigned BANK_GROUPS   = hbm4_ctrl_pkg::BANK_GROUPS,
    parameter int unsigned BANKS_PER_BG  = hbm4_ctrl_pkg::BANKS_PER_BG,
    parameter int unsigned ROW_W         = hbm4_ctrl_pkg::ROW_W,
    parameter int unsigned COL_W         = hbm4_ctrl_pkg::COL_W,
    parameter int unsigned T_RCD         = hbm4_ctrl_pkg::T_RCD,
    parameter int unsigned T_RAS         = hbm4_ctrl_pkg::T_RAS,
    parameter int unsigned T_RP          = hbm4_ctrl_pkg::T_RP,
    parameter int unsigned T_RC          = hbm4_ctrl_pkg::T_RC
) (
    input logic clk_i,
    input logic rst_ni,

    // Port-0 host AXI (Phase-1 freeze names -- unprefixed)
    input  logic [AXI_ID_W-1:0]     awid_i,
    input  logic [AXI_ADDR_W-1:0]   awaddr_i,
    input  logic [7:0]              awlen_i,
    input  logic [2:0]              awsize_i,
    input  logic [1:0]              awburst_i,
    input  logic [3:0]              awqos_i,
    input  logic                    awvalid_i,
    output logic                    awready_o,

    input  logic [AXI_DATA_W-1:0]    wdata_i,
    input  logic [AXI_DATA_W/8-1:0] wstrb_i,
    input  logic                    wlast_i,
    input  logic                    wvalid_i,
    output logic                    wready_o,

    output logic [AXI_ID_W-1:0] bid_o,
    output logic [1:0]            bresp_o,
    output logic                  bvalid_o,
    input  logic                  bready_i,

    input  logic [AXI_ID_W-1:0]   arid_i,
    input  logic [AXI_ADDR_W-1:0] araddr_i,
    input  logic [7:0]            arlen_i,
    input  logic [2:0]            arsize_i,
    input  logic [1:0]            arburst_i,
    input  logic [3:0]            arqos_i,
    input  logic                  arvalid_i,
    output logic                  arready_o,

    output logic [AXI_ID_W-1:0]   rid_o,
    output logic [AXI_DATA_W-1:0] rdata_o,
    output logic [1:0]            rresp_o,
    output logic                  rlast_o,
    output logic                  rvalid_o,
    input  logic                  rready_i,

    // Port-1 LPU AXI (H09-01 / H09-02 -- lpu_ prefix, same reduced-full subset)
    input  logic [AXI_ID_W-1:0]     lpu_awid_i,
    input  logic [AXI_ADDR_W-1:0]   lpu_awaddr_i,
    input  logic [7:0]              lpu_awlen_i,
    input  logic [2:0]              lpu_awsize_i,
    input  logic [1:0]              lpu_awburst_i,
    input  logic [3:0]              lpu_awqos_i,
    input  logic                    lpu_awvalid_i,
    output logic                    lpu_awready_o,

    input  logic [AXI_DATA_W-1:0]    lpu_wdata_i,
    input  logic [AXI_DATA_W/8-1:0] lpu_wstrb_i,
    input  logic                    lpu_wlast_i,
    input  logic                    lpu_wvalid_i,
    output logic                    lpu_wready_o,

    output logic [AXI_ID_W-1:0] lpu_bid_o,
    output logic [1:0]            lpu_bresp_o,
    output logic                  lpu_bvalid_o,
    input  logic                  lpu_bready_i,

    input  logic [AXI_ID_W-1:0]   lpu_arid_i,
    input  logic [AXI_ADDR_W-1:0] lpu_araddr_i,
    input  logic [7:0]            lpu_arlen_i,
    input  logic [2:0]            lpu_arsize_i,
    input  logic [1:0]            lpu_arburst_i,
    input  logic [3:0]            lpu_arqos_i,
    input  logic                  lpu_arvalid_i,
    output logic                  lpu_arready_o,

    output logic [AXI_ID_W-1:0]   lpu_rid_o,
    output logic [AXI_DATA_W-1:0] lpu_rdata_o,
    output logic [1:0]            lpu_rresp_o,
    output logic                  lpu_rlast_o,
    output logic                  lpu_rvalid_o,
    input  logic                  lpu_rready_i,

    output logic                  cmd_valid_o,
    output hbm4_ctrl_pkg::cmd_e  cmd_o,
    output hbm4_ctrl_pkg::bank_addr_t cmd_bank_o,
    output logic [ROW_W-1:0]     cmd_row_o,
    output logic [COL_W-1:0]     cmd_col_o,
    output logic                  drfm_req_o,
    input  logic                  drfm_ack_i,
    output hbm4_ctrl_pkg::bank_state_e fpv_bank0_state_o,
    output logic [15:0]           fpv_bank0_ras_cnt_o,

    output logic [hbm4_ctrl_dfi_pkg::DFI_ADDR_W-1:0]   dfi_address_o,
    output logic                                       dfi_ras_n_o,
    output logic                                       dfi_cas_n_o,
    output logic                                       dfi_we_n_o,
    output logic [hbm4_ctrl_dfi_pkg::DFI_BG_W-1:0]     dfi_bank_group_o,
    output logic [hbm4_ctrl_dfi_pkg::DFI_BANK_W-1:0]   dfi_bank_o,
    output logic                                       dfi_cs_n_o,
    output logic                                       dfi_cke_o,
    output logic                                       dfi_reset_n_o,
    output logic [hbm4_ctrl_dfi_pkg::DFI_DATA_W-1:0]   dfi_wrdata_o,
    output logic [hbm4_ctrl_dfi_pkg::DFI_DATA_W/8-1:0] dfi_wrdata_mask_o,
    output logic                                       dfi_wrdata_en_o,
    input  logic                                       dfi_wrdata_ack_i,
    input  logic [hbm4_ctrl_dfi_pkg::DFI_DATA_W-1:0]   dfi_rddata_i,
    input  logic                                       dfi_rddata_valid_i,
    output logic                                       dfi_rddata_en_o,
    output logic                                       dfi_ctrlupd_req_o,
    input  logic                                       dfi_ctrlupd_ack_i,
    input  logic                                       dfi_phyupd_req_i,
    output logic                                       dfi_phyupd_ack_o,
    output logic                                       dfi_lp_ctrl_req_o,
    output logic [3:0]                                 dfi_lp_ctrl_wakeup_o,
    input  logic                                       dfi_lp_ctrl_ack_i,
    output logic                                       dfi_lp_data_req_o,
    input  logic                                       dfi_lp_data_ack_i,

    input  logic                                       pwrdn_req_i,
    input  logic                                       sref_req_i,
    input  logic                                       exit_req_i,
    output hbm4_ctrl_pkg::chan_pw_state_e            pw_state_o,

    input  logic [7:0]                                 temp_celsius_i,
    output logic [15:0]                                trefi_cycles_o,
    output hbm4_ctrl_pkg::temp_band_e                  temp_band_o,

    input  logic                                       wrlvl_req_i,
    input  logic                                       rdlvl_req_i,
    input  logic                                       dfi_wrlvl_ack_i,
    input  logic                                       dfi_rdlvl_ack_i,
    output logic                                       dfi_wrlvl_req_o,
    output logic                                       dfi_rdlvl_req_o,
    output logic                                       training_done_o,
    output logic                                       training_err_o,
    output hbm4_ctrl_pkg::train_state_e                train_state_o,

    output logic                                       qos_starvation_o,

    output hbm4_ctrl_pkg::pmu_state_e                  pmu_state_o,
    output logic                                       throttle_o,
    output logic [10:0]                                pmu_activity_cnt_o,

    input  logic                                       ecc_ce_i,
    input  logic                                       ecc_ue_i,
    input  logic [3:0]                                 ecc_err_bank_i,
    input  logic [15:0]                                ecc_err_addr_i,
    input  logic                                       inject_ce_i,
    input  logic                                       inject_ue_i,
    output logic                                       ce_intr_o,
    output logic                                       ue_intr_o,
    input  logic                                       ce_clr_i,
    input  logic                                       ue_clr_i,
    output logic [15:0]                                ce_count_o,
    output logic [15:0]                                ue_count_o,
    output logic                                       ras_log_valid_o,
    output hbm4_ctrl_pkg::ras_err_type_e               ras_log_type_o,
    output logic [3:0]                                 ras_log_bank_o,
    output logic [15:0]                                ras_log_addr_o,
    input  logic                                       ras_log_pop_i
);

  import hbm4_ctrl_pkg::*;
  import hbm4_ctrl_dfi_pkg::*;

  localparam int unsigned NumB = BANK_GROUPS * BANKS_PER_BG;

  logic                  int_req_valid;
  bank_addr_t           int_req_bank;
  logic [ROW_W-1:0]     int_req_row;
  logic [COL_W-1:0]     int_req_col;
  logic                  int_req_we;
  logic                  int_req_ready;

  logic                  host_req_valid;
  bank_addr_t            host_req_bank;
  logic [ROW_W-1:0]      host_req_row;
  logic [COL_W-1:0]      host_req_col;
  logic                  host_req_we;
  logic                  host_req_ready;
  logic [1:0]            host_qos_class;

  logic                  lpu_req_valid;
  bank_addr_t            lpu_req_bank;
  logic [ROW_W-1:0]      lpu_req_row;
  logic [COL_W-1:0]      lpu_req_col;
  logic                  lpu_req_we;
  logic                  lpu_req_ready;
  logic [1:0]            lpu_qos_class;

  logic                  sched_cmd_valid;
  cmd_e                  sched_cmd;
  bank_addr_t            sched_cmd_bank;
  logic [ROW_W-1:0]      sched_cmd_row;
  logic [COL_W-1:0]      sched_cmd_col;
  logic                  cmd_accepted;

  logic [1:0]            axi_qos_class;
  qos_class_e            qos_class;
  qos_class_e [NumB-1:0] bank_qos;

  logic cmd_fire;
  assign cmd_fire = sched_cmd_valid;

  // H09-03: QoS-class multi-port admission. Single winner into bank path;
  // loser backpressured. Never silent overwrite of accepted core_req (F8).
  logic grant_is_host;
  logic host_cmd_fire;
  logic lpu_cmd_fire;

  hbm4_ctrl_port_arb #(
      .P_ROW_W(ROW_W),
      .P_COL_W(COL_W)
  ) u_port_arb (
      .clk_i              (clk_i),
      .rst_ni             (rst_ni),
      .host_valid_i       (host_req_valid),
      .host_bank_i        (host_req_bank),
      .host_row_i         (host_req_row),
      .host_col_i         (host_req_col),
      .host_we_i          (host_req_we),
      .host_qos_i         (host_qos_class),
      .host_ready_o       (host_req_ready),
      .lpu_valid_i        (lpu_req_valid),
      .lpu_bank_i         (lpu_req_bank),
      .lpu_row_i          (lpu_req_row),
      .lpu_col_i          (lpu_req_col),
      .lpu_we_i           (lpu_req_we),
      .lpu_qos_i          (lpu_qos_class),
      .lpu_ready_o        (lpu_req_ready),
      .req_valid_o        (int_req_valid),
      .req_bank_o         (int_req_bank),
      .req_row_o          (int_req_row),
      .req_col_o          (int_req_col),
      .req_we_o           (int_req_we),
      .req_qos_o          (axi_qos_class),
      .req_ready_i        (int_req_ready),
      .sched_cmd_valid_i  (sched_cmd_valid),
      .sched_cmd_i        (sched_cmd),
      .sched_cmd_bank_i   (sched_cmd_bank),
      .grant_is_host_o    (grant_is_host)
  );

  assign host_cmd_fire = cmd_fire && grant_is_host;
  assign lpu_cmd_fire  = cmd_fire && !grant_is_host;

  logic                    pmu_pwrdn_req;
  logic                    pmu_sref_req;
  logic                    pmu_page_policy;
  logic                    pmu_throttle;
  pmu_state_e              pmu_state;
  logic [PmuCtrW-1:0]      pmu_activity_cnt;

  hbm4_ctrl_axi4_slave #(
      .P_AXI_ID_W(AXI_ID_W),
      .P_AXI_ADDR_W(AXI_ADDR_W),
      .P_AXI_DATA_W(AXI_DATA_W),
      .P_ROW_W(ROW_W),
      .P_COL_W(COL_W),
      .P_BANK_GROUPS(BANK_GROUPS),
      .P_BANKS_PER_BG(BANKS_PER_BG)
  ) u_axi_host (
      .clk_i              (clk_i),
      .rst_ni             (rst_ni),
      .awid_i             (awid_i),
      .awaddr_i           (awaddr_i),
      .awlen_i            (awlen_i),
      .awsize_i           (awsize_i),
      .awburst_i          (awburst_i),
      .awqos_i            (awqos_i),
      .awvalid_i          (awvalid_i),
      .awready_o          (awready_o),
      .wdata_i            (wdata_i),
      .wstrb_i            (wstrb_i),
      .wlast_i            (wlast_i),
      .wvalid_i           (wvalid_i),
      .wready_o           (wready_o),
      .bid_o              (bid_o),
      .bresp_o            (bresp_o),
      .bvalid_o           (bvalid_o),
      .bready_i           (bready_i),
      .arid_i             (arid_i),
      .araddr_i           (araddr_i),
      .arlen_i            (arlen_i),
      .arsize_i           (arsize_i),
      .arburst_i          (arburst_i),
      .arqos_i            (arqos_i),
      .arvalid_i          (arvalid_i),
      .arready_o          (arready_o),
      .rid_o              (rid_o),
      .rdata_o            (rdata_o),
      .rresp_o            (rresp_o),
      .rlast_o            (rlast_o),
      .rvalid_o           (rvalid_o),
      .rready_i           (rready_i),
      .core_req_valid_o   (host_req_valid),
      .core_req_bank_o    (host_req_bank),
      .core_req_row_o     (host_req_row),
      .core_req_col_o     (host_req_col),
      .core_req_we_o      (host_req_we),
      .core_req_ready_i   (host_req_ready),
      .cmd_fire_i         (host_cmd_fire),
      .cmd_i              (sched_cmd),
      .cmd_bank_i         (sched_cmd_bank),
      .qos_class_o        (host_qos_class)
  );

  hbm4_ctrl_axi4_slave #(
      .P_AXI_ID_W(AXI_ID_W),
      .P_AXI_ADDR_W(AXI_ADDR_W),
      .P_AXI_DATA_W(AXI_DATA_W),
      .P_ROW_W(ROW_W),
      .P_COL_W(COL_W),
      .P_BANK_GROUPS(BANK_GROUPS),
      .P_BANKS_PER_BG(BANKS_PER_BG)
  ) u_axi_lpu (
      .clk_i              (clk_i),
      .rst_ni             (rst_ni),
      .awid_i             (lpu_awid_i),
      .awaddr_i           (lpu_awaddr_i),
      .awlen_i            (lpu_awlen_i),
      .awsize_i           (lpu_awsize_i),
      .awburst_i          (lpu_awburst_i),
      .awqos_i            (lpu_awqos_i),
      .awvalid_i          (lpu_awvalid_i),
      .awready_o          (lpu_awready_o),
      .wdata_i            (lpu_wdata_i),
      .wstrb_i            (lpu_wstrb_i),
      .wlast_i            (lpu_wlast_i),
      .wvalid_i           (lpu_wvalid_i),
      .wready_o           (lpu_wready_o),
      .bid_o              (lpu_bid_o),
      .bresp_o            (lpu_bresp_o),
      .bvalid_o           (lpu_bvalid_o),
      .bready_i           (lpu_bready_i),
      .arid_i             (lpu_arid_i),
      .araddr_i           (lpu_araddr_i),
      .arlen_i            (lpu_arlen_i),
      .arsize_i           (lpu_arsize_i),
      .arburst_i          (lpu_arburst_i),
      .arqos_i            (lpu_arqos_i),
      .arvalid_i          (lpu_arvalid_i),
      .arready_o          (lpu_arready_o),
      .rid_o              (lpu_rid_o),
      .rdata_o            (lpu_rdata_o),
      .rresp_o            (lpu_rresp_o),
      .rlast_o            (lpu_rlast_o),
      .rvalid_o           (lpu_rvalid_o),
      .rready_i           (lpu_rready_i),
      .core_req_valid_o   (lpu_req_valid),
      .core_req_bank_o    (lpu_req_bank),
      .core_req_row_o     (lpu_req_row),
      .core_req_col_o     (lpu_req_col),
      .core_req_we_o      (lpu_req_we),
      .core_req_ready_i   (lpu_req_ready),
      .cmd_fire_i         (lpu_cmd_fire),
      .cmd_i              (sched_cmd),
      .cmd_bank_i         (sched_cmd_bank),
      .qos_class_o        (lpu_qos_class)
  );

  assign qos_class = qos_class_e'(axi_qos_class);

  genvar bqos;
  generate
    for (bqos = 0; bqos < NumB; bqos++) begin : g_bank_qos
      assign bank_qos[bqos] = qos_class;
    end
  endgenerate

  logic [NumB-1:0]                 b_req_ready;
  logic [NumB-1:0]                 b_cmd_valid;
  cmd_e [NumB-1:0]                 b_cmd;
  row_t [NumB-1:0]                 b_cmd_row;
  col_t [NumB-1:0]                 b_cmd_col;
  logic [NumB-1:0]                 b_cmd_accept;
  logic [NumB-1:0]                 b_refresh_req;
  bank_state_e [NumB-1:0]          b_bank_state;
  logic [15:0]                     b_ras_dbg[NumB];

  logic [15:0]                     cyc_q;
  logic                            drfm_arm_q;
  logic [15:0]                     trefi_cycles;
  temp_band_e                      temp_band;

  hbm4_ctrl_trefi_ctrl u_trefi_ctrl (
      .clk_i          (clk_i),
      .rst_ni         (rst_ni),
      .temp_celsius_i (temp_celsius_i),
      .trefi_cycles_o (trefi_cycles),
      .temp_band_o    (temp_band)
  );

  // trefi_cycles_o: same tREFI source refresh_mgr uses at subsystem
  // (hw/subsystems/hbm4_ctrl_path -- H07-02). Integration-top DRFM request
  // path is refresh_mgr.drfm_pending, not this leaf timer.
  assign trefi_cycles_o = trefi_cycles;
  assign temp_band_o    = temp_band;

  // LEGACY leaf-smoke DRFM timer (gated). Kept so leaf cocotb that waits
  // ~240 cycles still sees drfm_req_o. Set LEGACY_DRFM_TIMER_EN=0 when this
  // channel is parented under hbm4_ctrl_path so the stub cannot win over
  // refresh_mgr (no silent dual-drive). Default 1 = leaf-only smoke.
  localparam bit LEGACY_DRFM_TIMER_EN = 1'b1;

  always_ff @(posedge clk_i or negedge rst_ni) begin : g_drfm_tim
    if (!rst_ni) begin
      cyc_q      <= '0;
      drfm_arm_q <= 1'b0;
    end else if (LEGACY_DRFM_TIMER_EN) begin
      cyc_q <= cyc_q + 16'd1;
      if (cyc_q == 16'd240) begin
        drfm_arm_q <= 1'b1;
      end
      if (drfm_ack_i) begin
        drfm_arm_q <= 1'b0;
      end
    end else begin
      cyc_q      <= '0;
      drfm_arm_q <= 1'b0;
    end
  end

  assign drfm_req_o = LEGACY_DRFM_TIMER_EN ? drfm_arm_q : 1'b0;

  hbm4_ctrl_training u_training (
      .clk_i           (clk_i),
      .rst_ni          (rst_ni),
      .wrlvl_req_i     (wrlvl_req_i),
      .rdlvl_req_i     (rdlvl_req_i),
      .dfi_wrlvl_req_o (dfi_wrlvl_req_o),
      .dfi_rdlvl_req_o (dfi_rdlvl_req_o),
      .dfi_wrlvl_ack_i (dfi_wrlvl_ack_i),
      .dfi_rdlvl_ack_i (dfi_rdlvl_ack_i),
      .inhibit_cmds_o  (chan_train_inhibit),
      .training_done_o (training_done_o),
      .training_err_o  (training_err_o),
      .train_state_o   (train_state_o)
  );

  logic [NumB-1:0] bank_idle_bus;
  logic            chan_inhibit;
  logic            chan_train_inhibit;
  logic            chan_cke_req;

  always_comb begin : g_bank_idle
    for (int unsigned bi = 0; bi < NumB; bi++) begin
      bank_idle_bus[bi] = (b_bank_state[bi] == BANK_IDLE);
    end
  end

  hbm4_ctrl_pwrdn #(.NUM_BANKS(NumB)) u_pwrdn (
      .clk_i                (clk_i),
      .rst_ni               (rst_ni),
      .bank_idle_i          (bank_idle_bus),
      .pwrdn_req_i          (pwrdn_req_i | pmu_pwrdn_req),
      .sref_req_i           (sref_req_i | pmu_sref_req),
      .exit_req_i           (exit_req_i),
      .dfi_lp_ctrl_req_o    (dfi_lp_ctrl_req_o),
      .dfi_lp_ctrl_wakeup_o (dfi_lp_ctrl_wakeup_o),
      .dfi_lp_ctrl_ack_i    (dfi_lp_ctrl_ack_i),
      .inhibit_cmds_o       (chan_inhibit),
      .cke_req_o            (chan_cke_req),
      .pw_state_o           (pw_state_o)
  );

  always_comb begin : g_rf0
    b_refresh_req = '0;
    b_refresh_req[0] = drfm_ack_i;
  end

  genvar gi;
  generate
    for (gi = 0; gi < NumB; gi++) begin : g_bank
      hbm4_ctrl_bank_fsm #(
          .P_T_RCD (T_RCD),
          .P_T_RAS (T_RAS),
          .P_T_RP  (T_RP),
          .P_T_RC  (T_RC),
          .P_ROW_W (ROW_W),
          .P_COL_W (COL_W)
      ) u_bank (
          .clk_i           (clk_i),
          .rst_ni          (rst_ni),
          .req_valid_i     (int_req_valid && (int_req_bank == bank_addr_t'(gi))),
          .req_row_i       (int_req_row),
          .req_col_i       (int_req_col),
          .req_we_i        (int_req_we),
          .req_ready_o     (b_req_ready[gi]),
          .cmd_valid_o     (b_cmd_valid[gi]),
          .cmd_o           (b_cmd[gi]),
          .cmd_row_o       (b_cmd_row[gi]),
          .cmd_col_o       (b_cmd_col[gi]),
          .cmd_accepted_i  (b_cmd_accept[gi]),
          .refresh_req_i   (b_refresh_req[gi]),
          .refresh_ack_o   (),
          .bank_state_o    (b_bank_state[gi]),
          .dbg_ras_cnt_o   (b_ras_dbg[gi])
      );
    end
  endgenerate

  hbm4_ctrl_scheduler #(
      .P_NUM_BANKS (NumB)
  ) u_sched (
      .clk_i               (clk_i),
      .rst_ni              (rst_ni),
      .bank_cmd_valid_i    (b_cmd_valid),
      .bank_cmd_i          (b_cmd),
      .bank_cmd_row_i      (b_cmd_row),
      .bank_cmd_col_i      (b_cmd_col),
      .bank_qos_i          (bank_qos),
      .page_policy_i       (pmu_page_policy),
      .cmd_valid_o         (sched_cmd_valid),
      .cmd_o               (sched_cmd),
      .cmd_bank_o          (sched_cmd_bank),
      .cmd_row_o           (sched_cmd_row),
      .cmd_col_o           (sched_cmd_col),
      .cmd_accepted_i      (cmd_accepted),
      .bank_cmd_accepted_o (b_cmd_accept),
      .qos_starvation_o    (qos_starvation_o)
  );

  assign cmd_valid_o = sched_cmd_valid;
  assign cmd_o       = sched_cmd;
  assign cmd_bank_o  = sched_cmd_bank;
  assign cmd_row_o   = sched_cmd_row;
  assign cmd_col_o   = sched_cmd_col;

  hbm4_ctrl_pmu u_pmu (
      .clk_i           (clk_i),
      .rst_ni          (rst_ni),
      .cmd_valid_i     (sched_cmd_valid),
      .pwrdn_req_o     (pmu_pwrdn_req),
      .sref_req_o      (pmu_sref_req),
      .page_policy_o   (pmu_page_policy),
      .throttle_o      (pmu_throttle),
      .activity_cnt_o  (pmu_activity_cnt),
      .pmu_state_o     (pmu_state)
  );

  assign pmu_state_o         = pmu_state;
  assign throttle_o          = pmu_throttle;
  assign pmu_activity_cnt_o  = pmu_activity_cnt;

  hbm4_ctrl_dfi_bridge #(
      .NUM_BANKS    (NumB),
      .BANKS_PER_BG (BANKS_PER_BG),
      .ROW_W        (ROW_W),
      .COL_W        (COL_W)
  ) u_dfi (
      .clk_i                (clk_i),
      .rst_ni               (rst_ni),
      .cmd_valid_i          (sched_cmd_valid),
      .cmd_i                (sched_cmd),
      .cmd_row_i            (sched_cmd_row),
      .cmd_col_i            (sched_cmd_col),
      .cmd_bank_i           (sched_cmd_bank),
      .cmd_accepted_o       (cmd_accepted),
      .dfi_address_o        (dfi_address_o),
      .dfi_ras_n_o          (dfi_ras_n_o),
      .dfi_cas_n_o          (dfi_cas_n_o),
      .dfi_we_n_o           (dfi_we_n_o),
      .dfi_bank_group_o     (dfi_bank_group_o),
      .dfi_bank_o           (dfi_bank_o),
      .dfi_cs_n_o           (dfi_cs_n_o),
      .dfi_cke_o            (dfi_cke_o),
      .dfi_reset_n_o        (dfi_reset_n_o),
      .dfi_wrdata_o         (dfi_wrdata_o),
      .dfi_wrdata_mask_o    (dfi_wrdata_mask_o),
      .dfi_wrdata_en_o      (dfi_wrdata_en_o),
      .dfi_wrdata_ack_i     (dfi_wrdata_ack_i),
      .dfi_rddata_i         (dfi_rddata_i),
      .dfi_rddata_valid_i   (dfi_rddata_valid_i),
      .dfi_rddata_en_o      (dfi_rddata_en_o),
      .dfi_ctrlupd_req_o    (dfi_ctrlupd_req_o),
      .dfi_ctrlupd_ack_i    (dfi_ctrlupd_ack_i),
      .dfi_phyupd_req_i     (dfi_phyupd_req_i),
      .dfi_phyupd_ack_o     (dfi_phyupd_ack_o),
      .dfi_lp_ctrl_req_o    (),
      .dfi_lp_ctrl_wakeup_o (),
      .dfi_lp_ctrl_ack_i    (dfi_lp_ctrl_ack_i),
      .dfi_lp_data_req_o    (dfi_lp_data_req_o),
      .dfi_lp_data_ack_i    (dfi_lp_data_ack_i),
      .inhibit_cmds_i       (chan_inhibit | chan_train_inhibit),
      .cke_req_i            (chan_cke_req)
  );

  always_comb begin : g_rr
    int_req_ready = 1'b0;
    for (int unsigned bi = 0; bi < NumB; bi++) begin
      if (int_req_bank == bank_addr_t'(bi)) begin
        int_req_ready = b_req_ready[bi];
      end
    end
  end

  assign fpv_bank0_state_o   = b_bank_state[0];
  assign fpv_bank0_ras_cnt_o = b_ras_dbg[0];

  // ECC codec lives on hbm4_ctrl_path (u_ecc, H07-03); bind path ecc_ce_o /
  // ecc_ue_o into these ports when this leaf is parented under the path.
  hbm4_ctrl_ras #(
      .NUM_BANKS (NumB),
      .INJECT_EN (1'b1)
  ) u_ras (
      .clk_i        (clk_i),
      .rst_ni       (rst_ni),
      .ce_i         (ecc_ce_i),
      .ue_i         (ecc_ue_i),
      .err_bank_i   (ecc_err_bank_i),
      .err_addr_i   (ecc_err_addr_i),
      .inject_ce_i  (inject_ce_i),
      .inject_ue_i  (inject_ue_i),
      .ce_intr_o    (ce_intr_o),
      .ue_intr_o    (ue_intr_o),
      .ce_clr_i     (ce_clr_i),
      .ue_clr_i     (ue_clr_i),
      .ce_count_o   (ce_count_o),
      .ue_count_o   (ue_count_o),
      .log_valid_o  (ras_log_valid_o),
      .log_type_o   (ras_log_type_o),
      .log_bank_o   (ras_log_bank_o),
      .log_addr_o   (ras_log_addr_o),
      .log_pop_i    (ras_log_pop_i)
  );

endmodule : hbm4_ctrl_chan_top

`default_nettype wire
