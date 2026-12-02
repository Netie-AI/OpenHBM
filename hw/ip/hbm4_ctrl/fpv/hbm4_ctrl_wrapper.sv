// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// Formal wrapper + BMC assertions (bank 0 observability) with AXI4 stimulus.
`default_nettype none
`timescale 1ns/1ps

module hbm4_ctrl_fpv_wrapper;

  import hbm4_ctrl_pkg::*;
  import hbm4_ctrl_axi4_pkg::*;
  import hbm4_ctrl_dfi_pkg::*;

  localparam int unsigned Aiw = AXI_ID_W;
  localparam int unsigned Aaw = AXI_ADDR_W;
  localparam int unsigned Adw = AXI_DATA_W;

  logic                  clk_i;
  logic                  rst_ni;

  logic [Aiw-1:0]        awid_i;
  logic [Aaw-1:0]        awaddr_i;
  logic [7:0]            awlen_i;
  logic [2:0]            awsize_i;
  logic [1:0]            awburst_i;
  logic [3:0]            awqos_i;
  logic                  awvalid_i;
  logic                  awready_o;

  logic [Adw-1:0]        wdata_i;
  logic [Adw/8-1:0]      wstrb_i;
  logic                  wlast_i;
  logic                  wvalid_i;
  logic                  wready_o;

  logic [Aiw-1:0]        bid_o;
  logic [1:0]            bresp_o;
  logic                  bvalid_o;
  logic                  bready_i;

  logic [Aiw-1:0]        arid_i;
  logic [Aaw-1:0]        araddr_i;
  logic [7:0]            arlen_i;
  logic [2:0]            arsize_i;
  logic [1:0]            arburst_i;
  logic [3:0]            arqos_i;
  logic                  arvalid_i;
  logic                  arready_o;

  logic [Aiw-1:0]        rid_o;
  logic [Adw-1:0]        rdata_o;
  logic [1:0]            rresp_o;
  logic                  rlast_o;
  logic                  rvalid_o;
  logic                  rready_i;

  logic                  cmd_valid_o;
  cmd_e                  cmd_o;
  bank_addr_t            cmd_bank_o;
  logic [ROW_W-1:0]     cmd_row_o;
  logic [COL_W-1:0]     cmd_col_o;
  logic                  drfm_req_o;
  logic                  drfm_ack_i;
  bank_state_e           fpv_bank0_state_o;
  logic [15:0]         fpv_bank0_ras_cnt_o;

  localparam int unsigned DfiAddrW = hbm4_ctrl_dfi_pkg::DFI_ADDR_W;
  localparam int unsigned DfiDataW = hbm4_ctrl_dfi_pkg::DFI_DATA_W;
  localparam int unsigned DfiBgW   = hbm4_ctrl_dfi_pkg::DFI_BG_W;
  localparam int unsigned DfiBankW = hbm4_ctrl_dfi_pkg::DFI_BANK_W;

  logic [DfiAddrW-1:0]   dfi_address_o;
  logic                  dfi_ras_n_o;
  logic                  dfi_cas_n_o;
  logic                  dfi_we_n_o;
  logic [DfiBgW-1:0]     dfi_bank_group_o;
  logic [DfiBankW-1:0]   dfi_bank_o;
  logic                  dfi_cs_n_o;
  logic                  dfi_cke_o;
  logic                  dfi_reset_n_o;
  logic [DfiDataW-1:0]   dfi_wrdata_o;
  logic [DfiDataW/8-1:0] dfi_wrdata_mask_o;
  logic                  dfi_wrdata_en_o;
  logic                  dfi_wrdata_ack_i;
  logic [DfiDataW-1:0]   dfi_rddata_i;
  logic                  dfi_rddata_valid_i;
  logic                  dfi_rddata_en_o;
  logic                  dfi_ctrlupd_req_o;
  logic                  dfi_ctrlupd_ack_i;
  logic                  dfi_phyupd_req_i;
  logic                  dfi_phyupd_ack_o;
  logic                  dfi_lp_ctrl_req_o;
  logic [3:0]            dfi_lp_ctrl_wakeup_o;
  logic                  dfi_lp_ctrl_ack_i;
  logic                  dfi_lp_data_req_o;
  logic                  dfi_lp_data_ack_i;

  logic                  pwrdn_req_i;
  logic                  sref_req_i;
  logic                  exit_req_i;
  hbm4_ctrl_pkg::chan_pw_state_e pw_state_o;
  logic [7:0]            temp_celsius_i;
  logic                  wrlvl_req_i;
  logic                  rdlvl_req_i;
  logic                  dfi_wrlvl_ack_i;
  logic                  dfi_rdlvl_ack_i;

  logic [15:0]         cyc_since_act;

  always_ff @(posedge clk_i or negedge rst_ni) begin : g_stim
    if (!rst_ni) begin
      awid_i     <= '0;
      awaddr_i   <= '0;
      awlen_i    <= '0;
      awsize_i   <= 3'd3;
      awburst_i  <= BURST_INCR;
      awqos_i    <= 4'h0;
      awvalid_i  <= 1'b0;
      wdata_i    <= '0;
      wstrb_i    <= '1;
      wlast_i    <= 1'b0;
      wvalid_i   <= 1'b0;
      bready_i   <= 1'b1;
      arid_i     <= '0;
      araddr_i   <= '0;
      arlen_i    <= '0;
      arsize_i   <= 3'd3;
      arburst_i  <= BURST_INCR;
      arqos_i    <= 4'h0;
      arvalid_i  <= 1'b0;
      rready_i   <= 1'b1;
      drfm_ack_i <= 1'b0;
      pwrdn_req_i <= 1'b0;
      sref_req_i  <= 1'b0;
      exit_req_i  <= 1'b0;
      temp_celsius_i <= 8'd65;
      wrlvl_req_i    <= 1'b0;
      rdlvl_req_i    <= 1'b0;
      dfi_wrlvl_ack_i <= 1'b0;
      dfi_rdlvl_ack_i <= 1'b0;
    end else begin
      awvalid_i  <= ~awvalid_i;
      awaddr_i   <= awaddr_i ^ Aaw'(32'h0000_0040);
      arvalid_i  <= ~arvalid_i;
      araddr_i   <= araddr_i ^ Aaw'(32'h0000_0080);
      wvalid_i   <= awvalid_i;
      wlast_i    <= 1'b1;
      drfm_ack_i <= 1'b0;
    end
  end

`ifdef OPENHBM_FPV
  initial clk_i = 1'b0;
  always #5 clk_i = ~clk_i;

  initial begin
    rst_ni = 1'b0;
    #20;
    rst_ni = 1'b1;
  end
`endif

  logic [Aiw-1:0]        awid_arr [0:0];
  logic [Aaw-1:0]        awaddr_arr [0:0];
  logic [7:0]            awlen_arr [0:0];
  logic [2:0]            awsize_arr [0:0];
  logic [1:0]            awburst_arr [0:0];
  logic [3:0]            awqos_arr [0:0];
  logic                  awvalid_arr [0:0];
  logic                  awready_arr [0:0];
  logic [Adw-1:0]        wdata_arr [0:0];
  logic [Adw/8-1:0]      wstrb_arr [0:0];
  logic                  wlast_arr [0:0];
  logic                  wvalid_arr [0:0];
  logic                  wready_arr [0:0];
  logic [Aiw-1:0]        bid_arr [0:0];
  logic [1:0]            bresp_arr [0:0];
  logic                  bvalid_arr [0:0];
  logic                  bready_arr [0:0];
  logic [Aiw-1:0]        arid_arr [0:0];
  logic [Aaw-1:0]        araddr_arr [0:0];
  logic [7:0]            arlen_arr [0:0];
  logic [2:0]            arsize_arr [0:0];
  logic [1:0]            arburst_arr [0:0];
  logic [3:0]            arqos_arr [0:0];
  logic                  arvalid_arr [0:0];
  logic                  arready_arr [0:0];
  logic [Aiw-1:0]        rid_arr [0:0];
  logic [Adw-1:0]        rdata_arr [0:0];
  logic [1:0]            rresp_arr [0:0];
  logic                  rlast_arr [0:0];
  logic                  rvalid_arr [0:0];
  logic                  rready_arr [0:0];
  // Port-1 LPU idle tie-offs (H09-02 surface; FPV stimulus stays on Port-0)
  logic [Aiw-1:0]        lpu_awid_arr [0:0];
  logic [Aaw-1:0]        lpu_awaddr_arr [0:0];
  logic [7:0]            lpu_awlen_arr [0:0];
  logic [2:0]            lpu_awsize_arr [0:0];
  logic [1:0]            lpu_awburst_arr [0:0];
  logic [3:0]            lpu_awqos_arr [0:0];
  logic                  lpu_awvalid_arr [0:0];
  logic                  lpu_awready_arr [0:0];
  logic [Adw-1:0]        lpu_wdata_arr [0:0];
  logic [Adw/8-1:0]      lpu_wstrb_arr [0:0];
  logic                  lpu_wlast_arr [0:0];
  logic                  lpu_wvalid_arr [0:0];
  logic                  lpu_wready_arr [0:0];
  logic [Aiw-1:0]        lpu_bid_arr [0:0];
  logic [1:0]            lpu_bresp_arr [0:0];
  logic                  lpu_bvalid_arr [0:0];
  logic                  lpu_bready_arr [0:0];
  logic [Aiw-1:0]        lpu_arid_arr [0:0];
  logic [Aaw-1:0]        lpu_araddr_arr [0:0];
  logic [7:0]            lpu_arlen_arr [0:0];
  logic [2:0]            lpu_arsize_arr [0:0];
  logic [1:0]            lpu_arburst_arr [0:0];
  logic [3:0]            lpu_arqos_arr [0:0];
  logic                  lpu_arvalid_arr [0:0];
  logic                  lpu_arready_arr [0:0];
  logic [Aiw-1:0]        lpu_rid_arr [0:0];
  logic [Adw-1:0]        lpu_rdata_arr [0:0];
  logic [1:0]            lpu_rresp_arr [0:0];
  logic                  lpu_rlast_arr [0:0];
  logic                  lpu_rvalid_arr [0:0];
  logic                  lpu_rready_arr [0:0];
  logic                  cmd_valid_arr [0:0];
  cmd_e                  cmd_arr [0:0];
  bank_addr_t            cmd_bank_arr [0:0];
  logic [ROW_W-1:0]     cmd_row_arr [0:0];
  logic [COL_W-1:0]     cmd_col_arr [0:0];
  logic                  drfm_req_arr [0:0];
  logic                  drfm_ack_arr [0:0];
  logic [DfiAddrW-1:0]   dfi_address_arr [0:0];
  logic                  dfi_ras_n_arr [0:0];
  logic                  dfi_cas_n_arr [0:0];
  logic                  dfi_we_n_arr [0:0];
  logic [DfiBgW-1:0]     dfi_bank_group_arr [0:0];
  logic [DfiBankW-1:0]   dfi_bank_arr [0:0];
  logic                  dfi_cs_n_arr [0:0];
  logic                  dfi_cke_arr [0:0];
  logic                  dfi_reset_n_arr [0:0];
  logic [DfiDataW-1:0]   dfi_wrdata_arr [0:0];
  logic [DfiDataW/8-1:0] dfi_wrdata_mask_arr [0:0];
  logic                  dfi_wrdata_en_arr [0:0];
  logic                  dfi_wrdata_ack_arr [0:0];
  logic [DfiDataW-1:0]   dfi_rddata_arr [0:0];
  logic                  dfi_rddata_valid_arr [0:0];
  logic                  dfi_rddata_en_arr [0:0];
  logic                  dfi_ctrlupd_req_arr [0:0];
  logic                  dfi_ctrlupd_ack_arr [0:0];
  logic                  dfi_phyupd_req_arr [0:0];
  logic                  dfi_phyupd_ack_arr [0:0];
  logic                  dfi_lp_ctrl_req_arr [0:0];
  logic [3:0]            dfi_lp_ctrl_wakeup_arr [0:0];
  logic                  dfi_lp_ctrl_ack_arr [0:0];
  logic                  dfi_lp_data_req_arr [0:0];
  logic                  dfi_lp_data_ack_arr [0:0];
  logic                  pwrdn_req_arr [0:0];
  logic                  sref_req_arr [0:0];
  logic                  exit_req_arr [0:0];
  hbm4_ctrl_pkg::chan_pw_state_e pw_state_arr [0:0];
  logic [7:0]            temp_celsius_arr [0:0];
  logic [15:0]           trefi_cycles_arr [0:0];
  logic                  wrlvl_req_arr [0:0];
  logic                  rdlvl_req_arr [0:0];
  logic                  dfi_wrlvl_ack_arr [0:0];
  logic                  dfi_rdlvl_ack_arr [0:0];
  logic                  dfi_wrlvl_req_arr [0:0];
  logic                  dfi_rdlvl_req_arr [0:0];
  logic                  training_done_arr [0:0];
  logic                  training_err_arr [0:0];
  hbm4_ctrl_pkg::train_state_e train_state_arr [0:0];
  logic                        qos_starvation_arr [0:0];
  logic                        ecc_ce_arr [0:0];
  logic                        ecc_ue_arr [0:0];
  logic [3:0]                  ecc_err_bank_arr [0:0];
  logic [15:0]                 ecc_err_addr_arr [0:0];
  logic                        inject_ce_arr [0:0];
  logic                        inject_ue_arr [0:0];
  logic                        ce_intr_arr [0:0];
  logic                        ue_intr_arr [0:0];
  logic                        ce_clr_arr [0:0];
  logic                        ue_clr_arr [0:0];
  logic [15:0]                 ce_count_arr [0:0];
  logic [15:0]                 ue_count_arr [0:0];
  logic                        ras_log_valid_arr [0:0];
  hbm4_ctrl_pkg::ras_err_type_e ras_log_type_arr [0:0];
  logic [3:0]                  ras_log_bank_arr [0:0];
  logic [15:0]                 ras_log_addr_arr [0:0];
  logic                        ras_log_pop_arr [0:0];

  assign dfi_wrdata_ack_i     = 1'b1;
  assign dfi_rddata_i         = '0;
  assign dfi_rddata_valid_i   = 1'b0;
  assign dfi_lp_ctrl_ack_i    = 1'b0;
  assign dfi_lp_data_ack_i    = 1'b0;

  assign awid_arr[0]     = awid_i;
  assign awaddr_arr[0]   = awaddr_i;
  assign awlen_arr[0]    = awlen_i;
  assign awsize_arr[0]   = awsize_i;
  assign awburst_arr[0]  = awburst_i;
  assign awqos_arr[0]    = awqos_i;
  assign awvalid_arr[0]  = awvalid_i;
  assign wdata_arr[0]    = wdata_i;
  assign wstrb_arr[0]    = wstrb_i;
  assign wlast_arr[0]    = wlast_i;
  assign wvalid_arr[0]   = wvalid_i;
  assign bready_arr[0]   = bready_i;
  assign arid_arr[0]     = arid_i;
  assign araddr_arr[0]  = araddr_i;
  assign arlen_arr[0]    = arlen_i;
  assign arsize_arr[0]  = arsize_i;
  assign arburst_arr[0] = arburst_i;
  assign arqos_arr[0]   = arqos_i;
  assign arvalid_arr[0] = arvalid_i;
  assign rready_arr[0]   = rready_i;
  assign drfm_ack_arr[0] = drfm_ack_i;
  // Port-1 LPU idle (no FPV stimulus on LPU in this wrapper)
  assign lpu_awid_arr[0]     = '0;
  assign lpu_awaddr_arr[0]   = '0;
  assign lpu_awlen_arr[0]    = '0;
  assign lpu_awsize_arr[0]   = 3'd3;
  assign lpu_awburst_arr[0]  = BURST_INCR;
  assign lpu_awqos_arr[0]    = 4'h0;
  assign lpu_awvalid_arr[0]  = 1'b0;
  assign lpu_wdata_arr[0]    = '0;
  assign lpu_wstrb_arr[0]    = '1;
  assign lpu_wlast_arr[0]    = 1'b0;
  assign lpu_wvalid_arr[0]   = 1'b0;
  assign lpu_bready_arr[0]   = 1'b0;
  assign lpu_arid_arr[0]     = '0;
  assign lpu_araddr_arr[0]   = '0;
  assign lpu_arlen_arr[0]    = '0;
  assign lpu_arsize_arr[0]   = 3'd3;
  assign lpu_arburst_arr[0]  = BURST_INCR;
  assign lpu_arqos_arr[0]    = 4'h0;
  assign lpu_arvalid_arr[0]  = 1'b0;
  assign lpu_rready_arr[0]   = 1'b0;
  assign pwrdn_req_arr[0] = pwrdn_req_i;
  assign sref_req_arr[0]  = sref_req_i;
  assign exit_req_arr[0]  = exit_req_i;
  assign temp_celsius_arr[0] = temp_celsius_i;
  assign wrlvl_req_arr[0]    = wrlvl_req_i;
  assign rdlvl_req_arr[0]    = rdlvl_req_i;
  assign dfi_wrlvl_ack_arr[0] = dfi_wrlvl_ack_i;
  assign dfi_rdlvl_ack_arr[0] = dfi_rdlvl_ack_i;
  assign ecc_err_bank_arr[0]  = 4'd0;
  assign ecc_err_addr_arr[0]  = 16'd0;
  assign inject_ce_arr[0]     = 1'b0;
  assign inject_ue_arr[0]     = 1'b0;
  assign ce_clr_arr[0]        = 1'b0;
  assign ue_clr_arr[0]        = 1'b0;
  assign ras_log_pop_arr[0]   = 1'b0;

  assign awready_o   = awready_arr[0];
  assign wready_o    = wready_arr[0];
  assign bid_o       = bid_arr[0];
  assign bresp_o     = bresp_arr[0];
  assign bvalid_o    = bvalid_arr[0];
  assign arready_o   = arready_arr[0];
  assign rid_o       = rid_arr[0];
  assign rdata_o     = rdata_arr[0];
  assign rresp_o     = rresp_arr[0];
  assign rlast_o     = rlast_arr[0];
  assign rvalid_o    = rvalid_arr[0];
  assign cmd_valid_o = cmd_valid_arr[0];
  assign cmd_o       = cmd_arr[0];
  assign cmd_bank_o  = cmd_bank_arr[0];
  assign cmd_row_o   = cmd_row_arr[0];
  assign cmd_col_o   = cmd_col_arr[0];
  assign drfm_req_o  = drfm_req_arr[0];

  assign dfi_address_o        = dfi_address_arr[0];
  assign dfi_ras_n_o          = dfi_ras_n_arr[0];
  assign dfi_cas_n_o          = dfi_cas_n_arr[0];
  assign dfi_we_n_o           = dfi_we_n_arr[0];
  assign dfi_bank_group_o     = dfi_bank_group_arr[0];
  assign dfi_bank_o           = dfi_bank_arr[0];
  assign dfi_cs_n_o           = dfi_cs_n_arr[0];
  assign dfi_cke_o            = dfi_cke_arr[0];
  assign dfi_reset_n_o        = dfi_reset_n_arr[0];
  assign dfi_wrdata_o         = dfi_wrdata_arr[0];
  assign dfi_wrdata_mask_o    = dfi_wrdata_mask_arr[0];
  assign dfi_wrdata_en_o      = dfi_wrdata_en_arr[0];
  assign dfi_rddata_en_o      = dfi_rddata_en_arr[0];
  assign dfi_ctrlupd_req_o    = dfi_ctrlupd_req_arr[0];
  assign dfi_phyupd_ack_o     = dfi_phyupd_ack_arr[0];
  assign dfi_lp_ctrl_req_o    = dfi_lp_ctrl_req_arr[0];
  assign dfi_lp_ctrl_wakeup_o = dfi_lp_ctrl_wakeup_arr[0];
  assign dfi_lp_data_req_o    = dfi_lp_data_req_arr[0];

  assign dfi_ctrlupd_ack_arr[0] = dfi_ctrlupd_ack_i;
  assign dfi_phyupd_req_arr[0]    = dfi_phyupd_req_i;
  assign dfi_wrdata_ack_arr[0]    = dfi_wrdata_ack_i;
  assign dfi_rddata_arr[0]        = dfi_rddata_i;
  assign dfi_rddata_valid_arr[0]  = dfi_rddata_valid_i;
  assign dfi_lp_ctrl_ack_arr[0]   = dfi_lp_ctrl_ack_i;
  assign dfi_lp_data_ack_arr[0]   = dfi_lp_data_ack_i;

  hbm4_ctrl #(
      .NUM_CHANNELS(1)
  ) dut (
      .clk_i              (clk_i),
      .rst_ni             (rst_ni),
      .awid_i             (awid_arr),
      .awaddr_i           (awaddr_arr),
      .awlen_i            (awlen_arr),
      .awsize_i           (awsize_arr),
      .awburst_i          (awburst_arr),
      .awqos_i            (awqos_arr),
      .awvalid_i          (awvalid_arr),
      .awready_o          (awready_arr),
      .wdata_i            (wdata_arr),
      .wstrb_i            (wstrb_arr),
      .wlast_i            (wlast_arr),
      .wvalid_i           (wvalid_arr),
      .wready_o           (wready_arr),
      .bid_o              (bid_arr),
      .bresp_o            (bresp_arr),
      .bvalid_o           (bvalid_arr),
      .bready_i           (bready_arr),
      .arid_i             (arid_arr),
      .araddr_i           (araddr_arr),
      .arlen_i            (arlen_arr),
      .arsize_i           (arsize_arr),
      .arburst_i          (arburst_arr),
      .arqos_i            (arqos_arr),
      .arvalid_i          (arvalid_arr),
      .arready_o          (arready_arr),
      .rid_o              (rid_arr),
      .rdata_o            (rdata_arr),
      .rresp_o            (rresp_arr),
      .rlast_o            (rlast_arr),
      .rvalid_o           (rvalid_arr),
      .rready_i           (rready_arr),
      .lpu_awid_i         (lpu_awid_arr),
      .lpu_awaddr_i       (lpu_awaddr_arr),
      .lpu_awlen_i        (lpu_awlen_arr),
      .lpu_awsize_i       (lpu_awsize_arr),
      .lpu_awburst_i      (lpu_awburst_arr),
      .lpu_awqos_i        (lpu_awqos_arr),
      .lpu_awvalid_i      (lpu_awvalid_arr),
      .lpu_awready_o      (lpu_awready_arr),
      .lpu_wdata_i        (lpu_wdata_arr),
      .lpu_wstrb_i        (lpu_wstrb_arr),
      .lpu_wlast_i        (lpu_wlast_arr),
      .lpu_wvalid_i       (lpu_wvalid_arr),
      .lpu_wready_o       (lpu_wready_arr),
      .lpu_bid_o          (lpu_bid_arr),
      .lpu_bresp_o        (lpu_bresp_arr),
      .lpu_bvalid_o       (lpu_bvalid_arr),
      .lpu_bready_i       (lpu_bready_arr),
      .lpu_arid_i         (lpu_arid_arr),
      .lpu_araddr_i       (lpu_araddr_arr),
      .lpu_arlen_i        (lpu_arlen_arr),
      .lpu_arsize_i       (lpu_arsize_arr),
      .lpu_arburst_i      (lpu_arburst_arr),
      .lpu_arqos_i        (lpu_arqos_arr),
      .lpu_arvalid_i      (lpu_arvalid_arr),
      .lpu_arready_o      (lpu_arready_arr),
      .lpu_rid_o          (lpu_rid_arr),
      .lpu_rdata_o        (lpu_rdata_arr),
      .lpu_rresp_o        (lpu_rresp_arr),
      .lpu_rlast_o        (lpu_rlast_arr),
      .lpu_rvalid_o       (lpu_rvalid_arr),
      .lpu_rready_i       (lpu_rready_arr),
      .cmd_valid_o        (cmd_valid_arr),
      .cmd_o              (cmd_arr),
      .cmd_bank_o         (cmd_bank_arr),
      .cmd_row_o          (cmd_row_arr),
      .cmd_col_o          (cmd_col_arr),
      .drfm_req_o           (drfm_req_arr),
      .drfm_ack_i           (drfm_ack_arr),
      .fpv_bank0_state_o    (fpv_bank0_state_o),
      .fpv_bank0_ras_cnt_o  (fpv_bank0_ras_cnt_o),
      .dfi_address_o        (dfi_address_arr),
      .dfi_ras_n_o          (dfi_ras_n_arr),
      .dfi_cas_n_o          (dfi_cas_n_arr),
      .dfi_we_n_o           (dfi_we_n_arr),
      .dfi_bank_group_o     (dfi_bank_group_arr),
      .dfi_bank_o           (dfi_bank_arr),
      .dfi_cs_n_o           (dfi_cs_n_arr),
      .dfi_cke_o            (dfi_cke_arr),
      .dfi_reset_n_o        (dfi_reset_n_arr),
      .dfi_wrdata_o         (dfi_wrdata_arr),
      .dfi_wrdata_mask_o    (dfi_wrdata_mask_arr),
      .dfi_wrdata_en_o      (dfi_wrdata_en_arr),
      .dfi_wrdata_ack_i     (dfi_wrdata_ack_arr),
      .dfi_rddata_i         (dfi_rddata_arr),
      .dfi_rddata_valid_i   (dfi_rddata_valid_arr),
      .dfi_rddata_en_o      (dfi_rddata_en_arr),
      .dfi_ctrlupd_req_o    (dfi_ctrlupd_req_arr),
      .dfi_ctrlupd_ack_i    (dfi_ctrlupd_ack_arr),
      .dfi_phyupd_req_i     (dfi_phyupd_req_arr),
      .dfi_phyupd_ack_o     (dfi_phyupd_ack_arr),
      .dfi_lp_ctrl_req_o    (dfi_lp_ctrl_req_arr),
      .dfi_lp_ctrl_wakeup_o (dfi_lp_ctrl_wakeup_arr),
      .dfi_lp_ctrl_ack_i    (dfi_lp_ctrl_ack_arr),
      .dfi_lp_data_req_o    (dfi_lp_data_req_arr),
      .dfi_lp_data_ack_i    (dfi_lp_data_ack_arr),
      .pwrdn_req_i          (pwrdn_req_arr),
      .sref_req_i           (sref_req_arr),
      .exit_req_i           (exit_req_arr),
      .pw_state_o           (pw_state_arr),
      .temp_celsius_i       (temp_celsius_arr),
      .trefi_cycles_o       (trefi_cycles_arr),
      .wrlvl_req_i          (wrlvl_req_arr),
      .rdlvl_req_i          (rdlvl_req_arr),
      .dfi_wrlvl_ack_i      (dfi_wrlvl_ack_arr),
      .dfi_rdlvl_ack_i      (dfi_rdlvl_ack_arr),
      .dfi_wrlvl_req_o      (dfi_wrlvl_req_arr),
      .dfi_rdlvl_req_o      (dfi_rdlvl_req_arr),
      .training_done_o      (training_done_arr),
      .training_err_o       (training_err_arr),
      .train_state_o        (train_state_arr),
      .qos_starvation_o     (qos_starvation_arr),
      .ecc_ce_i             (ecc_ce_arr),
      .ecc_ue_i             (ecc_ue_arr),
      .ecc_err_bank_i       (ecc_err_bank_arr),
      .ecc_err_addr_i       (ecc_err_addr_arr),
      .inject_ce_i          (inject_ce_arr),
      .inject_ue_i          (inject_ue_arr),
      .ce_intr_o            (ce_intr_arr),
      .ue_intr_o            (ue_intr_arr),
      .ce_clr_i             (ce_clr_arr),
      .ue_clr_i             (ue_clr_arr),
      .ce_count_o           (ce_count_arr),
      .ue_count_o           (ue_count_arr),
      .ras_log_valid_o      (ras_log_valid_arr),
      .ras_log_type_o       (ras_log_type_arr),
      .ras_log_bank_o       (ras_log_bank_arr),
      .ras_log_addr_o       (ras_log_addr_arr),
      .ras_log_pop_i        (ras_log_pop_arr)
  );

  always_ff @(posedge clk_i or negedge rst_ni) begin : g_train_ack
    if (!rst_ni) begin
      dfi_wrlvl_ack_i <= 1'b0;
      dfi_rdlvl_ack_i <= 1'b0;
    end else begin
      dfi_wrlvl_ack_i <= dfi_wrlvl_req_arr[0];
      dfi_rdlvl_ack_i <= dfi_rdlvl_req_arr[0];
    end
  end

  assign pw_state_o = pw_state_arr[0];

  hbm4_ctrl_abs u_abs (
      .clk_i               (clk_i),
      .rst_ni              (rst_ni),
      .awvalid_i           (awvalid_i),
      .awaddr_i            (awaddr_i),
      .arvalid_i           (arvalid_i),
      .drfm_ack_i          (drfm_ack_i),
      .dfi_ctrlupd_req_i   (dfi_ctrlupd_req_o),
      .dfi_ctrlupd_ack_i   (dfi_ctrlupd_ack_i),
      .dfi_phyupd_req_i    (dfi_phyupd_req_i),
      .dfi_lp_ctrl_req_i   (dfi_lp_ctrl_req_o),
      .dfi_lp_ctrl_ack_i   (dfi_lp_ctrl_ack_i),
      .pwrdn_req_i         (pwrdn_req_i),
      .sref_req_i          (sref_req_i),
      .exit_req_i          (exit_req_i),
      .temp_celsius_i      (temp_celsius_i),
      .wrlvl_req_i         (wrlvl_req_i),
      .rdlvl_req_i         (rdlvl_req_i),
      .dfi_wrlvl_req_o     (dfi_wrlvl_req_arr[0]),
      .dfi_rdlvl_req_o     (dfi_rdlvl_req_arr[0]),
      .dfi_wrlvl_ack_i     (dfi_wrlvl_ack_i),
      .dfi_rdlvl_ack_i     (dfi_rdlvl_ack_i),
      .awqos_i             (awqos_i),
      .arqos_i             (arqos_i),
      .awready_i           (awready_o),
      .arready_i           (arready_o),
      .ecc_ce_i            (ecc_ce_arr[0]),
      .ecc_ue_i            (ecc_ue_arr[0]),
      .ce_clr_i            (ce_clr_arr[0]),
      .ue_clr_i            (ue_clr_arr[0])
  );

  always_ff @(posedge clk_i or negedge rst_ni) begin : g_cyc_act
    if (!rst_ni) begin
      cyc_since_act <= '0;
    end else begin
      if (cmd_valid_o && (cmd_bank_o == '0) && (cmd_o == ACT)) begin
        cyc_since_act <= '0;
      end else begin
        cyc_since_act <= cyc_since_act + 16'd1;
      end
    end
  end

  a_no_rdwr_idle : assert property (@(posedge clk_i) disable iff (!rst_ni)
      (cmd_valid_o && (cmd_bank_o == '0) && ((cmd_o == RD) || (cmd_o == WR))) |->
      (fpv_bank0_state_o == BANK_ACTIVE));

  a_rcd : assert property (@(posedge clk_i) disable iff (!rst_ni)
      (cmd_valid_o && (cmd_bank_o == '0) && (cmd_o == RD)) |-> (cyc_since_act >= T_RCD));

  a_ras : assert property (@(posedge clk_i) disable iff (!rst_ni)
      (cmd_valid_o && (cmd_bank_o == '0) && (cmd_o == PRE)) |-> (fpv_bank0_ras_cnt_o >= T_RAS));

  property p_ctrlupd_hold;
    @(posedge clk_i) disable iff (!rst_ni)
    (dut.g_channel[0].u_chan.u_dfi.dfi_ctrlupd_req_o &&
     !dut.g_channel[0].u_chan.u_dfi.dfi_ctrlupd_ack_i) |=>
    dut.g_channel[0].u_chan.u_dfi.dfi_ctrlupd_req_o;
  endproperty
  ap_ctrlupd_hold: assert property (p_ctrlupd_hold);

  property p_no_cmd_ctrlupd;
    @(posedge clk_i) disable iff (!rst_ni)
    (dut.g_channel[0].u_chan.u_dfi.dfi_ctrlupd_req_o &&
     dut.g_channel[0].u_chan.u_dfi.dfi_ctrlupd_ack_i) |->
    dut.g_channel[0].u_chan.u_dfi.dfi_cs_n_o;
  endproperty
  ap_no_cmd_ctrlupd: assert property (p_no_cmd_ctrlupd);

  property p_phyupd_gated;
    @(posedge clk_i) disable iff (!rst_ni)
    dut.g_channel[0].u_chan.u_dfi.dfi_phyupd_ack_o |->
    dut.g_channel[0].u_chan.u_dfi.dfi_phyupd_req_i;
  endproperty
  ap_phyupd_gated: assert property (p_phyupd_gated);

  property p4_inhibit_only_in_lp;
    @(posedge clk_i) disable iff (!rst_ni)
    dut.g_channel[0].u_chan.u_pwrdn.inhibit_cmds_o |->
      (dut.g_channel[0].u_chan.u_pwrdn.pw_state_o != CHAN_ACTIVE) ||
      (dut.g_channel[0].u_chan.u_pwrdn.timer_q != '0);
  endproperty
  P4F1_inhibit: assert property (p4_inhibit_only_in_lp);

  property p4_cke_deassert_after_idle;
    @(posedge clk_i) disable iff (!rst_ni)
    $fell(dut.g_channel[0].u_chan.u_pwrdn.cke_req_o) |->
      $past(&dut.g_channel[0].u_chan.u_pwrdn.bank_idle_i, 1);
  endproperty
  P4F2_cke_after_idle: assert property (p4_cke_deassert_after_idle);

  property p4_no_cmd_cke_low;
    @(posedge clk_i) disable iff (!rst_ni)
    !dut.g_channel[0].u_chan.u_pwrdn.cke_req_o |->
      dut.g_channel[0].u_chan.u_dfi.dfi_cs_n_o;
  endproperty
  P4F3_no_cmd_cke_low: assert property (p4_no_cmd_cke_low);

  property p4_txsr_respected;
    @(posedge clk_i) disable iff (!rst_ni)
    $rose(dut.g_channel[0].u_chan.u_pwrdn.pw_state_o == CHAN_SREF_EXIT) |->
      ##[T_XSR:T_XSR+5] !dut.g_channel[0].u_chan.u_pwrdn.inhibit_cmds_o;
  endproperty
  P4F4_txsr: assert property (p4_txsr_respected);

  // P5.F1 — HOT band only when temp > 83 (hysteresis low threshold)
  property p5_hot_band_valid;
    @(posedge clk_i) disable iff (!rst_ni)
    (dut.g_channel[0].u_chan.temp_band_o == hbm4_ctrl_pkg::TEMP_HOT) |->
      (temp_celsius_i > 8'd83);
  endproperty
  P5F1_hot_valid: assert property (p5_hot_band_valid);

  // P5.F2 — COLD band only when temp < 47 (hysteresis high threshold)
  property p5_cold_band_valid;
    @(posedge clk_i) disable iff (!rst_ni)
    (dut.g_channel[0].u_chan.temp_band_o == hbm4_ctrl_pkg::TEMP_COLD) |->
      (temp_celsius_i < 8'd47);
  endproperty
  P5F2_cold_valid: assert property (p5_cold_band_valid);

  // P5.F3 — trefi_cycles matches band
  property p5_trefi_cold;
    @(posedge clk_i) disable iff (!rst_ni)
    (dut.g_channel[0].u_chan.temp_band_o == hbm4_ctrl_pkg::TEMP_COLD) |->
      (dut.g_channel[0].u_chan.trefi_cycles_o == 16'd15600);
  endproperty
  P5F3_trefi_cold: assert property (p5_trefi_cold);

  property p5_trefi_hot;
    @(posedge clk_i) disable iff (!rst_ni)
    (dut.g_channel[0].u_chan.temp_band_o == hbm4_ctrl_pkg::TEMP_HOT) |->
      (dut.g_channel[0].u_chan.trefi_cycles_o == 16'd3900);
  endproperty
  P5F4_trefi_hot: assert property (p5_trefi_hot);

  // P6.F1 — inhibit asserted whenever in WRLVL or RDLVL
  property p6_inhibit_during_training;
    @(posedge clk_i) disable iff (!rst_ni)
    (dut.g_channel[0].u_chan.u_training.train_state_o inside
      {hbm4_ctrl_pkg::TRAIN_WRLVL, hbm4_ctrl_pkg::TRAIN_RDLVL}) |->
    dut.g_channel[0].u_chan.u_training.inhibit_cmds_o;
  endproperty
  P6F1_inhibit_training: assert property (p6_inhibit_during_training);

  // P6.F2 — training_err only after timeout (timer reached 0)
  property p6_err_after_timeout;
    @(posedge clk_i) disable iff (!rst_ni)
    $rose(dut.g_channel[0].u_chan.u_training.training_err_o) |->
      $past(dut.g_channel[0].u_chan.u_training.train_state_o, 1) inside
        {hbm4_ctrl_pkg::TRAIN_WRLVL, hbm4_ctrl_pkg::TRAIN_RDLVL};
  endproperty
  P6F2_err_after_timeout: assert property (p6_err_after_timeout);

  // P6.F3 — wrlvl_req and rdlvl_req never both asserted
  property p6_no_simultaneous_req;
    @(posedge clk_i) disable iff (!rst_ni)
    !(dut.g_channel[0].u_chan.u_training.dfi_wrlvl_req_o &&
      dut.g_channel[0].u_chan.u_training.dfi_rdlvl_req_o);
  endproperty
  P6F3_no_sim_req: assert property (p6_no_simultaneous_req);

  // P6.F4 — done is a single-cycle pulse (not held)
  property p6_done_pulse;
    @(posedge clk_i) disable iff (!rst_ni)
    dut.g_channel[0].u_chan.u_training.training_done_o |=>
      !dut.g_channel[0].u_chan.u_training.training_done_o;
  endproperty
  P6F4_done_pulse: assert property (p6_done_pulse);

  // P7.F1 — P0 request always wins over P3 in same cycle
  property p7_p0_beats_p3;
    @(posedge clk_i) disable iff (!rst_ni)
    (|(dut.g_channel[0].u_chan.u_sched.bank_cmd_valid_i &
       (dut.g_channel[0].u_chan.u_sched.bank_qos_i == hbm4_ctrl_pkg::QOS_P0))) |->
    ##[0:2] (dut.g_channel[0].u_chan.u_sched.current_class_q == hbm4_ctrl_pkg::QOS_P0);
  endproperty
  P7F1_p0_beats_p3: assert property (p7_p0_beats_p3);

  // P7.F2 — starvation counter never exceeds QOS_STARVATION_LIMIT
  property p7_starvation_bounded;
    @(posedge clk_i) disable iff (!rst_ni)
    dut.g_channel[0].u_chan.u_sched.starvation_cnt_q <=
      hbm4_ctrl_pkg::QosStarvationLimit;
  endproperty
  P7F2_starvation_bounded: assert property (p7_starvation_bounded);

  // P7.F3 — deficit counter never underflows (stays >= 0)
  property p7_deficit_no_underflow;
    @(posedge clk_i) disable iff (!rst_ni)
    !(dut.g_channel[0].u_chan.u_sched.deficit_counter_q[0] == 8'hFF);
  endproperty
  P7F3_deficit_no_underflow: assert property (p7_deficit_no_underflow);

  // P7.F4 — starvation_o asserts iff counter at limit
  property p7_starvation_signal;
    @(posedge clk_i) disable iff (!rst_ni)
    dut.g_channel[0].u_chan.qos_starvation_o |->
      (dut.g_channel[0].u_chan.u_sched.starvation_cnt_q >=
       hbm4_ctrl_pkg::QosStarvationLimit);
  endproperty
  P7F4_starvation_signal: assert property (p7_starvation_signal);

  property p8_ce_intr_latches;
    @(posedge clk_i) disable iff (!rst_ni)
    $rose(ecc_ce_arr[0]) |=> ce_intr_arr[0];
  endproperty
  P8F1_ce_intr: assert property (p8_ce_intr_latches);

  property p8_ue_intr_latches;
    @(posedge clk_i) disable iff (!rst_ni)
    $rose(ecc_ue_arr[0]) |=> ue_intr_arr[0];
  endproperty
  P8F2_ue_intr: assert property (p8_ue_intr_latches);

  property p8_ce_count_monotone;
    @(posedge clk_i) disable iff (!rst_ni)
    !ce_clr_arr[0] |-> ce_count_arr[0] >= $past(ce_count_arr[0]);
  endproperty
  P8F3_ce_monotone: assert property (p8_ce_count_monotone);

  property p8_ce_no_wrap;
    @(posedge clk_i) disable iff (!rst_ni)
    (ce_count_arr[0] == 16'hFFFF) |=> (ce_count_arr[0] == 16'hFFFF);
  endproperty
  P8F4_ce_no_wrap: assert property (p8_ce_no_wrap);

  // P10.F1 — throttle only asserts in THROTTLE state
  property p10_throttle_in_state;
    @(posedge clk_i) disable iff (!rst_ni)
    dut.throttle_o[0] |->
      (dut.g_channel[0].u_chan.u_pmu.pmu_state_o == hbm4_ctrl_pkg::PMU_THROTTLE);
  endproperty
  P10F1_throttle_state: assert property (p10_throttle_in_state);

  // P10.F2 — pwrdn_req from PMU only in GATED state
  property p10_pmu_pwrdn_in_gated;
    @(posedge clk_i) disable iff (!rst_ni)
    dut.g_channel[0].u_chan.u_pmu.pwrdn_req_o |->
      (dut.g_channel[0].u_chan.u_pmu.pmu_state_o == hbm4_ctrl_pkg::PMU_GATED);
  endproperty
  P10F2_pmu_pwrdn: assert property (p10_pmu_pwrdn_in_gated);

  // P10.F3 — activity counter never exceeds PMU_WINDOW
  property p10_activity_bounded;
    @(posedge clk_i) disable iff (!rst_ni)
    dut.g_channel[0].u_chan.u_pmu.active_cnt_q <= hbm4_ctrl_pkg::PmuWindow;
  endproperty
  P10F3_activity_bounded: assert property (p10_activity_bounded);

  // P10.F4 — GATED exits immediately on cmd_valid
  property p10_gated_exit_on_cmd;
    @(posedge clk_i) disable iff (!rst_ni)
    (dut.g_channel[0].u_chan.u_pmu.pmu_state_o == hbm4_ctrl_pkg::PMU_GATED) &&
    dut.g_channel[0].u_chan.u_pmu.cmd_valid_i |=>
    (dut.g_channel[0].u_chan.u_pmu.pmu_state_o == hbm4_ctrl_pkg::PMU_NORMAL);
  endproperty
  P10F4_gated_exit: assert property (p10_gated_exit_on_cmd);

  assume property (@(posedge clk_i) disable iff (!rst_ni)
      $stable(dut.g_channel[0].u_chan.u_pmu.window_cnt_q) |->
      dut.g_channel[0].u_chan.u_pmu.window_cnt_q <=
        hbm4_ctrl_pkg::PmuCtrW'(hbm4_ctrl_pkg::PmuWindow));

endmodule : hbm4_ctrl_fpv_wrapper

`default_nettype wire
