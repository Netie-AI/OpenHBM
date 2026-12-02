// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// Top: NUM_CHANNELS pseudo-channels, each with dual AXI4 (host+LPU) + 16-bank cluster.
`default_nettype none
`timescale 1ns/1ps

module hbm4_ctrl #(
    parameter int unsigned NUM_CHANNELS  = 1,
    parameter int unsigned AXI_ID_W      = hbm4_ctrl_pkg::AXI_ID_W,
    parameter int unsigned AXI_ADDR_W    = hbm4_ctrl_pkg::AXI_ADDR_W,
    parameter int unsigned AXI_DATA_W    = hbm4_ctrl_pkg::AXI_DATA_W,
    parameter int unsigned BANK_GROUPS   = hbm4_ctrl_pkg::BANK_GROUPS,
    parameter int unsigned BANKS_PER_BG  = hbm4_ctrl_pkg::BANKS_PER_BG,
    parameter int unsigned ROW_W         = hbm4_ctrl_pkg::ROW_W,
    parameter int unsigned COL_W           = hbm4_ctrl_pkg::COL_W,
    parameter int unsigned T_RCD           = hbm4_ctrl_pkg::T_RCD,
    parameter int unsigned T_RAS           = hbm4_ctrl_pkg::T_RAS,
    parameter int unsigned T_RP            = hbm4_ctrl_pkg::T_RP,
    parameter int unsigned T_RC            = hbm4_ctrl_pkg::T_RC
) (
    input logic clk_i,
    input logic rst_ni,

    input  logic [AXI_ID_W-1:0]     awid_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [AXI_ADDR_W-1:0]   awaddr_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [7:0]              awlen_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [2:0]              awsize_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [1:0]              awburst_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [3:0]              awqos_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                    awvalid_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                    awready_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    input  logic [AXI_DATA_W-1:0]    wdata_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [AXI_DATA_W/8-1:0] wstrb_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                    wlast_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                    wvalid_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                    wready_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    output logic [AXI_ID_W-1:0] bid_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [1:0]          bresp_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                bvalid_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                bready_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    input  logic [AXI_ID_W-1:0]   arid_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [AXI_ADDR_W-1:0] araddr_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [7:0]            arlen_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [2:0]            arsize_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [1:0]            arburst_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [3:0]            arqos_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                  arvalid_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                  arready_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    output logic [AXI_ID_W-1:0]   rid_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [AXI_DATA_W-1:0] rdata_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [1:0]            rresp_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                  rlast_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                  rvalid_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                  rready_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    // Port-1 LPU AXI (H09-02) -- same reduced-full subset as Port-0
    input  logic [AXI_ID_W-1:0]     lpu_awid_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [AXI_ADDR_W-1:0]   lpu_awaddr_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [7:0]              lpu_awlen_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [2:0]              lpu_awsize_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [1:0]              lpu_awburst_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [3:0]              lpu_awqos_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                    lpu_awvalid_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                    lpu_awready_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    input  logic [AXI_DATA_W-1:0]    lpu_wdata_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [AXI_DATA_W/8-1:0] lpu_wstrb_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                    lpu_wlast_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                    lpu_wvalid_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                    lpu_wready_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    output logic [AXI_ID_W-1:0] lpu_bid_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [1:0]          lpu_bresp_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                lpu_bvalid_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                lpu_bready_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    input  logic [AXI_ID_W-1:0]   lpu_arid_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [AXI_ADDR_W-1:0] lpu_araddr_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [7:0]            lpu_arlen_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [2:0]            lpu_arsize_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [1:0]            lpu_arburst_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [3:0]            lpu_arqos_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                  lpu_arvalid_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                  lpu_arready_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    output logic [AXI_ID_W-1:0]   lpu_rid_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [AXI_DATA_W-1:0] lpu_rdata_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [1:0]            lpu_rresp_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                  lpu_rlast_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                  lpu_rvalid_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                  lpu_rready_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    output logic                  cmd_valid_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output hbm4_ctrl_pkg::cmd_e  cmd_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output hbm4_ctrl_pkg::bank_addr_t cmd_bank_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [ROW_W-1:0]     cmd_row_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [COL_W-1:0]     cmd_col_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                  drfm_req_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                  drfm_ack_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output hbm4_ctrl_pkg::bank_state_e fpv_bank0_state_o,
    output logic [15:0]                fpv_bank0_ras_cnt_o,

    output logic [hbm4_ctrl_dfi_pkg::DFI_ADDR_W-1:0] dfi_address_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_ras_n_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_cas_n_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_we_n_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [hbm4_ctrl_dfi_pkg::DFI_BG_W-1:0] dfi_bank_group_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [hbm4_ctrl_dfi_pkg::DFI_BANK_W-1:0] dfi_bank_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_cs_n_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_cke_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_reset_n_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [hbm4_ctrl_dfi_pkg::DFI_DATA_W-1:0] dfi_wrdata_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [hbm4_ctrl_dfi_pkg::DFI_DATA_W/8-1:0] dfi_wrdata_mask_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_wrdata_en_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic dfi_wrdata_ack_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [hbm4_ctrl_dfi_pkg::DFI_DATA_W-1:0] dfi_rddata_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic dfi_rddata_valid_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_rddata_en_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_ctrlupd_req_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic dfi_ctrlupd_ack_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic dfi_phyupd_req_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_phyupd_ack_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_lp_ctrl_req_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [3:0] dfi_lp_ctrl_wakeup_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic dfi_lp_ctrl_ack_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_lp_data_req_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic dfi_lp_data_ack_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    input  logic pwrdn_req_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic sref_req_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic exit_req_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output hbm4_ctrl_pkg::chan_pw_state_e pw_state_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    input  logic [7:0] temp_celsius_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [15:0] trefi_cycles_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    input  logic wrlvl_req_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic rdlvl_req_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic dfi_wrlvl_ack_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic dfi_rdlvl_ack_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_wrlvl_req_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic dfi_rdlvl_req_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic training_done_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic training_err_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output hbm4_ctrl_pkg::train_state_e train_state_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                        qos_starvation_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    output hbm4_ctrl_pkg::pmu_state_e   pmu_state_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                        throttle_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [10:0]                 pmu_activity_cnt_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    input  logic        ecc_ce_i       [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic        ecc_ue_i       [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [3:0]  ecc_err_bank_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [15:0] ecc_err_addr_i [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic        inject_ce_i    [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic        inject_ue_i    [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic        ce_intr_o      [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic        ue_intr_o      [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic        ce_clr_i       [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic        ue_clr_i       [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [15:0] ce_count_o     [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [15:0] ue_count_o     [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic        ras_log_valid_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output hbm4_ctrl_pkg::ras_err_type_e ras_log_type_o [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [3:0]  ras_log_bank_o  [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [15:0] ras_log_addr_o  [0:NUM_CHANNELS-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic        ras_log_pop_i   [0:NUM_CHANNELS-1]  // verilog_lint: waive unpacked-dimensions-range-ordering
);

  import hbm4_ctrl_pkg::*;

  bank_state_e fpv_bank_state [0:NUM_CHANNELS-1];  // verilog_lint: waive unpacked-dimensions-range-ordering
  logic [15:0] fpv_bank_ras [0:NUM_CHANNELS-1];  // verilog_lint: waive unpacked-dimensions-range-ordering

  genvar ch;
  generate
    for (ch = 0; ch < NUM_CHANNELS; ch++) begin : g_channel
      hbm4_ctrl_chan_top #(
          .CHAN_ID      (ch),
          .AXI_ID_W     (AXI_ID_W),
          .AXI_ADDR_W   (AXI_ADDR_W),
          .AXI_DATA_W   (AXI_DATA_W),
          .BANK_GROUPS  (BANK_GROUPS),
          .BANKS_PER_BG (BANKS_PER_BG),
          .ROW_W        (ROW_W),
          .COL_W        (COL_W),
          .T_RCD        (T_RCD),
          .T_RAS        (T_RAS),
          .T_RP         (T_RP),
          .T_RC         (T_RC)
      ) u_chan (
          .clk_i              (clk_i),
          .rst_ni             (rst_ni),
          .awid_i             (awid_i[ch]),
          .awaddr_i           (awaddr_i[ch]),
          .awlen_i            (awlen_i[ch]),
          .awsize_i           (awsize_i[ch]),
          .awburst_i          (awburst_i[ch]),
          .awqos_i            (awqos_i[ch]),
          .awvalid_i          (awvalid_i[ch]),
          .awready_o          (awready_o[ch]),
          .wdata_i            (wdata_i[ch]),
          .wstrb_i            (wstrb_i[ch]),
          .wlast_i            (wlast_i[ch]),
          .wvalid_i           (wvalid_i[ch]),
          .wready_o           (wready_o[ch]),
          .bid_o              (bid_o[ch]),
          .bresp_o            (bresp_o[ch]),
          .bvalid_o           (bvalid_o[ch]),
          .bready_i           (bready_i[ch]),
          .arid_i             (arid_i[ch]),
          .araddr_i           (araddr_i[ch]),
          .arlen_i            (arlen_i[ch]),
          .arsize_i           (arsize_i[ch]),
          .arburst_i          (arburst_i[ch]),
          .arqos_i            (arqos_i[ch]),
          .arvalid_i          (arvalid_i[ch]),
          .arready_o          (arready_o[ch]),
          .rid_o              (rid_o[ch]),
          .rdata_o            (rdata_o[ch]),
          .rresp_o            (rresp_o[ch]),
          .rlast_o            (rlast_o[ch]),
          .rvalid_o           (rvalid_o[ch]),
          .rready_i           (rready_i[ch]),
          .lpu_awid_i         (lpu_awid_i[ch]),
          .lpu_awaddr_i       (lpu_awaddr_i[ch]),
          .lpu_awlen_i        (lpu_awlen_i[ch]),
          .lpu_awsize_i       (lpu_awsize_i[ch]),
          .lpu_awburst_i      (lpu_awburst_i[ch]),
          .lpu_awqos_i        (lpu_awqos_i[ch]),
          .lpu_awvalid_i      (lpu_awvalid_i[ch]),
          .lpu_awready_o      (lpu_awready_o[ch]),
          .lpu_wdata_i        (lpu_wdata_i[ch]),
          .lpu_wstrb_i        (lpu_wstrb_i[ch]),
          .lpu_wlast_i        (lpu_wlast_i[ch]),
          .lpu_wvalid_i       (lpu_wvalid_i[ch]),
          .lpu_wready_o       (lpu_wready_o[ch]),
          .lpu_bid_o          (lpu_bid_o[ch]),
          .lpu_bresp_o        (lpu_bresp_o[ch]),
          .lpu_bvalid_o       (lpu_bvalid_o[ch]),
          .lpu_bready_i       (lpu_bready_i[ch]),
          .lpu_arid_i         (lpu_arid_i[ch]),
          .lpu_araddr_i       (lpu_araddr_i[ch]),
          .lpu_arlen_i        (lpu_arlen_i[ch]),
          .lpu_arsize_i       (lpu_arsize_i[ch]),
          .lpu_arburst_i      (lpu_arburst_i[ch]),
          .lpu_arqos_i        (lpu_arqos_i[ch]),
          .lpu_arvalid_i      (lpu_arvalid_i[ch]),
          .lpu_arready_o      (lpu_arready_o[ch]),
          .lpu_rid_o          (lpu_rid_o[ch]),
          .lpu_rdata_o        (lpu_rdata_o[ch]),
          .lpu_rresp_o        (lpu_rresp_o[ch]),
          .lpu_rlast_o        (lpu_rlast_o[ch]),
          .lpu_rvalid_o       (lpu_rvalid_o[ch]),
          .lpu_rready_i       (lpu_rready_i[ch]),
          .cmd_valid_o        (cmd_valid_o[ch]),
          .cmd_o              (cmd_o[ch]),
          .cmd_bank_o         (cmd_bank_o[ch]),
          .cmd_row_o          (cmd_row_o[ch]),
          .cmd_col_o          (cmd_col_o[ch]),
          .drfm_req_o           (drfm_req_o[ch]),
          .drfm_ack_i           (drfm_ack_i[ch]),
          .fpv_bank0_state_o    (fpv_bank_state[ch]),
          .fpv_bank0_ras_cnt_o  (fpv_bank_ras[ch]),
          .dfi_address_o        (dfi_address_o[ch]),
          .dfi_ras_n_o          (dfi_ras_n_o[ch]),
          .dfi_cas_n_o          (dfi_cas_n_o[ch]),
          .dfi_we_n_o           (dfi_we_n_o[ch]),
          .dfi_bank_group_o     (dfi_bank_group_o[ch]),
          .dfi_bank_o           (dfi_bank_o[ch]),
          .dfi_cs_n_o           (dfi_cs_n_o[ch]),
          .dfi_cke_o            (dfi_cke_o[ch]),
          .dfi_reset_n_o        (dfi_reset_n_o[ch]),
          .dfi_wrdata_o         (dfi_wrdata_o[ch]),
          .dfi_wrdata_mask_o    (dfi_wrdata_mask_o[ch]),
          .dfi_wrdata_en_o      (dfi_wrdata_en_o[ch]),
          .dfi_wrdata_ack_i     (dfi_wrdata_ack_i[ch]),
          .dfi_rddata_i         (dfi_rddata_i[ch]),
          .dfi_rddata_valid_i   (dfi_rddata_valid_i[ch]),
          .dfi_rddata_en_o      (dfi_rddata_en_o[ch]),
          .dfi_ctrlupd_req_o    (dfi_ctrlupd_req_o[ch]),
          .dfi_ctrlupd_ack_i    (dfi_ctrlupd_ack_i[ch]),
          .dfi_phyupd_req_i     (dfi_phyupd_req_i[ch]),
          .dfi_phyupd_ack_o     (dfi_phyupd_ack_o[ch]),
          .dfi_lp_ctrl_req_o    (dfi_lp_ctrl_req_o[ch]),
          .dfi_lp_ctrl_wakeup_o (dfi_lp_ctrl_wakeup_o[ch]),
          .dfi_lp_ctrl_ack_i    (dfi_lp_ctrl_ack_i[ch]),
          .dfi_lp_data_req_o    (dfi_lp_data_req_o[ch]),
          .dfi_lp_data_ack_i    (dfi_lp_data_ack_i[ch]),
          .pwrdn_req_i          (pwrdn_req_i[ch]),
          .sref_req_i           (sref_req_i[ch]),
          .exit_req_i           (exit_req_i[ch]),
          .pw_state_o           (pw_state_o[ch]),
          .temp_celsius_i       (temp_celsius_i[ch]),
          .trefi_cycles_o       (trefi_cycles_o[ch]),
          .temp_band_o          (),
          .wrlvl_req_i          (wrlvl_req_i[ch]),
          .rdlvl_req_i          (rdlvl_req_i[ch]),
          .dfi_wrlvl_ack_i      (dfi_wrlvl_ack_i[ch]),
          .dfi_rdlvl_ack_i      (dfi_rdlvl_ack_i[ch]),
          .dfi_wrlvl_req_o      (dfi_wrlvl_req_o[ch]),
          .dfi_rdlvl_req_o      (dfi_rdlvl_req_o[ch]),
          .training_done_o      (training_done_o[ch]),
          .training_err_o       (training_err_o[ch]),
          .train_state_o        (train_state_o[ch]),
          .qos_starvation_o     (qos_starvation_o[ch]),
          .pmu_state_o          (pmu_state_o[ch]),
          .throttle_o           (throttle_o[ch]),
          .pmu_activity_cnt_o   (pmu_activity_cnt_o[ch]),
          .ecc_ce_i             (ecc_ce_i[ch]),
          .ecc_ue_i             (ecc_ue_i[ch]),
          .ecc_err_bank_i       (ecc_err_bank_i[ch]),
          .ecc_err_addr_i       (ecc_err_addr_i[ch]),
          .inject_ce_i          (inject_ce_i[ch]),
          .inject_ue_i          (inject_ue_i[ch]),
          .ce_intr_o            (ce_intr_o[ch]),
          .ue_intr_o            (ue_intr_o[ch]),
          .ce_clr_i             (ce_clr_i[ch]),
          .ue_clr_i             (ue_clr_i[ch]),
          .ce_count_o           (ce_count_o[ch]),
          .ue_count_o           (ue_count_o[ch]),
          .ras_log_valid_o      (ras_log_valid_o[ch]),
          .ras_log_type_o       (ras_log_type_o[ch]),
          .ras_log_bank_o       (ras_log_bank_o[ch]),
          .ras_log_addr_o       (ras_log_addr_o[ch]),
          .ras_log_pop_i        (ras_log_pop_i[ch])
      );
    end
  endgenerate

  assign fpv_bank0_state_o   = fpv_bank_state[0];
  assign fpv_bank0_ras_cnt_o = fpv_bank_ras[0];

endmodule : hbm4_ctrl

`default_nettype wire
